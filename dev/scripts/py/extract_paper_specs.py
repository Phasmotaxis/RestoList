#!/usr/bin/env python3
"""Extract LaTeX fragments for the EIMS monograph specification chapters.

Parses the actual DDL (src/database/dcit24_resto_erp.sql + src/database/migrations/*.sql)
and the front controller route registry (src/public/index.php) plus per-method
middleware calls inside controllers, then emits:

  paper/specs/data-dictionary-tables.tex   per-table column/constraint/index tables + seed rows
  paper/specs/route-matrix.tex             full HTTP route matrix

Stdlib only. Regenerate with: python3 dev/scripts/py/extract_paper_specs.py
"""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "paper" / "specs"
DB_DIR = REPO / "src" / "database"
INDEX_PHP = REPO / "src" / "public" / "index.php"
CTRL_DIR = REPO / "src" / "app" / "Controllers"

ROLE_MASKS = {
    "ROLE_SUPERADMIN": 1,
    "ROLE_ADMIN": 2,
    "ROLE_USER": 4,
    "ROLE_FRONTOFHOUSE": 8,
    "ROLE_KITCHEN": 16,
    "ROLE_CUSTOMER": 32,
}
ROLE_NAMES = {1: "SuperAdmin", 2: "Admin", 4: "User", 8: "FrontOfHouse", 16: "Kitchen", 32: "Customer"}


# ---------------------------------------------------------------------------
# LaTeX helpers
# ---------------------------------------------------------------------------

def esc(text: str) -> str:
    """Escape a string for LaTeX text mode (prose/tables, not verbatim)."""
    out = []
    for ch in str(text):
        out.append({
            "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
            "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
            "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
        }.get(ch, ch))
    return "".join(out)


def tt(text: str) -> str:
    # \cid (seqsplit-based) wraps at any character so long identifiers in
    # narrow table columns can never protrude past the right margin.
    return r"\cid{" + esc(text) + "}"


# ---------------------------------------------------------------------------
# DDL parsing
# ---------------------------------------------------------------------------

CONSTRAINT_KEYWORDS = {
    "PRIMARY", "FOREIGN", "UNIQUE", "KEY", "CONSTRAINT", "CHECK", "INDEX",
}


def split_sql_list(body: str) -> list[str]:
    """Split a CREATE TABLE body on top-level commas (paren-aware, quote-aware)."""
    parts, depth, cur, in_q = [], 0, [], None
    i = 0
    while i < len(body):
        ch = body[i]
        if in_q:
            cur.append(ch)
            if ch == in_q:
                in_q = None
        elif ch in ("'", '"', "`"):
            in_q = ch
            cur.append(ch)
        elif ch == "(":
            depth += 1
            cur.append(ch)
        elif ch == ")":
            depth -= 1
            cur.append(ch)
        elif ch == "," and depth == 0:
            parts.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
        i += 1
    if cur:
        parts.append("".join(cur).strip())
    return [p for p in parts if p]


def parse_column(defn: str) -> dict | None:
    """Parse one column or table-constraint definition line."""
    tokens = defn.split()
    if not tokens:
        return None
    first = tokens[0].upper()
    if first in CONSTRAINT_KEYWORDS or first.startswith("FOREIGN") or first == "UNIQUE":
        return {"kind": "table_constraint", "raw": defn}
    name = tokens[0].strip("`")
    rest = defn[len(tokens[0]):].strip()
    upper = rest.upper()
    # Type = leading tokens until a constraint keyword appears.
    type_end = len(rest)
    for kw in ("NOT NULL", "NULL", "DEFAULT", "PRIMARY KEY", "UNIQUE", "REFERENCES",
               "AUTO_INCREMENT", "ON UPDATE", "COLLATE", "COMMENT", "CHECK", "GENERATED"):
        idx = upper.find(kw)
        if idx != -1:
            type_end = min(type_end, idx)
    col_type = rest[:type_end].strip() or "—"
    flags = []
    m = re.search(r"\bREFERENCES\s+([A-Za-z0-9_]+)\s*\(([^)]*)\)\s*(ON\s+DELETE\s+(?:CASCADE|SET\s+NULL|RESTRICT|NO\s+ACTION))?",
                  defn, re.I)
    fk = None
    if m:
        fk = {
            "table": m.group(1),
            "column": m.group(2).strip(),
            "on_delete": (m.group(3) or "").upper().replace("  ", " ") or "—",
        }
    if re.search(r"\bPRIMARY\s+KEY\b", defn, re.I):
        flags.append("PK")
    if re.search(r"\bNOT\s+NULL\b", defn, re.I):
        flags.append("NN")
    elif re.search(r"\bNULL\b", defn, re.I) and "NOT NULL" not in defn.upper():
        flags.append("NULL")
    if re.search(r"\bUNIQUE\b", defn, re.I) and "PRIMARY KEY" not in defn.upper():
        flags.append("UQ")
    if re.search(r"\bAUTO_INCREMENT\b", defn, re.I):
        flags.append("AI")
    dm = re.search(r"\bDEFAULT\s+('[^']*'|\S+)", defn, re.I)
    default = dm.group(1) if dm else "—"
    return {
        "kind": "column", "name": name, "type": col_type, "flags": flags,
        "default": default, "fk": fk, "raw": defn,
    }


def parse_create_table(sql: str, table: str) -> dict:
    """Return {'columns': [...], 'constraints': [...]} for a CREATE TABLE block."""
    pat = re.compile(
        r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?" + re.escape(table) +
        r"\s*\((.*?)\)\s*;", re.I | re.S)
    m = pat.search(sql)
    if not m:
        return {"columns": [], "constraints": []}
    cols, cons = [], []
    for item in split_sql_list(m.group(1)):
        parsed = parse_column(item)
        if parsed is None:
            continue
        if parsed["kind"] == "column":
            cols.append(parsed)
        else:
            cons.append(parsed["raw"])
    return {"columns": cols, "constraints": cons}


def parse_indexes(sql: str, table: str) -> list[str]:
    out = []
    for m in re.finditer(
            r"CREATE\s+(UNIQUE\s+)?INDEX\s+(?:IF\s+NOT\s+EXISTS\s+)?([A-Za-z0-9_]+)\s+ON\s+"
            + re.escape(table) + r"\s*\(([^)]*)\)", sql, re.I):
        uniq = "UNIQUE " if m.group(1) else ""
        out.append(f"{uniq}{m.group(2)} ({m.group(3).strip()})")
    return out


def collect_ddl() -> tuple[dict, dict]:
    """Merge base schema + migrations. Returns (tables, indexes) keyed by table."""
    sources = [DB_DIR / "dcit24_resto_erp.sql"]
    mig_dir = DB_DIR / "migrations"
    if mig_dir.is_dir():
        sources += sorted(mig_dir.glob("*.sql"))

    table_order: list[str] = []
    table_defs: dict[str, dict] = {}
    all_indexes: dict[str, list[str]] = {}

    for src in sources:
        if not src.is_file():
            continue
        sql = src.read_text(encoding="utf-8", errors="replace")
        for tm in re.finditer(
                r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([A-Za-z0-9_]+)", sql, re.I):
            tname = tm.group(1)
            if tname not in table_defs:
                table_order.append(tname)
                table_defs[tname] = {"columns": [], "constraints": [], "fks": {}}
            parsed = parse_create_table(sql, tname)
            # Merge: keep richer column set; union constraints; FK rules prefer later (migration) defs.
            existing = table_defs[tname]
            if len(parsed["columns"]) >= len(existing["columns"]):
                existing["columns"] = parsed["columns"]
            for c in existing["constraints"]:
                pass
            for c in parsed["constraints"]:
                if c not in existing["constraints"]:
                    existing["constraints"].append(c)
            for col in parsed["columns"]:
                if col.get("fk"):
                    existing["fks"][col["name"]] = col["fk"]
            idxs = parse_indexes(sql, tname)
            bucket = all_indexes.setdefault(tname, [])
            for i in idxs:
                if i not in bucket:
                    bucket.append(i)
    return {t: table_defs[t] for t in table_order}, all_indexes


# ---------------------------------------------------------------------------
# Seed parsing
# ---------------------------------------------------------------------------

def split_tuples(values_sql: str) -> list[str]:
    """Split a VALUES (...) , (...) , ... body into tuple strings."""
    tuples, depth, cur, in_q = [], 0, [], None
    for ch in values_sql:
        if in_q:
            cur.append(ch)
            if ch == in_q:
                in_q = None
        elif ch in ("'", '"'):
            in_q = ch
            cur.append(ch)
        elif ch == "(":
            depth += 1
            cur.append(ch)
        elif ch == ")":
            depth -= 1
            cur.append(ch)
            if depth == 0:
                tuples.append("".join(cur))
                cur = []
        elif depth > 0:
            cur.append(ch)
    return tuples


def collect_seeds() -> dict[str, list[str]]:
    seeds: dict[str, list[str]] = {}
    sources = [DB_DIR / "dcit24_resto_erp.sql"]
    seed_dir = DB_DIR / "seeds"
    if seed_dir.is_dir():
        sources += sorted(seed_dir.glob("*.sql"))
    for src in sources:
        if not src.is_file():
            continue
        sql = src.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(
                r"(?:REPLACE|INSERT)\s+INTO\s+([A-Za-z0-9_]+)\s*\(([^)]*)\)\s*VALUES\s*(.*?);",
                sql, re.I | re.S):
            tname, cols, vals = m.group(1), m.group(2), m.group(3)
            rows = split_tuples(vals)
            bucket = seeds.setdefault(tname, [])
            for r in rows:
                stmt = f"('{tname}', [{cols.strip()}], {r})"
                # Store compact: table|columns|tuple
                bucket.append(f"{tname}|{cols.strip()}|{r}")
    return seeds


# ---------------------------------------------------------------------------
# Data dictionary fragment
# ---------------------------------------------------------------------------

def col_note(col: dict) -> str:
    notes = []
    name = col["name"].lower()
    typ = col["type"].lower()
    if "centavo" in name or "centavos" in name:
        notes.append("Signed integer centavos (minor units); never floating point.")
    if "points_delta" in name or "points" in name:
        notes.append("Signed integer loyalty points.")
    if "price" in name:
        notes.append("Monetary value stored as integer centavos.")
    if "attempted_at" in name or name.endswith("_at") and "timestamp" in typ:
        notes.append("Temporal marker (UTC).")
    if "is_active" in name or name.startswith("is_") or name.startswith("approved"):
        notes.append("Boolean flag stored as INTEGER 0/1.")
    if "archived_at" in name:
        notes.append("Soft-delete tombstone; NULL means live row.")
    if "on_hand" in name or "quantity" in name or "reorder" in name:
        notes.append("DECIMAL(10,2) quantity in base unit.")
    if "mask" in name:
        notes.append("Bitwise RBAC permission mask.")
    if "token" in name:
        notes.append("Cryptographically random bearer token.")
    if "password" in name:
        notes.append("Bcrypt/Argon2id password hash; never plaintext.")
    if "slot_start_utc" in name:
        notes.append("15-minute discretized slot boundary (UTC).")
    if "ip_address" in name:
        notes.append("IPv4/IPv6 client address (max 45 chars).")
    return " ".join(notes)


def emit_data_dictionary() -> str:
    tables, indexes = collect_ddl()
    seeds = collect_seeds()
    major = {"tenants", "users", "dining_zones", "dining_tables", "reservations",
             "reservation_slots", "menu_items", "ingredients", "deposit_ledger",
             "loyalty_ledger", "stock_movements", "reviews", "waitlist_entries"}

    out = [
        "% Auto-generated by dev/scripts/py/extract_paper_specs.py — do not edit.",
        "% Complete relational data dictionary merged from src/database/dcit24_resto_erp.sql",
        "% and src/database/migrations/*.sql.",
        "",
    ]
    out.append(
        "This appendix enumerates every relation in the EIMS schema. Column order follows "
        "the canonical DDL; where the base schema and numbered migrations disagree, the "
        "richer (migration) definition is authoritative. All monetary values are integer "
        "centavos; all RBAC values are bitwise masks; all timestamps are UTC.")
    out.append("")
    out.append(
        "\\begin{longtable}{p{2.7cm}p{1.8cm}p{1.0cm}p{3.6cm}p{3.4cm}}")
    out.append("\\toprule")
    out.append("\\textbf{Table} & \\textbf{Column} & \\textbf{Type} & \\textbf{Keys / Constraints} & \\textbf{Notes} \\\\")
    out.append("\\midrule")
    out.append("\\endfirsthead")
    out.append("\\toprule")
    out.append("\\textbf{Table (cont.)} & \\textbf{Column} & \\textbf{Type} & \\textbf{Keys / Constraints} & \\textbf{Notes} \\\\")
    out.append("\\midrule")
    out.append("\\endhead")
    out.append("\\midrule \\multicolumn{5}{r}{\\textit{Continued}} \\\\")
    out.append("\\endfoot")
    out.append("\\bottomrule")
    out.append("\\endlastfoot")

    for tname in tables:
        td = tables[tname]
        cols = td["columns"]
        for i, col in enumerate(cols):
            if col["kind"] != "column":
                continue
            keys = []
            if "PK" in col["flags"]:
                keys.append("PK")
            if col.get("fk"):
                fk = col["fk"]
                rule = fk["on_delete"].replace("ON DELETE ", "")
                keys.append(
                    f"FK $\\to$ {esc(fk['table'])}({esc(fk['column'])}) "
                    f"ON DELETE {esc(rule)}")
            if "UQ" in col["flags"]:
                keys.append("UNIQUE")
            if "NN" in col["flags"]:
                keys.append("NOT NULL")
            if "AI" in col["flags"]:
                keys.append("AUTO\\_INCREMENT")
            if col["default"] != "—":
                keys.append(r"DEFAULT \cid{" + esc(col["default"]) + "}")
            tcell = tt(tname) if i == 0 else ""
            keys_cell = "; ".join(keys) if keys else "—"
            out.append(
                f"{tcell} & {tt(col['name'])} & {tt(col['type'])} & "
                f"{keys_cell} & {esc(col_note(col)) or '—'} \\\\")
        # Table-level constraints
        for c in td["constraints"]:
            cu = re.sub(r"\s+", " ", c).strip()
            out.append(f" & \\multicolumn{{4}}{{>{{\\raggedright\\arraybackslash}}p{{10.9cm}}}}{{\\footnotesize Table constraint: {tt(cu)}}} \\\\")
        for idx in indexes.get(tname, []):
            out.append(f" & \\multicolumn{{4}}{{>{{\\raggedright\\arraybackslash}}p{{10.9cm}}}}{{\\footnotesize Index: {tt(idx)}}} \\\\")
        out.append("\\midrule")
    out.append("\\end{longtable}")
    out.append("")

    # Per-table subsections with sample seed rows for major tables.
    for tname in tables:
        if tname not in major:
            continue
        rows = seeds.get(tname, [])[:3]
        out.append(f"\\subsection{{Sample Seed Rows: \\texttt{{{esc(tname)}}}}}")
        out.append(f"\\label{{appx:dd-{tname}}}")
        if not rows:
            out.append("No seed rows are shipped for this relation in the repository.")
            out.append("")
            continue
        out.append("Representative rows reproduced verbatim from the genesis dataset "
                   "(parents inserted before children to satisfy foreign keys):")
        out.append("")
        out.append("\\begin{lstlisting}[language=SQLANSI]")
        for r in rows:
            _, cols, tup = r.split("|", 2)
            out.append(f"INSERT INTO {tname} ({cols}) VALUES {tup};")
        out.append("\\end{lstlisting}")
        out.append("")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Route extraction
# ---------------------------------------------------------------------------

def extract_function_bodies(text: str) -> dict[str, tuple[int, int]]:
    """Map public function name -> (start, end) char offsets via brace matching."""
    bodies = {}
    for m in re.finditer(r"public\s+function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", text):
        name = m.group(1)
        # find opening brace of body
        i = m.end()
        while i < len(text) and text[i] != "{":
            i += 1
        if i >= len(text):
            continue
        depth = 0
        j = i
        in_str = None
        while j < len(text):
            ch = text[j]
            if in_str:
                if ch == "\\":
                    j += 1
                elif ch == in_str:
                    in_str = None
            elif ch in ("'", '"'):
                in_str = ch
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        bodies[name] = (m.start(), j)
    return bodies


def mask_expr_to_str(expr: str) -> str:
    """Resolve a RoleMiddleware mask expression to readable role names."""
    expr = expr.strip()
    # hasAnyRole handled separately
    total = 0
    names = []
    for const, bit in ROLE_MASKS.items():
        if const in expr:
            if not (total & bit):
                names.append(ROLE_NAMES[bit])
            total |= bit
    if total == 0:
        return esc(expr)
    if total == (1 | 2 | 4 | 8 | 16 | 32):
        return "Any authenticated role"
    if "|" in expr and len(names) > 1:
        return "Any of: " + " + ".join(names)
    return " + ".join(names) if names else esc(expr)


def analyze_method(ctrl_text: str, method: str) -> dict:
    """Inspect a controller method body for middleware/guard calls."""
    bodies = extract_function_bodies(ctrl_text)
    info = {"role": "", "any_role": "", "csrf": False, "flags": [], "notes": []}
    if method not in bodies:
        info["notes"].append("handler not found in controller source")
        return info
    body = ctrl_text[bodies[method][0]:bodies[method][1]]

    m = re.search(r"RoleMiddleware::handle\((.*?)\)\s*;", body, re.S)
    if m:
        info["role"] = mask_expr_to_str(m.group(1))
    m = re.search(r"RoleMiddleware::hasAnyRole\(\[(.*?)\]\)", body, re.S)
    if m:
        consts = re.findall(r"ROLE_[A-Z]+", m.group(1))
        names = [ROLE_NAMES.get(ROLE_MASKS.get(c, 0), c) for c in consts]
        info["any_role"] = "Any of: " + " + ".join(dict.fromkeys(names))
    m = re.search(r"\$this->enforceRole\((.*?)\)\s*;", body, re.S)
    if m:
        expr = m.group(1)
        consts = re.findall(r"ROLE_[A-Z]+", expr)
        names = [ROLE_NAMES.get(ROLE_MASKS.get(c, 0), c) for c in consts]
        info["role"] = " + ".join(dict.fromkeys(names)) or esc(expr)
    if "Session::verifyCsrf()" in body:
        info["csrf"] = True
    if "AuthMiddleware::handle" in body:
        info["notes"].append("explicit AuthMiddleware")
    # Feature flags: direct calls + isFeatureEnabled helper.
    flags = re.findall(r"FeatureFlagService::isEnabled\([^,]+,\s*'([^']+)'\)", body)
    flags += re.findall(r"isEnabled\([^,]+,\s*'([^']+)'\)", body)
    if "$this->isFeatureEnabled(" in body or "self::isFeatureEnabled(" in body:
        # Resolve helper body flag names once.
        hm = re.search(r"function\s+isFeatureEnabled.*?\{(.*?)\n    \}", ctrl_text, re.S)
        if hm:
            hflags = re.findall(r"'([^']+)'", hm.group(1))
            canon = {"deposits": "enable_deposits", "loyalty": "enable_loyalty",
                     "floor_plan": "enable_floor_plan", "inventory": "enable_inventory_erp"}
            for f in hflags:
                flags.append(canon.get(f, f))
    # Deduplicate preserving order, drop aliases.
    seen, clean = set(), []
    for f in flags:
        base = f.replace("enable_", "")
        if base in seen or f in seen:
            continue
        seen.add(f)
        seen.add(base)
        clean.append(f if f.startswith("enable_") else f)
    info["flags"] = sorted(set(clean))
    if "getAuthorizedOrgId" in body:
        info["notes"].append("tenant-scoped org resolution")
    if "TableAllocator" in body:
        info["notes"].append("uses TableAllocator slot engine")
    if "LoginThrottle" in body:
        info["notes"].append("login throttle / rate limit")
    if "DepositLedgerService" in body or "LoyaltyLedgerService" in body or "StockLedgerService" in body:
        info["notes"].append("append-only ledger service")
    if not info["role"] and not info["any_role"]:
        info["role"] = "Public / session-checked"
    return info


def collect_routes() -> list[dict]:
    src = INDEX_PHP.read_text(encoding="utf-8", errors="replace")
    routes = []
    ctrl_cache: dict[str, str] = {}

    def ctrl_text(name: str) -> str:
        if name not in ctrl_cache:
            p = CTRL_DIR / f"{name}.php"
            ctrl_cache[name] = p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""
        return ctrl_cache[name]

    # Controller routes: $router->get|post('path', [Class::class, 'method']);
    for m in re.finditer(
            r"\$router->(get|post)\(\s*'([^']+)'\s*,\s*\[\s*([A-Za-z]+)::class\s*,\s*'([A-Za-z0-9_]+)'\s*\]\s*\)\s*;",
            src):
        method, path = m.group(1).upper(), m.group(2)
        cname, fname = m.group(3), m.group(4)
        entry = {
            "method": method, "path": path,
            "handler": f"{cname}::{fname}",
            "ctrl": cname, "fn": fname,
        }
        info = analyze_method(ctrl_text(cname), fname)
        entry.update(info)
        routes.append(entry)

    # Closure routes: $router->get|post('path', function (...) { ... });
    for m in re.finditer(
            r"\$router->(get|post)\(\s*'([^']+)'\s*,\s*function\b(.*?)\}\s*\)\s*;",
            src, re.S):
        method, path = m.group(1).upper(), m.group(2)
        body = m.group(3)
        entry = {
            "method": method, "path": path, "handler": "Closure (inline)",
            "ctrl": None, "fn": None,
            "role": "Public", "any_role": "", "csrf": False, "flags": [],
            "notes": ["anonymous endpoint"],
        }
        if "health" in path:
            entry["notes"] = ["telemetry probe; reports DB driver + fallback state"]
        elif "sabotage" in path:
            entry["notes"] = ["deliberate fault for Defense Kernel verification"]
        routes.append(entry)
    return routes


def domain_of(path: str) -> str:
    seg = path.strip("/").split("/")[0] if path.strip("/") else "root"
    if seg == "admin":
        seg = "/".join(path.strip("/").split("/")[:2]) if path.count("/") > 1 else "admin"
        return "Admin ERP"
    mapping = {
        "superadmin": "SuperAdmin Governance", "customer": "Customer Portal",
        "discover": "Discovery & Booking", "bookings": "Discovery & Booking",
        "waitlist": "Discovery & Booking", "reviews": "Discovery & Booking",
        "menu": "Discovery & Booking", "deposits": "Financial Ledgers",
        "loyalty": "Financial Ledgers", "concierge": "Discovery & Booking",
        "health": "Platform", "diagnostics": "Platform", "login": "Authentication",
        "logout": "Authentication", "user": "User Space", "": "Landing",
    }
    return mapping.get(seg, "Other")


def emit_route_matrix() -> str:
    routes = collect_routes()
    out = [
        "% Auto-generated by dev/scripts/py/extract_paper_specs.py — do not edit.",
        "% Route registry extracted from src/public/index.php; role/CSRF/flag columns",
        "% resolved from controller middleware calls.",
        "",
        "Table~\\ref{tab:route_matrix} lists every registered HTTP route. The",
        "\\emph{Access} column reports the bitmask role requirement enforced inside",
        "the controller method (SuperAdmin bypasses all checks); \\emph{CSRF} marks",
        "state-changing endpoints that call \\cid{Session::verifyCsrf()};",
        "\\emph{Feature Flag} lists \\cid{org\\_feature\\_flags} gates evaluated at",
        "request time. Status codes: 200 OK, 302 redirect, 401 unauthenticated,",
        "403 forbidden, 404 not found, 409 slot conflict, 422 validation/mutation",
        "guard, 429 rate limited, 500 kernel-captured fault.",
        "",
        "\\begin{longtable}{p{1.6cm}p{4.0cm}p{2.6cm}p{2.3cm}p{1.4cm}p{1.1cm}}",
        "\\caption{Complete EIMS HTTP Route Registry (method, path, handler, RBAC access, feature flag, CSRF) generated from \\nolinkurl{src/public/index.php}}\\label{tab:route_matrix}\\\\",
        "\\toprule",
        "\\textbf{Method} & \\textbf{Path} & \\textbf{Handler} & \\textbf{Access} & \\textbf{Feature Flag} & \\textbf{CSRF} \\\\",
        "\\midrule",
        "\\endfirsthead",
        "\\toprule",
        "\\textbf{Method} & \\textbf{Path} & \\textbf{Handler} & \\textbf{Access} & \\textbf{Feature Flag} & \\textbf{CSRF} \\\\",
        "\\midrule",
        "\\endhead",
        "\\midrule \\multicolumn{6}{r}{\\textit{Continued}} \\\\",
        "\\endfoot",
        "\\bottomrule",
        "\\endlastfoot",
    ]
    for r in routes:
        flags = ", ".join(tt(f) for f in r["flags"]) if r["flags"] else "—"
        csrf = "Yes" if r["csrf"] else ("No" if r["method"] == "GET" else "—")
        access = r["any_role"] or r["role"]
        notes = "; ".join(r["notes"])
        handler = tt(r["handler"]) if len(r["handler"]) < 40 else tt(r["handler"][:37] + "...")
        out.append(
            f"{r['method']} & {tt(r['path'])} & {handler} & \\seqsplit{{{esc(access)}}} & {flags} & {csrf} \\\\")
        if notes and notes != "anonymous endpoint":
            out.append(f" & \\multicolumn{{5}}{{p{{12.8cm}}}}{{\\footnotesize {esc(notes)}}} \\\\")
    out.append("\\end{longtable}")
    out.append("")
    return "\n".join(out), len(routes)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    dd = emit_data_dictionary()
    (OUT / "data-dictionary-tables.tex").write_text(dd, encoding="utf-8")
    rm, n = emit_route_matrix()
    (OUT / "route-matrix.tex").write_text(rm, encoding="utf-8")
    tables, _ = collect_ddl()
    print(f"[specs] {len(tables)} tables -> {OUT/'data-dictionary-tables.tex'}")
    print(f"[specs] {n} routes -> {OUT/'route-matrix.tex'}")


if __name__ == "__main__":
    main()
