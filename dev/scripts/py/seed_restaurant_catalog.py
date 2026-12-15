#!/usr/bin/env python3
"""Restaurant catalog stress seeder for EIMS.

Generates a large, realistic set of listed restaurant tenants (default 110)
with complete relational footprints: dining zones, floor-plan tables, menu
catalogs, approved reviews, upcoming reservations with 15-minute slot locks,
and waitlist entries. Designed to stress-test discovery, availability,
booking, and concierge queries at marketplace scale.

Cross-driver like seed_stress.py: --driver mysql pipes chunked multi-row
INSERTs into `docker compose exec db mysql`; --driver sqlite writes directly
to a SQLite file (storage/fallback.sqlite by default).

All timestamps follow the application's contract: reservations.*_at and
reservation_slots.slot_start_utc store UTC instants; diner-facing PHT
(Asia/Manila) times are converted before insert.

Re-runnable: restaurants whose subdomain already exists are skipped.
"""

import argparse
import random
import re
import sqlite3
import subprocess
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
PHT = timezone(timedelta(hours=8))
UTC = timezone.utc

# ---------------------------------------------------------------------------
# Name generation: curated Filipino restaurant names that also hit the local
# cover-image keyword map (inasal/adobo/lechon/sisig/pandesal/kape/samgyup/
# bulgogi/halo/wing/grill/smokehouse/carinderia/bistro/farm/kokok/kripy/papi).
# ---------------------------------------------------------------------------

DISHES = [
    "Adobo", "Inasal", "Lechon", "Sisig", "Silog", "Pancit", "Halo-Halo",
    "Chicken Wings", "Samgyup", "Bulgogi", "Ihaw-Ihaw", "Kare-Kare",
    "Sinigang", "Leche Flan", "Kakanin", "Brewed Coffee", "Pandesal",
    "Smokehouse Ribs", "Korean Fried Chicken", "Farm Table",
]

PLACES = [
    "Kanto", "Bahay Kainan", "Kusina", "Hapag", "Kainan", "Sarap",
    "Masarap", "Kapehan", "Ihaw", "Kusina ni Aling", "Buko", "Santol",
    "Kamias", "Atis", "Langka", "Sampaguita", "Rosal", "Kamagong",
]

PEOPLE = [
    "Nena", "Inday", "Tatang", "Mang Domeng", "Aling Mayang", "Mang Berting",
    "Tita Saling", "Mang Kulas", "Aling Bebang", "Mang Sio", "Ate Luningning",
    "Mang Inom", "Tita Mercy", "Mang Tasyo", "Aling Puring",
]

SUFFIXES = ["House", "Kitchen", "Co.", "Station", "Express", "Place", "Spot", "Corner", ""]


def slugify(name: str) -> str:
    s = name.lower()
    s = re.sub(r"['’]", "", s)
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")[:60]


def gen_names(count: int, rng: random.Random) -> list[str]:
    names = set()
    # Hand-picked anchors first (guaranteed recognizable brands).
    anchors = [
        "KOKOKS Inasal House", "Dos Tres Adobo Kitchen", "KripyPapi Lechon Co.",
        "Kape at Pandesal", "On D Wings", "Samgyup sa Farm Fresca",
        "Halo-Halo ni Tita Saling", "Sisig Republic", "Ihaw-ihaw Smokehouse",
        "Bahay Kainan ni Mang Domeng", "Korean BBQ Farm Table", "Pandesal Panaderia",
        "Barako Kapehouse", "Sago't Gulaman & Halo-Halo", "Kare-Kare ni Aling Nena",
        "Sinigang sa Kanto", "Leche Flan & Silog House", "Kakanin Corner",
        "Brewed Coffee & Pandesal", "Korean Fried Chicken House", "Farm Fresh Table",
        "Adobong Maynila", "Tsokolate & Adobo", "Lechon Belly Station",
        "Panciteria ni Aling Inday", "Pancit Malabon House", "Kapehan sa Kanto",
        "Masarap na Lechon Spot", "Kusina ni Mang Tasyo", "Hapag Silog Express",
        "Sarap Adobo Place", "Kainan ni Aling Puring", "Buko Pie & Kakanin",
        "Atis Halo-Halo Stand", "Kamias Refreshments", "Langka Farm Kitchen",
        "Sampaguita Cafe", "Rosal Beer Garden", "Kamagong Koffee",
    ]
    for a in anchors:
        names.add(a)
    templates = [
        lambda d, p, s: f"{d} ni {p}",
        lambda d, p, s: f"{p}'s {d} {s}".strip(),
        lambda d, p, s: f"{d} sa {p}",
        lambda d, p, s: f"{p} {d} {s}".strip(),
        lambda d, p, s: f"The {d} {p}",
        lambda d, p, s: f"{d} & Rice {p}",
        lambda d, p, s: f"{p} {d} Express",
        lambda d, p, s: f"Kain Tayo {d} {p}",
        lambda d, p, s: f"{d} House {p}",
        lambda d, p, s: f"Sarap {d} ni {p}",
    ]
    while len(names) < count * 2:
        d = rng.choice(DISHES)
        p = rng.choice(PLACES)
        s = rng.choice(SUFFIXES)
        t = rng.choice(templates)
        names.add(t(d, p, s))
    out = sorted(names)
    rng.shuffle(out)
    return out[:count]


# ---------------------------------------------------------------------------
# Content pools
# ---------------------------------------------------------------------------

MENU_POOL = [
    ("Chicken Adobo", "Tender chicken braised in soy-vinegar garlic sauce", 18500, "Chicken", "Soy"),
    ("Pork Adobo sa Gata", "Adobo simmered in coconut milk with lemongrass", 22000, "Pork", "Coconut, Soy"),
    ("Pork Sinigang sa Sampalok", "Sour tamarind broth with pork, radish, and kangkong", 21000, "Pork", "None"),
    ("Beef Caldereta", "Slow-braised beef in tomato sauce with potatoes and carrots", 24500, "Beef", "None"),
    ("Chicken Inasal", "Charcoal-grilled chicken marinated in annatto and calamansi", 19500, "Chicken", "None"),
    ("Inasal Liempo", "Grilled pork belly with spiced soy-vinegar dip", 23000, "Pork", "Soy"),
    ("Crispy Pata", "Deep-fried pork knuckle with soy-vinegar sauce", 32000, "Pork", "Soy"),
    ("Lechon Kawali", "Crispy fried pork belly with atchara", 28000, "Pork", "Egg"),
    ("Cebu Lechon Belly", "Roast pig belly with garlic rice and soy-liver sauce", 45000, "Pork", "Soy"),
    ("Sisig ni Aling Nena", "Sizzling pork sisig with egg and calamansi", 21000, "Pork", "Egg, Soy"),
    ("Tapsilog", "Marinated beef tapa, fried egg, and garlic rice", 14500, "Beef, Egg", "Soy, Egg"),
    ("Bangsilog", "Sweet-savory pork bangus silog breakfast plate", 13500, "Pork, Egg", "Fish, Egg"),
    ("Chickedilog", "Fried chicken, sunny-side egg, and sinangag", 12500, "Chicken, Egg", "Egg"),
    ("Pancit Canton", "Stir-fried egg noodles with chicken, shrimp, and vegetables", 16000, "Chicken, Shellfish", "Gluten, Shellfish, Soy"),
    ("Pancit Bihon", "Thin rice noodles with shrimp, chicken, and spring onions", 15000, "Chicken, Shellfish", "Shellfish, Soy"),
    ("Pancit Malabon", "Thick noodles in shrimp-anchovy sauce with chicharon", 17500, "Shellfish", "Shellfish, Gluten"),
    ("Pork Menudo", "Pork and liver stew in tomato-sauce gravy", 19500, "Pork", "None"),
    ("Chicken Afritada", "Chicken stewed in tomato sauce with bell peppers", 18500, "Chicken", "None"),
    ("Beef Kaldereta Special", "Extra-tender beef kaldereta with cheese", 26500, "Beef, Dairy", "Dairy"),
    ("Kare-Kare", "Oxtail and vegetables in peanut sauce with bagoong", 24000, "Beef, Peanuts", "Peanuts, Shellfish"),
    ("Halo-Halo Supreme", "Shaved ice with leche flan, ube, beans, and ice cream", 12500, "Vegetarian", "Dairy"),
    ("Sago't Gulaman", "Cold sago and gulaman drink with banana", 6500, "Vegan", "None"),
    ("Fresh Calamansi Juice", "Squeezed calamansi over crushed ice", 5500, "Vegan", "None"),
    ("Brewed Barako Coffee", "Cavite-grown robusta, house blend", 8000, "Vegan", "None"),
    ("Iced Café Latte", "Double shot espresso over cold milk", 11500, "Vegetarian", "Dairy"),
    ("Fresh Pandesal (6 pcs)", "Warm salt bread rolls, baked hourly", 4500, "Vegetarian", "Gluten, Dairy"),
    ("Cheese Pandesal", "Pandesal stuffed with melted cheddar", 6000, "Vegetarian", "Gluten, Dairy"),
    ("Ube Pandesal", "Pandesal with purple yam spread", 6000, "Vegetarian", "Gluten"),
    ("Leche Flan", "Caramel custard slice", 9500, "Vegetarian", "Dairy, Egg"),
    ("Bibingka", "Rice cake with salted egg and cheese, cooked in clay oven", 11000, "Vegetarian", "Egg, Dairy, Gluten"),
    ("Kutsinta", "Steamed rice cake with latik syrup", 8500, "Vegetarian", "Gluten"),
    ("Chicken Wings (6 pcs)", "Crispy wings in your choice of sauce", 22000, "Chicken", "Soy"),
    ("Honey BBQ Wings", "Sticky honey barbecue glaze wings", 24000, "Chicken", "Soy, Sesame"),
    ("Garlic Parmesan Wings", "Wings tossed in garlic butter and parmesan", 24500, "Chicken, Dairy", "Dairy"),
    ("Spicy Korean Wings", "Gochujang-glazed wings with sesame", 25000, "Chicken", "Soy, Sesame"),
    ("Samgyupsal Set", "All-you-can-eat Korean pork belly with sides", 39900, "Pork", "Soy, Sesame"),
    ("Beef Bulgogi", "Marinated beef strips grilled tableside", 42000, "Beef", "Soy, Sesame"),
    ("Spicy Pork Bulgogi", "Pork belly in gochujang marinade", 39000, "Pork", "Soy, Sesame"),
    ("Korean Side Dish Set", "Banchan spread with kimchi and japchae", 12000, "Vegetarian", "Soy, Sesame"),
    ("Kimchi Fried Rice", "Kimchi fried rice with egg and scallions", 18000, "Egg", "Egg, Soy, Sesame"),
    ("Classic Bulalo", "Clear beef bone-marrow broth with pechay and potatoes", 28000, "Beef", "None"),
    ("Chicken Tinola", "Ginger chicken soup with green papaya and malunggay", 19500, "Chicken", "None"),
    ("Ginataang Gulay", "Mixed vegetables in coconut milk", 16500, "Vegetarian", "Coconut"),
    ("Lumpiang Shanghai (5 pcs)", "Crispy vegetable spring rolls with sweet sauce", 14000, "Vegetarian", "Gluten, Egg"),
    ("Chicharon", "Fried pork rind with spiced vinegar dip", 9000, "Pork", "None"),
    ("Sinigang na Hipon", "Shrimp sour soup with eggplant and okra", 29000, "Shellfish", "Shellfish"),
    ("Grilled Bangus", "Char-grilled milkfish with mangga salsa", 25500, "Fish", "Fish"),
    ("Ihaw-ihaw Platter", "Mixed grilled meat and seafood platter for sharing", 52000, "Mixed", "Fish, Shellfish"),
    ("Tsokolate Eh", "Thick Filipino chocolate drink", 9500, "Vegetarian", "Dairy"),
    ("Mais Con Yelo", "Sweet corn dessert with milk and ice", 8500, "Vegetarian", "Dairy"),
    ("Mango Shaved Ice", "Mango purée over shaved ice", 10500, "Vegan", "None"),
    ("Pork BBQ Sticks (5 pcs)", "Grilled honey-soy pork skewers", 13000, "Pork", "Soy"),
    ("BBQ Isaw", "Grilled chicken intestines with chili vinegar", 9500, "Chicken", "None"),
    ("Tokwa't Baboy", "Tofu and pork cubes in peanut-sweet sauce", 15500, "Pork, Tofu", "Peanuts, Soy"),
    ("Pichi-pichi", "Glutinous rice balls rolled in sesame and muscovado", 8500, "Vegetarian", "Gluten"),
    ("Espasol", "Toasted rice flour rolls with coconut", 8000, "Vegetarian", "Gluten"),
    ("Suman Latik", "Sticky rice parcels with coconut latik sauce", 9000, "Vegetarian", "Coconut"),
    ("Turon sa Kanto", "Caramelized banana spring rolls with jackfruit", 7500, "Vegetarian", "Gluten"),
    ("Iskrambol", "Fluffy sponge cake with buttercream", 11500, "Vegetarian", "Dairy, Egg, Gluten"),
]

ZONE_NAMES = [
    "Main Dining Hall", "Garden Terrace", "Kusina Wing", "Silid Sarap",
    "Al Fresco Deck", "Kape Corner", "Private Room", "Rooftop Area",
]

REVIEW_COMMENTS = [
    "The food was amazing and the service was fast. Will definitely come back!",
    "Authentic flavors, generous portions, and a cozy ambience. Highly recommended.",
    "Great value for money. The adobo here reminds me of home.",
    "Loved the halo-halo! Perfect dessert after a heavy meal.",
    "Clean place, friendly staff, and the pandesal is always fresh.",
    "The inasal is smoky and juicy. Best in the area, no contest.",
    "Sarap ng sisig! The calamansi dip makes all the difference.",
    "Good for big groups — we booked a table for 8 and everything was smooth.",
    "Coffee here is legit barako. Strong but smooth. Pandesal too.",
    "The lechon was crispy and the meat was tender. Worth the wait.",
    "Decent food, a bit crowded during weekends. Come early!",
    "The kare-kare sauce was rich and the oxtail was fall-off-the-bone tender.",
    "Fresh seafood, fast service, and the sinigang was perfectly sour.",
    "We celebrated a birthday here — staff even gave a small dessert on the house.",
    "Affordable eats with ulam na legit. Perfect for students.",
    "The bulalo was hearty and the broth was so flavorful.",
    "Nice quiet spot for a date night. The leche flan is a must-order.",
    "Wings were crispy and the honey BBQ glaze was addictive.",
    "Pancit canton was al dente and the shrimp was fresh.",
    "Good samgyup experience. The lettuce wraps with ssamjang were great.",
    "The sinangag with egg and tapa is the perfect breakfast combo.",
    "Bibingka straight from the clay oven — warm and cheesy.",
    "Satisfying silog meal to start the day. Coffee was strong and hot.",
    "The tsokolate eh warmed us right up on a rainy afternoon.",
    "Kakanin selection was excellent — pichi-pichi and suman both hit the spot.",
    "Friendly staff, fast turnover, and clean tables. Solid carinderia vibes.",
    "The bulalo was hearty and the broth was so flavorful.",
    "Would love more vegetarian options, but what they have is delicious.",
    "The mango shaved ice is refreshing and not too sweet.",
    "Great spot for family dinners. Kids loved the chicken wings.",
]

BIOS = [
    "Homestyle Filipino cooking, served with a smile since day one.",
    "Fresh ingredients, charcoal-fired flavor, and always a full table.",
    "From our kitchen to your table — lutong bahay, modern plating.",
    "Neighborhood favorites made with love and the best local produce.",
    "Great food, honest prices, and the kind of place you make a regular.",
    "Charcoal-grilled favorites and cold drinks, best enjoyed al fresco.",
    "Comfort food done right — sinigang, adobo, and silog all day.",
    "A little kitchen with big flavor. Pandesal at dawn, dinner by night.",
    "Korean BBQ fresh off the grill, garden-side seating, good company.",
    "Shareable plates, cold brews, and the best halo-halo in town.",
]

NOTES = [
    "Birthday dinner — quiet table preferred",
    "Window seat if available",
    "Anniversary celebration",
    "Allergic to peanuts — please advise",
    "High chair needed for toddler",
    "Quiet corner for a business meal",
    "Extra rice for the table",
    "Gluten-free request",
    "",
    "",
    "",
]

EMAIL_DOMAINS = ["gmail.com", "yahoo.com", "outlook.com", "student.cvsu.edu.ph"]
FIRST_NAMES = ["Juan", "Maria", "Jose", "Angel", "Rosa", "Miguel", "Sofia", "Marco", "Liza", "Paolo", "Anna", "Carlo", "Mia", "Daniel", "Grace", "Rafael", "Irene", "Joshua", "Nadine", "Kevin"]
LAST_NAMES = ["Santos", "Reyes", "Cruz", "Bautista", "Ocampo", "Garcia", "Mendoza", "Torres", "Rivera", "Flores", "Villanueva", "Ramos", "Aquino", "Navarro", "Castillo", "Fernandez", "Lopez", "Gonzales", "Perez", "Santiago"]


def sql_str(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def sql_val(value) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, (int, float)):
        return str(value)
    return sql_str(str(value))


class MysqlRunner:
    def __init__(self, user: str, password: str, dbname: str):
        self.proc = subprocess.Popen(
            ["docker", "compose", "exec", "-T", "db", "mysql", f"-u{user}", f"-p{password}", dbname],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )

    def write(self, sql: str):
        try:
            self.proc.stdin.write(sql)
            self.proc.stdin.flush()
        except BrokenPipeError:
            _, stderr = self.proc.communicate()
            raise RuntimeError(f"MySQL exited: {stderr.strip()}")

    def commit(self):
        self.write("COMMIT;\n")

    def close(self):
        if self.proc.stdin:
            self.proc.stdin.close()
        _, stderr = self.proc.communicate()
        if self.proc.returncode != 0:
            raise RuntimeError(f"MySQL error: {stderr.strip()}")


class SqliteRunner:
    def __init__(self, db_path: Path):
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(db_path))
        self.cursor = self.conn.cursor()
        self.cursor.execute("PRAGMA synchronous = OFF;")
        self.cursor.execute("PRAGMA journal_mode = MEMORY;")

    def write(self, sql: str):
        self.cursor.executescript(sql)

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.commit()
        self.conn.close()


def insert_chunked(runner, table: str, columns: list[str], rows: list[tuple], batch: int):
    col_list = ", ".join(columns)
    for i in range(0, len(rows), batch):
        chunk = rows[i:i + batch]
        values = ",\n".join("(" + ", ".join(sql_val(v) for v in row) + ")" for row in chunk)
        runner.write(f"INSERT INTO {table} ({col_list}) VALUES\n{values};\n")
        runner.commit()


def main():
    parser = argparse.ArgumentParser(description="Seed a large realistic restaurant catalog")
    parser.add_argument("--count", type=int, default=110, help="Number of restaurant tenants (default: 110)")
    parser.add_argument("--driver", choices=["mysql", "sqlite"], default="mysql")
    parser.add_argument("--sqlite-path", default=str(REPO_ROOT / "storage" / "fallback.sqlite"))
    parser.add_argument("--seed", type=int, default=20261218, help="RNG seed for reproducibility")
    parser.add_argument("--batch-size", type=int, default=200)
    args = parser.parse_args()

    rng = random.Random(args.seed)
    names = gen_names(args.count, rng)
    print(f"[START] Restaurant catalog seed: {len(names)} tenants, driver={args.driver}")

    if args.driver == "mysql":
        runner = MysqlRunner("eims_user", "eims_password", "eims_db")
        runner.write("SET autocommit=0;\nSTART TRANSACTION;\n")
    else:
        runner = SqliteRunner(Path(args.sqlite_path))

    # Discover existing subdomains so re-runs are idempotent.
    existing = set()
    if args.driver == "mysql":
        res = subprocess.run(
            ["docker", "compose", "exec", "-T", "db", "mysql", "-ueims_user", "-peims_password", "eims_db", "-N", "-e", "SELECT subdomain FROM tenants;"],
            capture_output=True, text=True,
        )
        existing = {line.strip() for line in res.stdout.splitlines() if line.strip()}
    else:
        conn = sqlite3.connect(args.sqlite_path)
        existing = {r[0] for r in conn.execute("SELECT subdomain FROM tenants;")}
        conn.close()

    planned = []
    used_slugs = set(existing)
    for name in names:
        slug = slugify(name)
        if not slug or slug in used_slugs:
            continue
        used_slugs.add(slug)
        planned.append((name, slug))
        if len(planned) >= args.count:
            break

    skipped = len(names) - len(planned)
    if skipped:
        print(f"[INFO] Skipping {skipped} restaurants already seeded (idempotent re-run).")
    if not planned:
        print("[DONE] Nothing to seed — catalog already populated.")
        runner.close()
        return

    now_utc = datetime.now(UTC)
    today_pht = now_utc.astimezone(PHT).date()

    # --- Phase 1: tenants -------------------------------------------------
    tenant_rows = []
    tenant_meta = {}  # slug -> dict
    for name, slug in planned:
        tid = f"rst-{uuid.uuid4().hex[:12]}"
        lname = name.lower()
        # Variety: most restos allow 1-12, small cafes cap lower, group spots higher.
        if any(k in lname for k in ("kape", "pandesal", "kapehan", "coffee")):
            pmin, pmax = 1, rng.choice([6, 8])
        elif any(k in lname for k in ("samgyup", "korean bbq", "bbq", "farm")):
            pmin, pmax = rng.choice([1, 2]), rng.choice([16, 20])
        elif any(k in lname for k in ("carinderia", "kainan", "bahay", "express")):
            pmin, pmax = 1, rng.choice([8, 10, 12])
        else:
            pmin, pmax = 1, 12
        bio = rng.choice(BIOS)
        tenant_rows.append((tid, name, slug, 1, 1, bio, pmin, pmax))
        tenant_meta[slug] = {
            "id": tid, "name": name, "pmin": pmin, "pmax": pmax,
        }
    insert_chunked(runner, "tenants",
                   ["id", "name", "subdomain", "is_active", "is_listed", "bio", "min_party_size", "max_party_size"],
                   tenant_rows, args.batch_size)
    print(f"[DONE] {len(tenant_rows)} tenants created")

    # --- Phase 2: zones + tables ------------------------------------------
    zone_rows, table_rows = [], []
    tables_by_org = {}  # org_id -> list of {id, capacity, combinable}
    zones_by_org = {}   # org_id -> [zone_id, ...]
    for zi_global, (slug, meta) in enumerate(tenant_meta.items()):
        org = meta["id"]
        n_zones = rng.choice([2, 2, 3])
        zone_ids = []
        for zi in range(n_zones):
            zid = f"zone-{uuid.uuid4().hex[:10]}"
            zname = ZONE_NAMES[(zi_global + zi) % len(ZONE_NAMES)] + (f" {zi + 1}" if zi > 0 else "")
            zcap = rng.choice([16, 20, 24, 30, 36])
            zone_rows.append((zid, org, zname, zcap))
            zone_ids.append(zid)
        tables = []
        label_i = 0
        for zid in zone_ids:
            n_tables = rng.choice([3, 4, 5])
            for _ in range(n_tables):
                label_i += 1
                tid = f"tbl-{uuid.uuid4().hex[:10]}"
                cap = rng.choice([2, 2, 4, 4, 4, 6, 8])
                comb = 1 if cap <= 4 and rng.random() < 0.6 else 0
                x, y = rng.randint(1, 10), rng.randint(1, 7)
                table_rows.append((tid, org, zid, f"T{label_i}", cap, x, y, comb))
                tables.append({"id": tid, "capacity": cap, "combinable": comb})
        # Ensure at least one table can seat the tenant's max party.
        if not any(t["capacity"] >= min(meta["pmax"], 12) for t in tables):
            tid = f"tbl-{uuid.uuid4().hex[:10]}"
            table_rows.append((tid, org, zone_ids[0], f"T{label_i + 1}", min(meta["pmax"], 12), 1, 8, 0))
            tables.append({"id": tid, "capacity": min(meta["pmax"], 12), "combinable": 0})
        tables_by_org[org] = tables
        zones_by_org[org] = zone_ids
    insert_chunked(runner, "dining_zones", ["id", "org_id", "name", "capacity"], zone_rows, args.batch_size)
    insert_chunked(runner, "dining_tables",
                   ["id", "org_id", "zone_id", "label", "capacity", "x_coord", "y_coord", "is_combinable"],
                   table_rows, args.batch_size)
    print(f"[DONE] {len(zone_rows)} zones, {len(table_rows)} tables")

    # --- Phase 3: menu items ------------------------------------------------
    menu_rows = []
    for slug, meta in tenant_meta.items():
        pool = MENU_POOL[:]
        rng.shuffle(pool)
        n_items = rng.randint(12, min(16, len(pool)))
        for i in range(n_items):
            name, desc, price, diet, allergen = pool[i]
            # Jitter prices slightly per restaurant.
            price = int(price * rng.uniform(0.9, 1.15))
            avail = 0 if rng.random() < 0.05 else 1
            mid = f"menu-{uuid.uuid4().hex[:10]}"
            menu_rows.append((mid, meta["id"], name, desc, price, avail, diet, allergen))
    insert_chunked(runner, "menu_items",
                   ["id", "org_id", "name", "description", "price_centavos", "is_available", "dietary_tags", "allergen_tags"],
                   menu_rows, args.batch_size)
    print(f"[DONE] {len(menu_rows)} menu items")

    # --- Phase 4: reviews ----------------------------------------------------
    review_rows = []
    for slug, meta in tenant_meta.items():
        n_rev = rng.randint(2, 5)
        comments = REVIEW_COMMENTS[:]
        rng.shuffle(comments)
        for i in range(n_rev):
            rid = f"rev-{uuid.uuid4().hex[:10]}"
            rating = rng.choices([5, 4, 3], weights=[70, 25, 5])[0]
            comment = comments[i % len(comments)]
            approved = 1 if rng.random() < 0.9 else 0
            response = rng.choice([None, "Salamat! See you again soon.", "Maraming salamat po!", "Kami ay magpapasalamat."])
            created = (now_utc - timedelta(days=rng.randint(1, 60))).strftime("%Y-%m-%d %H:%M:%S")
            responded_at = created if response else None
            review_rows.append((rid, meta["id"], None, None, rating, comment, approved, response, responded_at, created))
    insert_chunked(runner, "reviews",
                   ["id", "org_id", "reservation_id", "customer_id", "rating", "comment", "approved", "restaurant_response", "response_at", "created_at"],
                   review_rows, args.batch_size)
    print(f"[DONE] {len(review_rows)} reviews")

    # --- Phase 5: reservations + slots + waitlist ----------------------------
    res_rows, rt_rows, slot_rows, wl_rows = [], [], [], []
    occupied = {}  # (org, table_id, slot_utc_str) -> True
    for slug, meta in tenant_meta.items():
        org = meta["id"]
        tables = tables_by_org[org]
        big_tables = [t for t in tables if t["capacity"] >= min(meta["pmax"], 12)] or tables
        n_res = rng.randint(14, 22)
        org_zones = zones_by_org.get(org, [])
        for _ in range(n_res):
            day_offset = rng.randint(0, 13)
            date = today_pht + timedelta(days=day_offset)
            # PHT dining window 11:00-21:45, snapped to 15 minutes.
            hour = rng.randint(11, 21)
            minute = rng.choice([0, 15, 30, 45])
            if hour == 21 and minute > 30:
                minute = 30
            pht_start = datetime(date.year, date.month, date.day, hour, minute, tzinfo=PHT)
            utc_start = pht_start.astimezone(UTC)
            utc_end = utc_start + timedelta(minutes=90)
            party = rng.randint(meta["pmin"], meta["pmax"])
            # Pick a table with capacity; fall back to combinable sum check loosely.
            candidates = [t for t in big_tables if t["capacity"] >= party] or big_tables
            tbl = rng.choice(candidates)
            # Skip if the table is already booked at this slot (keep data realistic).
            slot_keys = []
            cursor = utc_start
            conflict = False
            while cursor < utc_end:
                key = (org, tbl["id"], cursor.strftime("%Y-%m-%d %H:%M:%S"))
                slot_keys.append((key, cursor))
                if key in occupied:
                    conflict = True
                    break
                cursor += timedelta(minutes=15)
            if conflict:
                continue
            for key, _ in slot_keys:
                occupied[key] = True

            res_id = f"res-{uuid.uuid4().hex[:10]}"
            status = rng.choices(["confirmed", "pending", "completed"], weights=[55, 20, 25])[0]
            first, last = rng.choice(FIRST_NAMES), rng.choice(LAST_NAMES)
            email = f"{first.lower()}.{last.lower()}{rng.randint(1, 99)}@{rng.choice(EMAIL_DOMAINS)}"
            notes = rng.choice(NOTES)
            res_rows.append((
                res_id, org, None, email, party,
                utc_start.strftime("%Y-%m-%d %H:%M:%S"), utc_end.strftime("%Y-%m-%d %H:%M:%S"),
                status, notes,
            ))
            rt_rows.append((res_id, tbl["id"]))
            for key, cursor in slot_keys:
                slot_rows.append((org, tbl["id"], key[2]))

        # Waitlist entries for the same tenants.
        for pos in range(1, rng.randint(1, 4)):
            wl_rows.append((
                f"wl-{uuid.uuid4().hex[:10]}", org, None, rng.randint(meta["pmin"], min(meta["pmax"], 8)),
                org_zones[0] if org_zones else None, pos, "waiting",
            ))

    insert_chunked(runner, "reservations",
                   ["id", "org_id", "customer_id", "customer_email", "party_size", "start_at", "end_at", "status", "notes"],
                   res_rows, args.batch_size)
    insert_chunked(runner, "reservation_tables", ["reservation_id", "table_id"], rt_rows, args.batch_size)
    insert_chunked(runner, "reservation_slots", ["org_id", "table_id", "slot_start_utc"], slot_rows, args.batch_size)
    insert_chunked(runner, "waitlist_entries",
                   ["id", "org_id", "customer_id", "party_size", "preferred_zone", "position", "status"],
                   wl_rows, args.batch_size)
    print(f"[DONE] {len(res_rows)} reservations, {len(rt_rows)} table links, {len(slot_rows)} slot locks, {len(wl_rows)} waitlist entries")

    total = len(tenant_rows) + len(zone_rows) + len(table_rows) + len(menu_rows) + len(review_rows) + len(res_rows) + len(rt_rows) + len(slot_rows) + len(wl_rows)
    print(f"[DONE] Catalog seed complete: {total} rows across {len(tenant_rows)} restaurants")
    runner.close()


if __name__ == "__main__":
    main()
