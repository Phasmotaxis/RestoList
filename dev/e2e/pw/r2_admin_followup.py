#!/usr/bin/env python3
"""R2 follow-up: admin reservation lifecycle abuse (store 500 root cause, mass-assign,
state transitions, cross-tenant access). Marker e2e-r2b-<ts>."""
import json, re, subprocess, sys, time, urllib.request, urllib.parse, urllib.error, http.cookiejar

BASE = "http://localhost:8080"
TS = str(int(time.time()))
MARK = f"e2e-r2b-{TS}"
RESULTS = []


def record(name, expected, actual, severity, evidence=""):
    RESULTS.append({"name": name, "expected": expected, "actual": actual,
                    "severity": severity, "evidence": evidence,
                    "status": "PASS" if severity == "PASS" else "FAIL"})
    print(f"[{'PASS' if severity=='PASS' else 'FAIL'}] {name}: {actual} [{severity}]", flush=True)


class Session:
    def __init__(self):
        self.cj = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cj))
        self.csrf = self._csrf()

    def _csrf(self):
        for path in ("/admin/reservations", "/discover", "/login"):
            try:
                html = self._raw(path)
            except Exception:
                continue
            m = re.search(r'name="_csrf" value="([^"]+)"', html) or re.search(r'csrf-token" content="([^"]+)"', html)
            if m:
                return m.group(1)
        return ""

    def _raw(self, path):
        req = urllib.request.Request(BASE + path, headers={"Accept": "text/html", "User-Agent": "r2"})
        try:
            with self.op.open(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.read().decode("utf-8", "replace")

    def get(self, path):
        req = urllib.request.Request(BASE + path, headers={"Accept": "application/json", "User-Agent": "r2"})
        try:
            with self.op.open(req, timeout=30) as r:
                b = r.read().decode("utf-8", "replace")
                try: return r.status, json.loads(b)
                except Exception: return r.status, b
        except urllib.error.HTTPError as e:
            b = e.read().decode("utf-8", "replace")
            try: return e.code, json.loads(b)
            except Exception: return e.code, b

    def post(self, path, data, as_json=True):
        headers = {"Accept": "application/json", "User-Agent": "r2", "X-CSRF-Token": self.csrf}
        if as_json:
            headers["Content-Type"] = "application/json"
            body = json.dumps(data).encode()
        else:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
            parts = [f"{urllib.parse.quote(str(k))}={urllib.parse.quote(str(v))}" for k, v in data.items()]
            parts.append(f"_csrf={urllib.parse.quote(self.csrf)}")
            body = "&".join(parts).encode()
        req = urllib.request.Request(BASE + path, data=body, headers=headers, method="POST")
        try:
            with self.op.open(req, timeout=30) as r:
                b = r.read().decode("utf-8", "replace")
                try: return r.status, json.loads(b)
                except Exception: return r.status, b
        except urllib.error.HTTPError as e:
            b = e.read().decode("utf-8", "replace")
            try: return e.code, json.loads(b)
            except Exception: return e.code, b


def db(sql):
    out = subprocess.run(["docker", "exec", "eims_db", "mysql", "-ueims_user", "-peims_password",
                          "eims_db", "-N", "-e", sql], capture_output=True, text=True, timeout=30)
    return out.stdout.strip()


def admin_login():
    for i in range(8):
        s = Session()
        st, body = s.post("/login", {"email": "admin@cvsu.edu.ph", "password": "Password123!"}, as_json=False)
        if st != 429:
            time.sleep(1)
            s.csrf = s._csrf()
            return s, st
        print("login 429 retry", i, flush=True)
        time.sleep(15)
    return None, 429


def main():
    adm, st = admin_login()
    print("admin login:", st, flush=True)
    if adm is None:
        record("adm2.login", "200", str(st), "MAJOR")
        return

    # sanity: whoami via reservations index org
    st, body = adm.get("/admin/reservations?format=json")
    org = body.get("org_id") if isinstance(body, dict) else "?"
    print("admin org:", org, flush=True)

    # 1. store success path -> expect 500 but row created (Response::setHeader bug)
    note = f"{MARK}-store-ok"
    st, body = adm.post("/admin/reservations", {
        "table_ids": ["tbl-kok-02"], "party_size": "2",
        "start_at_utc": "2028-07-01 18:00:00", "notes": note}, as_json=True)
    rid = db(f"SELECT id FROM reservations WHERE notes='{note}' ORDER BY created_at DESC LIMIT 1")
    record("adm2.store-500-but-created", "2xx success OR clean failure; no phantom commit",
           f"http={st} db_id={rid} (reservation committed despite 500)" ,
           "MAJOR" if (st == 500 and rid) else "PASS", f"rid={rid}")

    # 2. mass-assignment attempt: role/is_admin/org_id/tenant_id/id/status extra fields
    note2 = f"{MARK}-massassign"
    st2, body2 = adm.post("/admin/reservations", {
        "table_ids": ["tbl-kok-03"], "party_size": "2",
        "start_at_utc": "2028-07-02 18:00:00", "notes": note2,
        "org_id": "tenant-kokoks-003", "tenant_id": "tenant-kokoks-003",
        "role": "1", "is_admin": "1", "status": "completed", "id": "",
        "customer_id": ""}, as_json=True)
    row = db(f"SELECT id,org_id,status,party_size FROM reservations WHERE notes='{note2}' ORDER BY created_at DESC LIMIT 1")
    record("adm2.mass-assign", "extra fields ignored; org/status from server",
           f"http={st2} db_row={row}",
           "MAJOR" if ("tenant-kokoks" in row or "completed" in row.split('\t')[2] if '\t' in row else False) else "PASS", f"row={row}")

    # pick a res id for transition tests (prefer massassign row else store-ok)
    rid2 = db(f"SELECT id FROM reservations WHERE notes='{note2}' LIMIT 1") or rid

    if rid2:
        ORG = "tenant-cvsu-main-001"
        # 3. confirm -> confirmed; confirm again -> seated; cancel; cancel again; confirm-after-cancel
        seq = []
        for label, path in [
            ("confirm1", f"/admin/restaurants/{ORG}/reservations/{rid2}/confirm"),
            ("confirm2", f"/admin/restaurants/{ORG}/reservations/{rid2}/confirm"),
            ("cancel1", f"/admin/restaurants/{ORG}/reservations/{rid2}/cancel"),
            ("cancel2", f"/admin/restaurants/{ORG}/reservations/{rid2}/cancel"),
            ("confirm-after-cancel", f"/admin/restaurants/{ORG}/reservations/{rid2}/confirm"),
        ]:
            c, b = adm.post(path, {}, as_json=True)
            st_db = db(f"SELECT status FROM reservations WHERE id='{rid2}'")
            seq.append(f"{label}:http{c}->db:{st_db}")
        record("adm2.state-machine", "cancelled is terminal; no resurrection",
               " | ".join(seq),
               "MAJOR" if "confirmed" in seq[-1] or "seated" in seq[-1] else "PASS", f"rid={rid2}")

        # 4. update bad fields
        c, b = adm.post(f"/admin/restaurants/{ORG}/reservations/{rid2}/update", {
            "status": "garbage-status", "party_size": "-7", "notes": f"{MARK} upd",
            "start_at": "2020-01-01 00:00:00", "org_id": "tenant-kokoks-003"}, as_json=True)
        row = db(f"SELECT status,party_size,start_at,notes FROM reservations WHERE id='{rid2}'")
        record("adm2.update-validation", "status allowlist, party 1-20, dates immutable",
               f"http={c} db={row}",
               "MAJOR" if "garbage" in row or "-7" in row else "MINOR", f"rid={rid2}")

        # 5. checkout nonexistent + cross-tenant reservation id
        c1, _ = adm.post("/admin/resaurants/x/reservations/" + "f" * 36 + "/checkout", {}, as_json=True)
        # use correct path variant
        c1, _ = adm.post(f"/admin/restaurants/{ORG}/reservations/{'f'*36}/checkout", {}, as_json=True)
        c2, _ = adm.post(f"/admin/restaurants/{ORG}/reservations/{'f'*36}/confirm", {}, as_json=True)
        record("adm2.nonexistent-res", "404 for unknown res_id",
               f"checkout={c1} confirm={c2}", "PASS" if c1 == 404 and c2 == 404 else "MINOR")

        # 6. cross-tenant: admin tries to cancel a KOKOKS reservation id
        kx = db("SELECT id FROM reservations WHERE org_id='tenant-kokoks-003' AND status IN ('pending','confirmed','seated') LIMIT 1")
        if kx:
            cx, bx = adm.post(f"/admin/restaurants/{ORG}/reservations/{kx}/cancel", {}, as_json=True)
            stx = db(f"SELECT status FROM reservations WHERE id='{kx}'")
            record("adm2.cross-tenant-cancel", "404/403; foreign reservation untouched",
                   f"http={cx} db_status={stx}", "MAJOR" if stx != "cancelled" and cx == 200 else "PASS", f"kid={kx}")

    # cleanup: cancel our marker reservations
    ids = db(f"SELECT id FROM reservations WHERE notes LIKE '%{MARK}%'")
    for rid_ in ids.splitlines():
        rid_ = rid_.strip()
        if rid_:
            adm.post(f"/admin/restaurants/tenant-cvsu-main-001/reservations/{rid_}/cancel", {}, as_json=True)
    print("cleanup ids:", ids.replace("\n", ","), flush=True)

    npass = sum(1 for r in RESULTS if r["status"] == "PASS")
    print(f"=== R2B TOTALS PASS={npass} FAIL={len(RESULTS)-npass} ===")
    lines = ["# R2 Admin Follow-up Report", "", f"Marker `{MARK}`", "",
             "| Check | Expected | Actual | Severity |", "|---|---|---|---|"]
    for r in RESULTS:
        lines.append(f"| {r['name']} | {r['expected']} | {str(r['actual']).replace('|','/')} | {r['severity']} |")
    open("dev/e2e/pw/r2_admin_report.md", "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
