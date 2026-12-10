#!/usr/bin/env python3
"""Mass user/account stress seeder for EIMS.

Generates tens of thousands of user accounts distributed across the
*existing* restaurant tenants (no new tenants, so /discover stays clean),
plus audit-log volume, to stress the users table, admin user directories,
and superadmin consoles.

Zero external Python dependencies (pure stdlib). Reuses the bcrypt hash
for Password123! so seeded accounts are login-capable for evaluation.
"""

import argparse
import subprocess
import sys
import time
import uuid
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
DEFAULT_BCRYPT_HASH = "$2y$10$pBfdqS2Ky8Tzq6dvOQPEdeDVr2xWzXvldmf5kAR6upGYHZ3V/CHra"  # Password123!

FIRST_NAMES = [
    "Jose", "Maria", "Juan", "Ana", "Pedro", "Rosa", "Miguel", "Elena",
    "Ricardo", "Carmen", "Andres", "Luz", "Fernando", "Teresa", "Ramon",
    "Corazon", "Eduardo", "Perla", "Roberto", "Fe", "Manuel", "Divine",
    "Antonio", "Grace", "Francisco", "Hope", "Gabriel", "Faith", "Rafael",
    "Joy", "Daniel", "Angel", "Mark", "Jenny", "Paolo", "Karen", "Victor",
]
LAST_NAMES = [
    "Santos", "Reyes", "Cruz", "Bautista", "Ocampo", "Garcia", "Mendoza",
    "Torres", "Flores", "Rivera", "Gutierrez", "Castillo",
    "Fernandez", "Lopez", "Dela Cruz", "Ramos", "Aquino", "Navarro",
    "Salazar", "Mercado", "Aguilar", "Rosales", "Padilla", "Soriano",
]


class MysqlRunner:
    def __init__(self, user: str = "eims_user", password: str = "eims_password", dbname: str = "eims_db"):
        self.cmd = [
            "docker", "compose", "exec", "-T", "db",
            "mysql", f"-u{user}", f"-p{password}", dbname,
        ]
        self.proc = subprocess.Popen(
            self.cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True,
        )

    def write(self, sql: str) -> None:
        if self.proc.stdin:
            try:
                self.proc.stdin.write(sql)
                self.proc.stdin.flush()
            except BrokenPipeError:
                _, stderr = self.proc.communicate()
                raise RuntimeError(f"MySQL process exited unexpectedly: {stderr.strip()}")

    def scalar(self, sql: str) -> str:
        self.proc.stdin.write(sql + ";\n")
        self.proc.stdin.flush()
        raise RuntimeError("scalar() unsupported on streaming runner; use query()")

    def commit(self) -> None:
        self.write("COMMIT;\n")

    def close(self) -> None:
        if self.proc.stdin:
            self.proc.stdin.close()
        _, stderr = self.proc.communicate()
        if self.proc.returncode != 0:
            raise RuntimeError(f"MySQL error: {stderr.strip()}")


def mysql_query(sql: str) -> str:
    out = subprocess.run(
        ["docker", "compose", "exec", "-T", "db", "mysql",
         "-ueims_user", "-peims_password", "eims_db", "-N", "-e", sql],
        capture_output=True, text=True, cwd=REPO_ROOT,
    )
    if out.returncode != 0:
        raise RuntimeError(f"MySQL query failed: {out.stderr.strip()}")
    return out.stdout.strip()


def seed(users: int, audit_logs: int, batch_size: int) -> None:
    tenant_rows = mysql_query("SELECT id, subdomain FROM tenants WHERE is_active = 1")
    tenants = []
    for line in tenant_rows.splitlines():
        parts = line.split("\t")
        if len(parts) == 2:
            tenants.append((parts[0], parts[1]))
    if not tenants:
        raise RuntimeError("No active tenants found; run migrations/seeds first.")

    print(f"[START] Stress-seeding {users} users across {len(tenants)} existing tenants (+{audit_logs} audit logs)")

    runner = MysqlRunner()
    runner.write("START TRANSACTION;\n")

    u_start = time.time()
    user_ids: list[str] = []
    for chunk_start in range(0, users, batch_size):
        chunk_end = min(chunk_start + batch_size, users)
        rows = []
        for i in range(chunk_start, chunk_end):
            u_id = f"usr-{uuid.uuid4().hex[:12]}"
            user_ids.append(u_id)
            tenant_id, subdomain = tenants[i % len(tenants)]
            email = f"stress.{i:06d}@{subdomain}.cvsu.edu.ph"
            fname = f"{FIRST_NAMES[i % len(FIRST_NAMES)]}{i % 97}"
            lname = f"{LAST_NAMES[i % len(LAST_NAMES)]}{i % 89}"
            # Role mix: mostly customers (32), some staff (4), few floor/kitchen (8/16), rare admins (2)
            role_mask = 32 if i % 10 else (2 if i % 50 == 0 else (8 if i % 7 == 0 else (16 if i % 11 == 0 else 4)))
            rows.append(
                f"('{u_id}', '{tenant_id}', '{email}', '{DEFAULT_BCRYPT_HASH}', '{fname}', '{lname}', {role_mask})"
            )
        runner.write(
            "INSERT INTO users (id, tenant_id, email, password_hash, first_name, last_name, role_mask) VALUES\n"
            + ",\n".join(rows) + ";\n"
        )
    runner.commit()
    print(f"[DONE] Users created in {time.time() - u_start:.2f}s")

    if audit_logs > 0:
        a_start = time.time()
        actions = ["LOGIN", "LOGOUT", "CREATE", "UPDATE", "DELETE", "EXPORT", "APPROVE", "REJECT"]
        entities = ["users", "reservations", "menu_items", "dining_tables", "reviews", "audit_logs"]
        for chunk_start in range(0, audit_logs, batch_size):
            chunk_end = min(chunk_start + batch_size, audit_logs)
            rows = []
            for i in range(chunk_start, chunk_end):
                log_id = f"log-{uuid.uuid4().hex[:16]}"
                tenant_id, _ = tenants[i % len(tenants)]
                uid = user_ids[i % len(user_ids)] if user_ids else "system"
                action = actions[i % len(actions)]
                entity = entities[i % len(entities)]
                rows.append(
                    f"('{log_id}', '{tenant_id}', '{uid}', '{action}', '{entity}', 'stress-{i:06d}',"
                    f" 'stress-seeded audit entry {i}', '10.0.0.{i % 250 + 1}')"
                )
            runner.write(
                "INSERT INTO audit_logs (id, tenant_id, user_id, action, entity, entity_id, details, ip_address) VALUES\n"
                + ",\n".join(rows) + ";\n"
            )
        runner.commit()
        print(f"[DONE] Audit logs created in {time.time() - a_start:.2f}s")

    runner.close()
    print(f"[COMPLETE] {users} users + {audit_logs} audit logs seeded in {time.time() - u_start:.2f}s total")


def main() -> int:
    parser = argparse.ArgumentParser(description="Mass user stress seeder for EIMS (existing tenants only)")
    parser.add_argument("--users", type=int, default=15000, help="Number of user accounts (default: 15,000)")
    parser.add_argument("--audit-logs", type=int, default=25000, help="Number of audit log rows (default: 25,000)")
    parser.add_argument("--batch-size", type=int, default=500, help="Rows per INSERT batch (default: 500)")
    args = parser.parse_args()

    if args.users < 0 or args.audit_logs < 0 or args.batch_size <= 0:
        parser.error("users/audit-logs must be >= 0 and batch-size > 0")

    seed(args.users, args.audit_logs, args.batch_size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
