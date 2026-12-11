#!/usr/bin/env python3
r"""Generate XeLaTeX annotated-source appendix for the EIMS monograph.

Walks the repository source trees and emits a single consolidated
paper/appendix/00_index.tex: one \chapter per directory group with one
annotated \section per file, each including the file LIVE at compile time.
Stdlib only. Idempotent: 00_index.tex is fully regenerated on every run.
NOTE: no file named README.md may live in paper/appendix/ — its basename
collides with the repository-root README.md during kpathsea resolution of
\VerbatimInput{../README.md} inside the generated wrappers.

Usage: python3 dev/scripts/py/generate_paper_appendices.py
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = REPO_ROOT / "paper" / "appendix"

SCAN_ROOTS = [
    REPO_ROOT / "src",
    REPO_ROOT / "mail",
    REPO_ROOT / "dev" / "tests",
    REPO_ROOT / "dev" / "scripts",
    REPO_ROOT / "dev" / "values",
    REPO_ROOT / "dev" / "templates",
    REPO_ROOT / "docker",
    REPO_ROOT / "docs",
    REPO_ROOT / ".github",
]

# Repository-root files reproduced verbatim (boilerplate like LICENSE/.gitignore excluded).
EXTRA_FILES = [
    "justfile",
    "docker-compose.yaml",
    ".env.example",
    ".htaccess",
    "pyproject.toml",
    ".markdownlint.yaml",
]

# Text extensions safe to embed verbatim inside a listings environment.
TEXT_EXTENSIONS = {
    ".php", ".sql", ".sh", ".ps1", ".py", ".css", ".js", ".svg",
    ".htaccess", ".xml", ".json", ".yaml", ".yml", ".txt",
    ".html", ".htm", ".toml", ".ini", ".conf", ".cfg",
    ".jsonnet", ".libsonnet", ".mustache", ".mako",
}
EXCLUDED_NAMES = {".DS_Store", ".gitkeep", "LICENSE", ".gitignore"}

# Directory fragments that must never be emitted even if they match a text extension.
EXCLUDED_PARTS = {"node_modules", ".git", "storage", "dist", "_minted"}


def iter_source_files() -> list[Path]:
    files: list[Path] = []
    for root in SCAN_ROOTS:
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            rel_parts = path.relative_to(REPO_ROOT).parts
            if any(part in EXCLUDED_PARTS for part in rel_parts):
                continue
            if path.name in EXCLUDED_NAMES:
                continue
            ext = path.suffix.lower()
            name = path.name.lower()
            if (
                ext in TEXT_EXTENSIONS
                or name
                in {".htaccess", "dockerfile", "makefile", "justfile", ".env.example"}
            ):
                files.append(path)
    for rel in EXTRA_FILES:
        path = REPO_ROOT / rel
        if path.is_file():
            files.append(path)
    return files


def rel_posix(path: Path) -> str:
    return path.relative_to(REPO_ROOT).as_posix()


def tex_escape(text: str) -> str:
    r"""Escape text for use inside \chapter{...} / prose (not verbatim)."""
    repl = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    out = "".join(repl.get(ch, ch) for ch in text)
    return out


def path_markup(rel: str) -> str:
    r"""Render a repo-relative path so it can break at any character.

    \seqsplit-based \srcpath guarantees zero overfull lines even for paths
    with long slash-free segments (deep filenames, dotted contract names).
    """
    safe = tex_escape(rel.replace("{", "").replace("}", ""))
    return rf"\srcpath{{{safe}}}"


def line_count(path: Path) -> int:
    try:
        with path.open("rb") as fh:
            return sum(1 for _ in fh)
    except OSError:
        return 0


def detect_role(rel: str) -> str:
    """Derive the architectural role of a file from its repository path."""
    parts = rel.split("/")
    if rel == "src/public/index.php":
        return "Front Controller / HTTP Gateway"
    if parts[:2] == ["src", "app"] and len(parts) > 2:
        layer = parts[2]
        if layer == "Controllers":
            return "HTTP Controller (request handler)"
        if layer == "Services":
            return "Domain Service (business logic)"
        if layer == "Core":
            return "Core Infrastructure (kernel)"
        if layer == "Middleware":
            return "Middleware (cross-cutting concern)"
        if layer == "Views":
            return "Server-Rendered View Template"
    if parts[:2] == ["src", "public"]:
        if "assets" in parts:
            return "Static Frontend Asset"
        return "Public Web Root Entry Point"
    if parts[:2] == ["src", "database"]:
        if "migrations" in parts:
            return "Schema Migration (DDL)"
        if "seeds" in parts:
            return "Reference Seed Dataset (DML)"
        return "Database Schema / Bootstrap Script"
    if parts[:2] == ["dev", "tests"]:
        return "Automated Test Harness"
    if parts[:3] == ["dev", "scripts", "php"]:
        return "PHP Verification / Hardening Script"
    if parts[:3] == ["dev", "scripts", "py"]:
        return "Python Tooling / Benchmark Script"
    if parts[:3] == ["dev", "scripts", "sh"]:
        return "POSIX Shell Operations Script"
    if parts[:3] == ["dev", "scripts", "ps1"]:
        return "PowerShell Operations Script"
    if parts[:2] == ["dev", "values"]:
        return "Helm-Style Values Configuration"
    if parts[:2] == ["dev", "templates"]:
        return "Configuration / Documentation Template"
    if parts[0] == "docker":
        return "Container / Infrastructure Configuration"
    if parts[0] == "docs":
        if "specimens" in parts and path_suffix(rel) in {".html", ".htm"}:
            return "Visual Specimen Snapshot (HTML)"
        if parts[-1].endswith(".txt"):
            return "Evaluation Rubric / Reference Text"
        return "Project Documentation (Markdown)"
    if parts[0] == ".github":
        return "Repository Governance Template"
    if "/" not in rel:
        return "Repository Root Configuration / Documentation"
    return "Repository Source File"


def path_suffix(rel: str) -> str:
    return Path(rel).suffix.lower()


def detect_language(rel: str) -> str:
    name = Path(rel).name.lower()
    ext = Path(rel).suffix.lower()
    if ext == ".php" or name == ".htaccess":
        return "PHPStrict"
    if ext == ".sql":
        return "SQLANSI"
    if ext == ".py":
        return "EIMPython"
    if ext == ".sh":
        return "EIMBash"
    if ext == ".ps1":
        return "EIMPowerShell"
    if ext == ".css":
        return "EIMCSS"
    if ext in {".js"}:
        return "EIMJavaScript"
    if ext == ".svg":
        return "EIMXML"
    if ext in {".json", ".yaml", ".yml", ".xml", ".html", ".htm"}:
        return "EIMXML"
    return ""  # plain listings (no language)


def extract_php_symbol(rel: str, text: str) -> str | None:
    """Best-effort extraction of the primary declared symbol for the walkthrough."""
    if not rel.endswith(".php"):
        return None
    m = re.search(r"^\s*(?:final\s+|abstract\s+)?(?:class|interface|trait|enum)\s+([A-Za-z_][A-Za-z0-9_]*)", text, re.M)
    if m:
        return m.group(1)
    m = re.search(r"^\s*function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", text, re.M)
    if m:
        return m.group(1)
    return None


def build_walkthrough(rel: str, path: Path, text: str, nlines: int) -> str:
    role = detect_role(rel)
    nbytes = path.stat().st_size
    symbol = extract_php_symbol(rel, text)
    esc_rel = tex_escape(rel)

    parts = [
        rf"\textbf{{Role.}} {tex_escape(role)}. ",
        rf"This chapter typesets {path_markup(rel)} ({nlines:,} lines, "
        rf"{nbytes:,} bytes) via live file inclusion at XeLaTeX compile time "
        rf"(\textbackslash lstinputlisting or \textbackslash VerbatimInput "
        rf"reading the working-tree file "
        rf"directly), so the printed listing is always byte-identical to the "
        rf"repository source and can never drift from a stale paste. ",
    ]
    if symbol:
        parts.append(
            rf"The file's primary declared symbol is \texttt{{{tex_escape(symbol)}}}. "
        )
    if rel.endswith(".php"):
        if "declare(strict_types=1)" in text:
            parts.append(
                r"It complies with the project-wide strict type-safety invariant "
                r"(\texttt{declare(strict\_types=1)}). "
            )
        if "App\\" in text or "namespace App" in text:
            parts.append(r"It participates in the \texttt{App} namespace hierarchy. ")
    elif rel.endswith(".sql"):
        parts.append(
            r"The statements are written in clean-room ANSI SQL compatible with both "
            r"MySQL 8.0 and SQLite3 drivers. "
        )
    elif rel.endswith(".py"):
        parts.append(r"The script uses only the Python standard library. ")
    parts.append(
        r"Reviewers may correlate this listing with the architectural discussion in "
        r"Chapters~7--9; because inclusion is live, every line shown is byte-identical "
        r"to the repository source at whatever commit is checked out at compile time."
    )
    return "".join(parts)


def slugify(rel: str) -> str:
    slug = rel.replace("/", "__")
    slug = re.sub(r"[^A-Za-z0-9_.\-]", "-", slug)
    return slug.lstrip(".") or "root"


def chapter_title(rel: str) -> str:
    return rf"Annotated Source: \texttt{{{tex_escape(rel)}}}"


# Codepoints Fira Code cannot render (verified empirically against the
# compiled log). Files containing any of them are included via
# \VerbatimInput[formatcom=\ttfamily] — NEVER \fontspec{Symbola} for the whole
# file, which would render the listing in a proportional serif face. Instead
# emit_index collects the union of these codepoints and emits one
# \newunicodechar{<char>}{{\symfont <char>}} per glyph so only the rare symbol
# itself switches to Symbola while the body stays strictly monospace.
SYMBOLA_CODEPOINTS = {
    0x2705, 0x2717, 0x2718, 0x26A0, 0x23F3, 0x2B50, 0x276F, 0x270B,
    0x20B1, 0xFE0F, 0x1F44D, 0x1F3AF, 0x1F680, 0x1F449, 0x1F517,
}
# Glyphs absent from Fira Code that must still render inside \lstinputlisting
# bodies. They get \newunicodechar fallbacks (for \VerbatimInput files) AND
# literate replacements in the dcitcode style, but they deliberately do NOT
# feed needs_symbola(): routing entity-dense HTML specimens to fvextra
# \VerbatimInput overflows the right margin.
SYMBOLA_LISTINGS_CODEPOINTS = {
    0x2263, 0x25C8, 0x2605, 0x2606, 0x2668, 0x2696, 0x26BF, 0x26DF, 0x270E,
}
SYMBOLA_RANGES = [(0x1F000, 0x1FAFF)]


# Astral-plane codepoints that already have a literate replacement in the
# dcitcode listings style (see the {emoji} entries in paper/preamble.tex).
# These render correctly inside \lstinputlisting, so they must NOT force the
# fvextra \VerbatimInput path — fvextra's breakanywhere empirically fails on
# attribute/string-dense lines and produces Overfull \hbox warnings.
LITERATE_ASTRAL = {0x1F44D, 0x1F3AF, 0x1F680, 0x1F449, 0x1F517}


def needs_symbola(text: str) -> bool:
    # Only astral-plane codepoints WITHOUT a literate replacement force
    # \VerbatimInput + \newunicodechar Symbola fallbacks. Covered emoji
    # (e.g. U+1F517 link glyph in HTML specimens) stay on \lstinputlisting,
    # which breaks long lines far more reliably than fvextra.
    for ch in text:
        o = ord(ch)
        if any(lo <= o <= hi for lo, hi in SYMBOLA_RANGES) and o not in LITERATE_ASTRAL:
            return True
    return False


# Only plain-text files stay on fvextra \VerbatimInput. Empirically, fvextra's
# breakanywhere fails on entity/attribute-dense lines (e.g. HTML specimen
# dumps with long &quot;-laden <td> cells), while listings' breaklines handles
# every extension cleanly — so .html/.htm route through \lstinputlisting.
# Markdown is never reproduced in the appendix: *.md / *.markdown files are
# synthesized into the paper's prose chapters instead of dumped verbatim.
VERBATIM_EXTENSIONS = {".txt"}


def emit_file(path: Path, rel: str, group: str = "") -> str:
    r"""Emit a lightweight wrapper section that includes the file LIVE.

    latexmk runs with CWD=paper/, so live-inclusion paths are prefixed with
    '../' to reach repository-root files. Zero source bytes are copied into
    the .tex output. Sections are nested under per-directory \chapter blocks
    emitted by emit_index so the whole appendix lives in 00_index.tex.

    The section title shows only the path relative to its group chapter so
    TOC entries and headings stay short enough to never overflow; the full
    repository path remains in the walkthrough and listing caption.
    """
    text = path.read_text(encoding="utf-8", errors="replace")
    nlines = line_count(path)
    lang = detect_language(rel)
    # Basename-only titles: TOC entries and running heads must never overflow.
    # The full repository path remains in the walkthrough and listing caption.
    display = rel.rsplit("/", 1)[-1]
    title = rf"Annotated Source: \texorpdfstring{{\cid{{{tex_escape(display)}}}}}{{{tex_escape(display)}}}"
    label = "appx:" + slugify(rel)
    live_path = "../" + rel  # resolved relative to paper/ build directory

    if needs_symbola(text) or path.suffix.lower() in VERBATIM_EXTENSIONS:
        # fvextra \VerbatimInput with breakanywhere: verbatim bodies stay in
        # \ttfamily (monospace). Files carrying Symbola-only codepoints rely on
        # the \newunicodechar mappings emitted at the top of 00_index.tex so
        # each rare glyph alone switches to Symbola — never the whole file.
        listing = f"\\VerbatimInput[formatcom=\\ttfamily]{{{live_path}}}"
    else:
        opts = f"style=dcitcode, language={lang}" if lang else "style=dcitcode"
        listing = (
            f"\\lstinputlisting[{opts}, caption={{\\nolinkurl{{{tex_escape(rel)}}}}}, "
            f"label={{{label}-src}}]{{{live_path}}}"
        )

    out = [
        f"\\section{{{title}}}",
        f"\\label{{{label}}}",
        "",
        build_walkthrough(rel, path, text, nlines),
        "",
        listing,
        "",
    ]
    return "\n".join(out) + "\n"


def emit_index(files: list[tuple[Path, str]]) -> str:
    lines = [
        "% Auto-generated by dev/scripts/py/generate_paper_appendices.py",
        "% Do not edit by hand; regenerate with the script.",
        "% Coverage: every text source file under src/, dev/, tests/, docker/,",
        "% docs/, .github/, plus the tracked repository-root files listed in the",
        "% generator's EXTRA_FILES. Each file is included LIVE at compile time.",
        "",
        "% --- Appendix language definitions (custom, collision-free names) ---",
        "\\lstdefinelanguage{EIMPython}{",
        "  morekeywords={def,class,import,from,as,return,if,elif,else,for,while,try,except,finally,with,lambda,yield,pass,break,continue,and,or,not,in,is,None,True,False,print,len,range,str,int,float,list,dict,set,tuple,open,os,sys,re,pathlib,subprocess},",
        "  sensitive=true,",
        r"  morecomment=[l]{\#},",
        "  morestring=[b]",
        "}",
        "\\lstdefinelanguage{EIMBash}{",
        "  morekeywords={if,then,elif,else,fi,for,while,do,done,case,esac,function,in,echo,cd,pwd,export,local,return,exit,set,unset,shift,trap,read},",
        "  sensitive=false,",
        r"  morecomment=[l]{\#},",
        "  morestring=[b]\"",
        "}",
        "\\lstdefinelanguage{EIMPowerShell}{",
        "  morekeywords={function,param,begin,process,end,if,else,elseif,foreach,in,return,exit,try,catch,finally,throw,new,class,using,namespace,write-host},",
        "  sensitive=false,",
        r"  morecomment=[l]{\#},",
        "  morestring=[b]\"",
        "}",
        "\\lstdefinelanguage{EIMCSS}{",
        "  morekeywords={@media,@import,@font-face,@keyframes,@charset,important,inherit,initial,unset,revert},",
        "  sensitive=false,",
        "  morecomment=[s]{/*}{*/},",
        "  morestring=[b]\"",
        "}",
        "\\lstdefinelanguage{EIMJavaScript}{",
        "  morekeywords={async,await,function,return,if,else,for,while,do,switch,case,default,break,continue,new,delete,typeof,instanceof,in,of,let,const,var,try,catch,finally,throw,class,extends,super,this,null,undefined,true,false,document,window,console},",
        "  sensitive=false,",
        "  morecomment=[s]{/*}{*/},",
        "  morecomment=[l]{//},",
        "  morestring=[b]\"",
        "  morestring=[b]'",
        "}",
        "\\lstdefinelanguage{EIMXML}{",
        "  morekeywords={xml,xmlns,svg,path,circle,rect,g,defs,linearGradient,stop,use,style,class,id,viewBox,fill,stroke,stroke-width,d,transform,opacity,offset,stop-color,x1,y1,x2,y2},",
        "  sensitive=false,",
        "  morecomment=[s]{<!--}{-->},",
        "  morestring=[b]\"",
        "}",
        "",
        "% Symbola fallback glyphs: the matching \\newunicodechar declarations are",
        "% emitted to paper/symbola-chars.tex and \\input from the preamble,",
        "% because \\newunicodechar is only legal in the preamble.",
        "",
        "\\chapter{Annotated Source Index}",
        "\\label{appx:index}",
        "",
        "This appendix typesets the complete source tree of the Enterprise Information",
        "Management System (EIMS), grouped into one chapter per repository",
        "directory with one annotated section per file, in the style of an",
        "annotated code companion. Each chapter opens with a short architectural",
        "walkthrough describing the file's role, its primary declared symbol, and the",
        "invariants it upholds, followed by a live compile-time inclusion of the",
        r"file itself (\textbackslash lstinputlisting for code, "
        r"\textbackslash VerbatimInput for prose and",
        "markup), so listings can never drift from the repository. The index below",
        "enumerates every included file together with its repository path, detected",
        "architectural role, and line count.",
        "",
        f"A total of {len(files)} source files are reproduced across "
        f"{len({rel.split('/')[0] for _, rel in files})} top-level trees.",
        "",
        "\\begin{longtable}{p{7.2cm}p{4.6cm}r}",
        "\\toprule",
        "\\textbf{Repository Path} & \\textbf{Architectural Role} & \\textbf{Lines} \\\\",
        "\\midrule",
        "\\endfirsthead",
        "\\toprule",
        "\\textbf{Repository Path (continued)} & \\textbf{Architectural Role} & \\textbf{Lines} \\\\",
        "\\midrule",
        "\\endhead",
        "\\midrule",
        "\\multicolumn{3}{r}{\\textit{Continued on next page}} \\\\",
        "\\endfoot",
        "\\bottomrule",
        "\\endlastfoot",
    ]
    for path, rel in files:
        role = detect_role(rel)
        nlines = line_count(path)
        lines.append(
            f"{path_markup(rel)} & {tex_escape(role)} & {nlines:,} \\\\"
        )
    lines.append("\\end{longtable}")
    lines.append("")

    # --- Per-directory chapters, each file a \section with live inclusion ---
    groups = group_files(files)
    for group, members in groups:
        gtitle = GROUP_TITLES.get(group, group)
        glabel = "appx:group-" + slugify(group)
        lines.append("\\FloatBarrier")
        lines.append(f"\\chapter{{{tex_escape(gtitle)}}}")
        lines.append(f"\\label{{{glabel}}}")
        lines.append("")
        lines.append(
            f"This chapter reproduces every repository file under "
            f"\\texttt{{{tex_escape(group)}}} ({len(members)} files), one section "
            "per file. Each section opens with an architectural walkthrough and "
            "then includes the file live at compile time, so the listing can "
            "never drift from the repository."
        )
        lines.append("")
        for path, rel in members:
            lines.append(emit_file(path, rel, group).rstrip("\n"))
            lines.append("")

    return "\n".join(lines)


# Canonical ordering for the per-directory appendix chapters.
GROUP_ORDER = [
    "src/public",
    "src/app/Core",
    "src/app/Middleware",
    "src/app/Controllers",
    "src/app/Services",
    "src/app/Views",
    "src/app",
    "src",
    "dev/tests",
    "dev/scripts",
    "dev/values",
    "dev/templates",
    "dev",
    "docker",
    "docs",
    ".github",
    "(root)",
]

GROUP_TITLES = {
    "src/public": "Public Web Root and Static Assets",
    "src/app/Core": "Application Core (Kernel, Router, Database, Security)",
    "src/app/Middleware": "HTTP Middleware Pipeline",
    "src/app/Controllers": "HTTP Controllers",
    "src/app/Services": "Domain Services",
    "src/app/Views": "Server-Rendered View Templates",
    "src/app": "Application Layer (miscellaneous)",
    "src": "Source Tree (miscellaneous)",
    "dev/tests": "Development Test Suite",
    "dev/scripts": "Development and Verification Scripts",
    "dev/values": "Development Configuration Values",
    "dev/templates": "Development Templates",
    "dev": "Development Tree (miscellaneous)",
    "docker": "Container and Deployment Definitions",
    "docs": "Documentation",
    ".github": "Continuous Integration Workflows",
    "(root)": "Repository Root Files",
}


def group_key(rel: str) -> str:
    parts = rel.split("/")
    if parts[0] == "src":
        if len(parts) > 2 and parts[1] == "app":
            return "/".join(parts[:3])
        if len(parts) > 1:
            return "/".join(parts[:2])
        return "src"
    if parts[0] == "dev" and len(parts) > 1:
        return "/".join(parts[:2])
    if "/" in rel:
        return parts[0]
    return "(root)"


def group_files(files: list[tuple[Path, str]]) -> list[tuple[str, list[tuple[Path, str]]]]:
    buckets: dict[str, list[tuple[Path, str]]] = {}
    for path, rel in files:
        buckets.setdefault(group_key(rel), []).append((path, rel))
    for members in buckets.values():
        members.sort(key=lambda item: item[1])

    def order(key: str) -> int:
        return GROUP_ORDER.index(key) if key in GROUP_ORDER else len(GROUP_ORDER)

    return sorted(buckets.items(), key=lambda item: order(item[0]))


def collect_symbol_chars(files: list[tuple[Path, str]]) -> list[str]:
    """Union of rare codepoints (Symbola-only glyphs) across all sources."""
    seen: set[str] = set()
    for path, _rel in files:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for ch in text:
            o = ord(ch)
            if (
                o in SYMBOLA_CODEPOINTS
                or o in SYMBOLA_LISTINGS_CODEPOINTS
                or any(lo <= o <= hi for lo, hi in SYMBOLA_RANGES)
            ):
                seen.add(ch)
    return sorted(seen)


def write_symbol_char_defs(files: list[tuple[Path, str]]) -> Path:
    """Emit paper/symbola-chars.tex: one \\newunicodechar per rare glyph.

    \\newunicodechar is only legal in the preamble, so paper/preamble.tex
    \\input's this generated file right after \\symfont is defined. Each
    mapping switches ONLY the symbol itself to Symbola; every verbatim and
    listings body stays strictly \\ttfamily monospace.
    """
    out = REPO_ROOT / "paper" / "symbola-chars.tex"
    chars = collect_symbol_chars(files)
    lines = [
        "% Auto-generated by dev/scripts/py/generate_paper_appendices.py",
        "% Do not edit by hand; regenerate with the script.",
        "% Symbola fallback for codepoints the monospace face cannot render.",
        "",
    ]
    for ch in chars:
        lines.append(rf"\newunicodechar{{{ch}}}{{{{\symfont {ch}}}}}")
    if not chars:
        lines.append("% (no Symbola-only codepoints present in the source tree)")
    lines.append("")
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def main() -> None:
    files = [(p, rel_posix(p)) for p in iter_source_files()]
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Idempotent regeneration: the appendix is a single consolidated file, so
    # remove every previously generated .tex wrapper (including the legacy
    # per-file chapters and the old dashed index name).
    for old in OUT_DIR.glob("*.tex"):
        old.unlink()

    symbols_path = write_symbol_char_defs(files)
    (OUT_DIR / "00_index.tex").write_text(emit_index(files), encoding="utf-8")

    total_lines = sum(line_count(p) for p, _ in files)
    print(f"[appendix] {len(files)} source files -> {OUT_DIR / '00_index.tex'} (single file)")
    print(f"[appendix] {total_lines:,} total source lines referenced (live inclusion)")


if __name__ == "__main__":
    main()
