# GT1 Authed Rerun — E2E Report

Run: 2026-12-09T08:48:17.495505+00:00  BASE=http://localhost:8080  agent=e2e-gt1-1796806086

| Check | Expected | Actual | Status | Severity | Evidence |
|-------|----------|--------|--------|----------|----------|
| admin login | land /admin/dashboard | url=http://localhost:8080/admin/dashboard | PASS | BLOCKER | dev/e2e/pw/shots/gt1/admin_login.png |
| app.js count admin dashboard | == 1 | count=1 | PASS | MAJOR |  |
| admin waitlist page | 200 + entries table | status=200 tables=1 err=False | PASS | MAJOR | dev/e2e/pw/shots/gt1/admin_waitlist.png |
| superadmin login | land /superadmin/dashboard | url=http://localhost:8080/superadmin/dashboard | PASS | BLOCKER | dev/e2e/pw/shots/gt1/sa_login.png |
| app.js count superadmin dashboard | == 1 | count=1 | PASS | MAJOR |  |
| pending reservation create | reservation created in ledger | created=True opt=tbl-230e0d40aaedfb1a | PASS | MAJOR | dev/e2e/pw/shots/gt1/pending_created.png |
| pending reservation actions | Confirm/No-Show/Cancel render | row='2027-02-07 19:00:00	e2e-1796566062-T1,	2 guests	pending	e2e-gt1-1796806086-pending	 Confirm   No-Show   Cancel' buttons=['Confirm', 'No-Show', 'Cancel'] | PASS | MAJOR | dev/e2e/pw/shots/gt1/pending_actions.png |
| pending reservation cancel | cancelled via UI | url=http://localhost:8080/admin/reservations | PASS | NIT | dev/e2e/pw/shots/gt1/pending_cancelled.png |
| superadmin KPIs | stat numbers non-zero/plausible | values=['14', '3', '191', '841'] | PASS | MAJOR | dev/e2e/pw/shots/gt1/sa_dashboard.png |
| org target found | e2e org row exists | org=e2e-gt1-1796805182-upd | PASS | MAJOR |  |
| org update submit | redirect to organizations list (not JSON) | url=http://localhost:8080/superadmin/organizations post_status={'code': 302} | PASS | BLOCKER | dev/e2e/pw/shots/gt1/org_updated.png |
| org update persisted | name+is_active saved | name=e2e-gt1-1796806086-upd is_active=True wanted=True | PASS | BLOCKER | dev/e2e/pw/shots/gt1/org_persisted.png |

**TOTALS: PASS=12 FAIL=0 SKIP=0**
