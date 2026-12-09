# R2 Admin Follow-up Report

Marker `e2e-r2b-1796799720`

| Check | Expected | Actual | Severity |
|---|---|---|---|
| adm2.store-500-but-created | 2xx success OR clean failure; no phantom commit | http=500 db_id=952559db70211ae7cb94a854edf820c8c40b (reservation committed despite 500) | MAJOR |
| adm2.mass-assign | extra fields ignored; org/status from server | http=500 db_row=08cadea15666aa2df4ceac1ee2d97e4856b5	tenant-cvsu-main-001	pending	2 | PASS |
| adm2.state-machine | cancelled is terminal; no resurrection | confirm1:http200->db:confirmed / confirm2:http200->db:seated / cancel1:http200->db:cancelled / cancel2:http200->db:cancelled / confirm-after-cancel:http200->db:confirmed | MAJOR |
| adm2.update-validation | status allowlist, party 1-20, dates immutable | http=200 db=garbage-status	-7	2028-07-02 18:00:00	e2e-r2b-1796799720 upd | MAJOR |
| adm2.nonexistent-res | 404 for unknown res_id | checkout=404 confirm=404 | PASS |
| adm2.cross-tenant-cancel | 404/403; foreign reservation untouched | http=404 db_status=pending | PASS |
