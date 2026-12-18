#!/usr/bin/env python3
"""Clean-room deterministic seeder for local MySQL, remote MySQL, and SQLite fallback."""

from __future__ import annotations

import argparse
import hashlib
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
SCHEMA_FILE = REPO_ROOT / "src" / "database" / "master_schema.sql"
MIGRATIONS_DIR = REPO_ROOT / "src" / "database" / "migrations"
SQLITE_FILES = [REPO_ROOT / "src" / "database" / "eims.db", REPO_ROOT / "storage" / "fallback.sqlite"]

APP_TABLES = [
    "stock_movements", "purchase_orders", "menu_item_recipes", "loyalty_ledger", "deposit_ledger",
    "reservation_slots", "reservation_tables", "reservations", "waitlist_entries", "reviews",
    "ingredients", "menu_items", "dining_tables", "dining_zones", "org_invites", "org_feature_flags",
    "admin_venues", "platform_settings", "notification_logs", "login_attempts", "audit_logs", "users", "tenants",
    "roles", "permissions",
]

PASSWORD = "DemoPass!2026"


def load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    env_file = REPO_ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env


def php_hash() -> str:
    return subprocess.check_output(["php", "-r", f"echo password_hash('{PASSWORD}', PASSWORD_BCRYPT);"], text=True).strip()


def q(value) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, (int, float)):
        return str(value)
    return "'" + str(value).replace("'", "''") + "'"


def insert(table: str, cols: list[str], rows: list[tuple]) -> str:
    out = []
    for row in rows:
        out.append(f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({', '.join(q(v) for v in row)});")
    return "\n".join(out)


VENUES = [
    {
        "id": "tenant-ember-001", "slug": "ember-rye", "name": "Ember & Rye", "cuisine": "Modern Steakhouse",
        "location": "BGC, Taguig", "phone": "+63 2 8801 4102", "hours": "11:30 - 23:00 PHT",
        "parking": "Valet parking on 5th Avenue", "tier": 4, "min": 1, "max": 14,
        "bio": "Live-fire cooking, dry-aged steaks, and a cellar built around small growers.",
        "zones": ["Dining Room", "Terrace", "Chef's Counter"],
        "tables": [("D1", 2, "Dining Room", 0), ("D2", 4, "Dining Room", 1), ("D3", 6, "Dining Room", 1), ("T1", 4, "Terrace", 1), ("T2", 2, "Terrace", 0), ("C1", 8, "Chef's Counter", 0)],
        "menu": [
            ("Charred Ribeye", "Dry-aged 45 days, bone marrow butter, watercress.", 185000, "Grill", "gluten-free", ""),
            ("Smoked Brisket Plate", "Fourteen-hour oak-smoked brisket with pickled mustard seed.", 98000, "Grill", "", ""),
            ("Ember Cauliflower", "Blistered florets, tahini crema, toasted hazelnut.", 42000, "Vegetables", "vegetarian,vegan", "nuts"),
            ("Duck Fat Potatoes", "Crisp smashed potatoes finished with chive creme fraiche.", 38000, "Sides", "vegetarian", "dairy"),
            ("Burnt Honey Carrots", "Heirloom carrots, labneh, sunflower seeds.", 36000, "Sides", "vegetarian,gluten-free", "dairy"),
            ("Dark Chocolate Torte", "Flourless cocoa torte with sea salt and olive oil.", 45000, "Dessert", "vegetarian,gluten-free", "eggs"),
        ],
    },
    {
        "id": "tenant-miso-002", "slug": "miso-modern", "name": "Miso Modern", "cuisine": "Japanese Izakaya",
        "location": "Legazpi Village, Makati", "phone": "+63 2 8802 7731", "hours": "17:00 - 00:00 PHT",
        "parking": "Basement parking at Legazpi Village", "tier": 3, "min": 1, "max": 12,
        "bio": "A late-night izakaya pairing charcoal skewers with playful seasonal plates.",
        "zones": ["Counter", "Dining Room", "Private Room"],
        "tables": [("K1", 2, "Counter", 0), ("K2", 2, "Counter", 0), ("M1", 4, "Dining Room", 1), ("M2", 4, "Dining Room", 1), ("M3", 6, "Dining Room", 1), ("P1", 10, "Private Room", 0)],
        "menu": [
            ("Salmon Aburi Don", "Torched salmon, citrus soy, shiso over warm rice.", 68000, "Rice Bowls", "", "fish,soy"),
            ("Miso Glazed Eggplant", "Nasu dengaku with sesame and scallion.", 38000, "Small Plates", "vegetarian,vegan", "soy,sesame"),
            ("Chicken Karaage", "Ginger-marinated thigh with yuzu kewpie.", 46000, "Small Plates", "", "gluten,eggs"),
            ("Beef Tataki", "Seared tenderloin, ponzu, crispy garlic.", 72000, "Small Plates", "", "soy"),
            ("Yuzu Soda", "House yuzu cordial with sparkling water.", 18000, "Drinks", "vegan", ""),
            ("Matcha Warabimochi", "Chilled matcha jelly dusted with kinako.", 32000, "Dessert", "vegetarian,gluten-free", "soy"),
        ],
    },
    {
        "id": "tenant-casa-003", "slug": "casa-verde", "name": "Casa Verde Kitchen", "cuisine": "Mediterranean",
        "location": "Katipunan, Quezon City", "phone": "+63 2 8803 1154", "hours": "10:00 - 22:00 PHT",
        "parking": "Street parking and bicycle racks", "tier": 2, "min": 1, "max": 16,
        "bio": "Sunlit plates from the eastern Mediterranean, built for long lunches.",
        "zones": ["Garden", "Dining Room", "Sala"],
        "tables": [("G1", 2, "Garden", 1), ("G2", 4, "Garden", 1), ("G3", 6, "Garden", 1), ("R1", 4, "Dining Room", 0), ("R2", 2, "Dining Room", 0), ("S1", 8, "Sala", 1)],
        "menu": [
            ("Charred Halloumi Salad", "Grilled halloumi, watermelon, mint, sumac vinaigrette.", 52000, "Salads", "vegetarian,gluten-free", "dairy"),
            ("Lamb Kofta Skewers", "Spiced lamb, charred flatbread, cucumber yogurt.", 68000, "Grill", "", "gluten,dairy"),
            ("Wild Mushroom Orzo", "Toasted orzo, forest mushrooms, aged parmesan.", 54000, "Mains", "vegetarian", "gluten,dairy"),
            ("Roasted Pepper Hummus", "Smoky capsicum, chickpea puree, olive oil.", 36000, "Mezze", "vegetarian,vegan,gluten-free", "sesame"),
            ("Lemon Olive Cake", "Syrup-soaked cake with whipped mascarpone.", 34000, "Dessert", "vegetarian", "gluten,dairy,eggs"),
            ("Sparkling Blood Orange", "Cold-pressed orange with rosemary tonic.", 19000, "Drinks", "vegan,gluten-free", ""),
        ],
    },
    {
        "id": "tenant-tide-004", "slug": "tide-tamarind", "name": "Tide & Tamarind", "cuisine": "Coastal Seafood",
        "location": "IT Park, Cebu City", "phone": "+63 32 231 6604", "hours": "11:00 - 22:30 PHT",
        "parking": "Complimentary garage parking", "tier": 3, "min": 1, "max": 12,
        "bio": "Day-boat catch cooked over coconut husk and tamarind embers.",
        "zones": ["Pier Deck", "Dining Room", "Cabana"],
        "tables": [("W1", 2, "Pier Deck", 1), ("W2", 4, "Pier Deck", 1), ("W3", 4, "Dining Room", 0), ("W4", 6, "Dining Room", 1), ("W5", 2, "Dining Room", 0), ("C1", 8, "Cabana", 0)],
        "menu": [
            ("Grilled Pompano", "Whole catch stuffed with lemongrass and calamansi.", 88000, "From the Grill", "gluten-free", "fish"),
            ("Tamarind Prawn Skewers", "Charred prawns brushed with palm sugar tamarind.", 74000, "Small Plates", "gluten-free", "shellfish"),
            ("Charred Squid Ink Rice", "Smoky squid, chili crisp, burnt lime.", 62000, "Mains", "", "shellfish"),
            ("Coconut Lime Ceviche", "Daily fish cured in coconut milk and lime.", 54000, "Small Plates", "gluten-free", "fish"),
            ("Garlic Butter Clams", "Steamed clams, toasted garlic, sourdough.", 66000, "Mains", "", "shellfish,gluten,dairy"),
            ("Mango Sorbet", "Carabao mango with chili salt.", 28000, "Dessert", "vegan,gluten-free", ""),
        ],
    },
    {
        "id": "tenant-ocho-005", "slug": "ocho-coffee-lab", "name": "Ocho Coffee Lab", "cuisine": "Specialty Cafe",
        "location": "Jaro, Iloilo City", "phone": "+33 321 4405", "hours": "07:00 - 20:00 PHT",
        "parking": "Roadside parking bays", "tier": 2, "min": 1, "max": 10,
        "bio": "Single-origin roasts, slow breakfasts, and a sunny corner for laptops.",
        "zones": ["Roastery Bar", "Garden", "Loft"],
        "tables": [("B1", 2, "Roastery Bar", 1), ("B2", 2, "Roastery Bar", 1), ("G1", 4, "Garden", 1), ("G2", 4, "Garden", 1), ("L1", 6, "Loft", 1), ("L2", 2, "Loft", 0)],
        "menu": [
            ("Single Origin Pour Over", "Rotating washed lots, brewed to order.", 22000, "Coffee", "vegan,gluten-free", ""),
            ("Burnt Basque Cheesecake", "Deeply caramelized top, soft center.", 32000, "Pastry", "vegetarian", "dairy,eggs"),
            ("Truffle Egg Toast", "Sourdough, soft eggs, mushroom duxelles.", 46000, "Brunch", "", "gluten,eggs,dairy"),
            ("Slow Roast Pork Benedict", "Crisp pork belly, hollandaise, watercress.", 52000, "Brunch", "", "gluten,eggs,dairy"),
            ("Iced Coconut Americano", "Double shot with toasted coconut water.", 19000, "Coffee", "vegan,gluten-free", ""),
            ("Banana Buckwheat Pancakes", "Brown butter, roasted banana, maple.", 41000, "Brunch", "vegetarian", "gluten,eggs,dairy"),
        ],
    },
    {
        "id": "tenant-saffron-006", "slug": "saffron-courtyard", "name": "Saffron Courtyard", "cuisine": "North Indian",
        "location": "Intramuros, Manila", "phone": "+63 2 8806 9220", "hours": "11:00 - 22:00 PHT",
        "parking": "Courtyard parking via Gate 2", "tier": 3, "min": 1, "max": 14,
        "bio": "Tandoor smoke, long-simmered curries, and biryani sealed under pastry.",
        "zones": ["Courtyard", "Dining Hall", "Haveli Room"],
        "tables": [("Y1", 2, "Courtyard", 1), ("Y2", 4, "Courtyard", 1), ("Y3", 4, "Courtyard", 1), ("H1", 2, "Dining Hall", 0), ("H2", 6, "Dining Hall", 1), ("V1", 8, "Haveli Room", 0)],
        "menu": [
            ("Chicken Dum Biryani", "Saffron rice layered with spiced chicken, sealed with dough.", 56000, "Biryani", "", "dairy,gluten"),
            ("Paneer Tikka Tandoor", "Chargrilled paneer, bell pepper, ajwain.", 48000, "Tandoor", "vegetarian,gluten-free", "dairy"),
            ("Dal Makhani", "Black lentils simmered overnight with butter.", 42000, "Curries", "vegetarian,gluten-free", "dairy"),
            ("Garlic Naan Basket", "Three freshly baked naans with herb butter.", 24000, "Breads", "vegetarian", "gluten,dairy"),
            ("Lamb Rogan Josh", "Kashmiri chili, fennel, slow-braised lamb.", 68000, "Curries", "gluten-free", "dairy"),
            ("Mango Lassi", "Alphonso mango, thick yogurt, cardamom.", 18000, "Drinks", "vegetarian,gluten-free", "dairy"),
        ],
    },
    {
        "id": "tenant-nori-007", "slug": "nori-ash", "name": "Nori & Ash", "cuisine": "Japanese Robata",
        "location": "Kapitolyo, Pasig", "phone": "+63 2 8807 3318", "hours": "17:30 - 23:30 PHT",
        "parking": "Limited street parking", "tier": 4, "min": 1, "max": 12,
        "bio": "Binchotan robata, aged fish, and a tight list of sake by the glass.",
        "zones": ["Robata Counter", "Dining Room", "Tatami Room"],
        "tables": [("N1", 2, "Robata Counter", 0), ("N2", 2, "Robata Counter", 0), ("R1", 4, "Dining Room", 1), ("R2", 4, "Dining Room", 1), ("R3", 6, "Dining Room", 1), ("T1", 8, "Tatami Room", 0)],
        "menu": [
            ("Binchotan Salmon", "Charcoal-grilled salmon, smoked shoyu glaze.", 84000, "Robata", "", "fish,soy"),
            ("Charcoal Wagyu Skewers", "A5 sirloin over binchotan with sansho pepper.", 96000, "Robata", "gluten-free", "soy"),
            ("Shiso Cucumber Salad", "Crushed cucumber, shiso, plum dressing.", 32000, "Small Plates", "vegan,gluten-free", "soy"),
            ("Smoked Eel Nigiri", "Two pieces, smoked kabayaki, toasted nori.", 58000, "Sushi", "", "fish,soy"),
            ("Sesame Miso Soup", "White miso, toasted sesame, wakame.", 18000, "Soup", "vegetarian", "soy,sesame"),
            ("Black Sesame Panna Cotta", "Silky sesame custard with kinako crumble.", 36000, "Dessert", "vegetarian,gluten-free", "dairy,sesame"),
        ],
    },
    {
        "id": "tenant-banawe-008", "slug": "banawe-noodle-bar", "name": "Banawe Noodle Bar", "cuisine": "Cantonese",
        "location": "Binondo, Manila", "phone": "+63 2 8808 5002", "hours": "08:00 - 21:00 PHT",
        "parking": "Public parking across Ongpin", "tier": 2, "min": 1, "max": 12,
        "bio": "Hand-pulled noodles, clear broths, and roast meats carved to order.",
        "zones": ["Noodle Counter", "Dining Room", "Meeting Room"],
        "tables": [("Q1", 2, "Noodle Counter", 1), ("Q2", 2, "Noodle Counter", 1), ("Q3", 4, "Dining Room", 1), ("Q4", 4, "Dining Room", 1), ("Q5", 6, "Dining Room", 0), ("M1", 8, "Meeting Room", 0)],
        "menu": [
            ("Beef Brisket Noodle Soup", "Clear broth, hand-pulled noodles, braised brisket.", 44000, "Noodles", "", "gluten,soy"),
            ("Char Siu Dry Noodles", "Springy noodles, honey-glazed pork, scallion oil.", 38000, "Noodles", "", "gluten,soy"),
            ("Shrimp Wonton Soup", "Pork and prawn wontons in aromatic broth.", 36000, "Soup", "", "shellfish,gluten,soy"),
            ("Scallion Pancake", "Flaky griddled pancake with ginger vinegar.", 22000, "Sides", "vegan", "gluten,soy"),
            ("Braised Tofu Claypot", "Silken tofu, shiitake, glass noodles.", 34000, "Mains", "vegetarian,vegan", "soy"),
            ("HK Milk Tea", "Strong black tea with evaporated milk.", 15000, "Drinks", "vegetarian,gluten-free", "dairy"),
        ],
    },
]

DINERS = [
    ("usr-diner-001", "tenant-ember-001", "diner1@example.com", "Casey", "Diaz"),
    ("usr-diner-002", "tenant-miso-002", "diner2@example.com", "Taylor", "Santos"),
    ("usr-diner-003", "tenant-casa-003", "diner3@example.com", "Avery", "Tan"),
]

REVIEW_TEXT = [
    (5, "Thoughtful service and every plate landed at the right temperature."),
    (4, "Great room for a long dinner, and the pacing between courses was spot on."),
    (5, "Booked on a whim and left impressed. Will bring the whole team next time."),
    (4, "Solid flavors and a thoughtful drinks list. The terrace is the seat to ask for."),
]
PENDING_REVIEW = (4, "Lovely evening overall, though the dessert took a little longer than expected.")


def build_sql() -> str:
    pw = php_hash()
    lines: list[str] = []
    for table in APP_TABLES:
        lines.append(f"DELETE FROM {table};")

    lines.append(insert("roles", ["id", "name", "mask", "description"], [
        (1, "SuperAdmin", 1, "Full cross-tenant platform control"),
        (2, "Admin", 2, "Venue operations administrator"),
        (3, "User", 4, "Standard user account"),
        (4, "FrontOfHouse", 8, "Floor host and service team"),
        (5, "Kitchen", 16, "Kitchen and menu availability team"),
        (6, "Customer", 32, "Guest account"),
    ]))
    lines.append(insert("permissions", ["id", "name", "mask", "description"], [
        (1, "TENANT_MANAGE", 1, "Manage platform venues"),
        (2, "USER_MANAGE", 2, "Provision and edit venue users"),
        (3, "DATA_READ", 4, "Read operational data"),
        (4, "DATA_WRITE", 8, "Create and update operational data"),
        (5, "RESERVATION_MANAGE", 16, "Manage tables and reservations"),
        (6, "RECIPE_VIEW", 32, "View kitchen recipes and stock"),
    ]))

    tenant_rows = []
    for v in VENUES:
        tenant_rows.append((
            v["id"], v["name"], v["slug"], 1, 1, v["bio"], v["min"], v["max"],
            v["cuisine"], v["location"], v["phone"], v["hours"], v["parking"], v["tier"],
            "2026-01-10 08:00:00", "2026-01-10 08:00:00",
        ))
    lines.append(insert("tenants", ["id", "name", "subdomain", "is_active", "is_listed", "bio", "min_party_size", "max_party_size", "cuisine", "location", "phone", "operating_hours", "parking", "price_tier", "created_at", "updated_at"], tenant_rows))

    users = [
        ("usr-super-001", "tenant-ember-001", "superadmin@panlasangpinoy.ph", pw, "Alexis", "Reyes", 1),
        ("usr-admin-001", "tenant-ember-001", "admin@panlasangpinoy.ph", pw, "Morgan", "Vale", 2),
        ("usr-foh-001", "tenant-ember-001", "foh@panlasangpinoy.ph", pw, "Riley", "Cruz", 8),
        ("usr-kitchen-001", "tenant-ember-001", "kitchen@panlasangpinoy.ph", pw, "Jordan", "Lim", 16),
        ("usr-ops-002", "tenant-miso-002", "ops@panlasangpinoy.ph", pw, "Quinn", "Navarro", 2),
    ]
    for uid, tid, email, fn, ln in [(d[0], d[1], d[2], d[3], d[4]) for d in DINERS]:
        users.append((uid, tid, email, pw, fn, ln, 32))
    lines.append(insert("users", ["id", "tenant_id", "email", "password_hash", "first_name", "last_name", "role_mask", "created_at"], [u + ("2026-01-12 09:00:00",) for u in users]))

    admin_venues = [("usr-super-001", v["id"], "2026-01-12 09:00:00") for v in VENUES]
    admin_venues += [("usr-admin-001", v["id"], "2026-01-12 09:00:00") for v in VENUES]
    admin_venues += [("usr-ops-002", "tenant-miso-002", "2026-01-12 09:00:00"), ("usr-ops-002", "tenant-nori-007", "2026-01-12 09:00:00")]
    lines.append(insert("admin_venues", ["user_id", "org_id", "created_at"], admin_venues))

    for v in VENUES:
        for flag, enabled in [("enable_floor_plan", 1), ("enable_inventory_erp", 1), ("enable_deposits", 0), ("enable_loyalty", 1)]:
            lines.append(insert("org_feature_flags", ["id", "org_id", "flag_name", "enabled", "created_at", "updated_at"], [(f"ff-{hashlib.md5((v['slug']+flag).encode()).hexdigest()[:12]}", v["id"], flag, enabled, "2026-01-10 08:00:00", "2026-01-10 08:00:00")]))

    lines.append(insert("platform_settings", ["setting_key", "setting_value", "updated_at"], [
        ("advance_booking_days", "30", "2026-01-10 08:00:00"),
        ("cancellation_cutoff_hours", "2", "2026-01-10 08:00:00"),
        ("auto_confirm", "0", "2026-01-10 08:00:00"),
        ("maintenance_mode", "0", "2026-01-10 08:00:00"),
    ]))

    zone_ids: dict[tuple[str, str], str] = {}
    table_ids: dict[tuple[str, str], str] = {}
    for v in VENUES:
        slug = v["slug"]
        zone_caps = {}
        for label, cap, zone, _comb in v["tables"]:
            zone_caps[zone] = zone_caps.get(zone, 0) + cap
        for idx, zone in enumerate(v["zones"], 1):
            zid = f"zone-{slug}-{idx}"
            zone_ids[(v["id"], zone)] = zid
            lines.append(insert("dining_zones", ["id", "org_id", "name", "capacity", "created_at"], [(zid, v["id"], zone, zone_caps.get(zone, 0), "2026-01-10 08:00:00")]))
        for idx, (label, cap, zone, comb) in enumerate(v["tables"], 1):
            tid = f"tbl-{slug}-{idx}"
            table_ids[(v["id"], label)] = tid
            lines.append(insert("dining_tables", ["id", "org_id", "zone_id", "label", "capacity", "x_coord", "y_coord", "is_combinable", "status", "status_changed_at", "current_reservation_id", "created_at"], [
                (tid, v["id"], zone_ids[(v["id"], zone)], label, cap, (idx % 3) * 120, (idx // 3) * 120, comb, "available", None, None, "2026-01-10 08:00:00")
            ]))

    for v in VENUES:
        slug = v["slug"]
        for idx, (name, desc, price, category, dietary, allergens) in enumerate(v["menu"], 1):
            lines.append(insert("menu_items", ["id", "org_id", "name", "description", "price_centavos", "category", "is_available", "dietary_tags", "allergen_tags", "created_at"], [
                (f"item-{slug}-{idx:02d}", v["id"], name, desc, price, category, 1, dietary or None, allergens or None, "2026-01-10 08:00:00")
            ]))
        ing_names = [("Sea salt", "kg", 18.0, 4.0), ("Cooking oil", "L", 12.0, 3.0), ("House spice blend", "kg", 6.5, 2.0)]
        for idx, (iname, unit, on_hand, reorder) in enumerate(ing_names, 1):
            iid = f"ing-{slug}-{idx}"
            lines.append(insert("ingredients", ["id", "org_id", "name", "unit", "on_hand", "reorder_level", "created_at"], [(iid, v["id"], iname + f" ({slug})", unit, on_hand, reorder, "2026-01-10 08:00:00")]))
            lines.append(insert("stock_movements", ["id", "org_id", "ingredient_id", "quantity_delta", "reason", "created_at"], [(f"mv-{slug}-{idx}", v["id"], iid, 2.5, "Opening stock count", "2026-01-10 08:30:00")]))
        po_ing = f"ing-{slug}-1"
        lines.append(insert("purchase_orders", ["id", "org_id", "ingredient_id", "quantity", "status", "created_at"], [(f"po-{slug}-1", v["id"], po_ing, 10.0, "pending", "2026-12-15 09:00:00")]))

        # Reviews: 4 approved, plus 1 pending for Ember & Rye
        for idx, (rating, text) in enumerate(REVIEW_TEXT, 1):
            diner = DINERS[(idx - 1) % len(DINERS)]
            lines.append(insert("reviews", ["id", "org_id", "reservation_id", "customer_id", "rating", "comment", "approved", "created_at"], [
                (f"rev-{slug}-{idx}", v["id"], None, diner[0], rating, text, 1, f"2026-11-{10 + idx:02d} 12:00:00")
            ]))
        if slug == "ember-rye":
            lines.append(insert("reviews", ["id", "org_id", "reservation_id", "customer_id", "rating", "comment", "approved", "created_at"], [
                ("rev-ember-pending", v["id"], None, "usr-diner-001", PENDING_REVIEW[0], PENDING_REVIEW[1], 0, "2026-12-16 19:30:00")
            ]))

        # Waitlist: 2 waiting per venue
        for idx in range(1, 3):
            zone_name = v["zones"][idx % len(v["zones"])]
            party = 2 if idx == 1 else 4
            lines.append(insert("waitlist_entries", ["id", "org_id", "customer_id", "party_size", "preferred_zone", "position", "status", "join_at", "created_at"], [
                (f"wl-{slug}-{idx}", v["id"], DINERS[idx % len(DINERS)][0], party, zone_ids[(v["id"], zone_name)], idx, "waiting", "2026-12-18 09:30:00", "2026-12-18 09:30:00")
            ]))

        # Historical completed reservations: 3 per venue
        first_table_label, first_cap = v["tables"][0][0], v["tables"][0][1]
        for idx, (month, day) in enumerate([(10, 12), (11, 8), (11, 22)], 1):
            rid = f"res-{slug}-hist-{idx}"
            start = f"2026-{month:02d}-{day:02d} 04:00:00"
            end = f"2026-{month:02d}-{day:02d} 05:30:00"
            lines.append(insert("reservations", ["id", "org_id", "customer_id", "customer_email", "party_size", "start_at", "end_at", "status", "notes", "created_at", "updated_at"], [
                (rid, v["id"], DINERS[(idx - 1) % len(DINERS)][0], DINERS[(idx - 1) % len(DINERS)][2], min(2, first_cap), start, end, "completed", "Seeded historical visit", start, end)
            ]))
            lines.append(insert("reservation_tables", ["reservation_id", "table_id"], [(rid, table_ids[(v["id"], first_table_label)])]))

        # One upcoming pending reservation with matching slots on the last table
        last_label, last_cap = v["tables"][-1][0], v["tables"][-1][1]
        last_tid = table_ids[(v["id"], last_label)]
        rid = f"res-{slug}-up-1"
        start_dt = "2026-12-20 10:00:00"
        lines.append(insert("reservations", ["id", "org_id", "customer_id", "customer_email", "party_size", "start_at", "end_at", "status", "notes", "created_at", "updated_at"], [
            (rid, v["id"], "usr-diner-001", "diner1@example.com", min(4, last_cap), start_dt, "2026-12-20 11:30:00", "pending", "Window seat requested", "2026-12-17 10:00:00", "2026-12-17 10:00:00")
        ]))
        lines.append(insert("reservation_tables", ["reservation_id", "table_id"], [(rid, last_tid)]))
        for step in range(6):
            hh = 10 + (step * 15) // 60
            mm = (step * 15) % 60
            lines.append(insert("reservation_slots", ["org_id", "table_id", "slot_start_utc", "created_at"], [
                (v["id"], last_tid, f"2026-12-20 {hh:02d}:{mm:02d}:00", "2026-12-17 10:00:00")
            ]))

    lines.append(insert("audit_logs", ["id", "tenant_id", "user_id", "action", "entity", "entity_id", "details", "ip_address", "created_at"], [
        ("log-seed-001", "tenant-ember-001", "usr-super-001", "PLATFORM_SEED", "system", "root", "Clean-room dataset seeded", "127.0.0.1", "2026-01-10 08:00:00"),
        ("log-seed-002", "tenant-ember-001", "usr-admin-001", "VENUE_CONFIG", "tenants", "tenant-ember-001", "Venue profile configured", "127.0.0.1", "2026-01-10 08:05:00"),
        ("log-seed-003", "tenant-miso-002", "usr-ops-002", "VENUE_CONFIG", "tenants", "tenant-miso-002", "Venue profile configured", "127.0.0.1", "2026-01-10 08:06:00"),
    ]))
    return "\n".join(lines) + "\n"


def run_local_mysql(sql: str, env: dict) -> None:
    user = env.get("DB_USER", "eims_user")
    password = env.get("DB_PASS", "eims_password")
    dbname = env.get("DB_NAME", "eims_db")
    payload = "SET FOREIGN_KEY_CHECKS=0;\n" + sql + "SET FOREIGN_KEY_CHECKS=1;\n"
    cmd = ["docker", "compose", "exec", "-T", "db", "mysql", f"-u{user}", f"-p{password}", dbname]
    res = subprocess.run(cmd, input=payload, text=True, capture_output=True, cwd=str(REPO_ROOT))
    if res.returncode != 0:
        raise RuntimeError("local mysql seed failed: " + res.stderr[-600:])


def run_remote_mysql(sql: str) -> None:
    payload = "SET FOREIGN_KEY_CHECKS=0;\n" + sql + "SET FOREIGN_KEY_CHECKS=1;\n"
    cmd = [
        "ssh", "-o", "BatchMode=yes", "root@10.0.0.30",
        "docker exec -i panlasang_db sh -c 'mysql -uroot -p\"$MYSQL_ROOT_PASSWORD\" eims_db'",
    ]
    res = subprocess.run(cmd, input=payload, text=True, capture_output=True)
    if res.returncode != 0:
        raise RuntimeError("remote mysql seed failed: " + res.stderr[-600:])


def ensure_sqlite(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rebuild = True
    if path.exists():
        conn = sqlite3.connect(str(path))
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        present = {r[0] for r in cur.fetchall()}
        conn.close()
        rebuild = not set(APP_TABLES).issubset(present)
    if rebuild:
        if path.exists():
            path.unlink()
        conn = sqlite3.connect(str(path))
        conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
        for mig in sorted(MIGRATIONS_DIR.glob("*.sql")):
            for stmt in mig.read_text(encoding="utf-8").split(";"):
                s = stmt.strip()
                if s:
                    try:
                        conn.execute(s)
                    except Exception:
                        pass
        conn.commit()
        conn.close()


def run_sqlite(path: Path, sql: str) -> None:
    ensure_sqlite(path)
    conn = sqlite3.connect(str(path))
    conn.execute("PRAGMA foreign_keys = OFF")
    try:
        for stmt in sql.splitlines():
            stmt = stmt.strip()
            if stmt:
                conn.execute(stmt)
        conn.commit()
    finally:
        conn.close()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--local", action="store_true")
    parser.add_argument("--remote", action="store_true")
    parser.add_argument("--sqlite", action="store_true")
    parser.add_argument("--dump", type=str, default="")
    args = parser.parse_args()
    if not (args.local or args.remote or args.sqlite or args.dump):
        args.local = args.remote = args.sqlite = True
    sql = build_sql()
    if args.dump:
        Path(args.dump).write_text(sql, encoding="utf-8")
    env = load_env()
    if args.local:
        run_local_mysql(sql, env)
        print("[OK] local MySQL seeded")
    if args.remote:
        run_remote_mysql(sql)
        print("[OK] remote MySQL seeded")
    if args.sqlite:
        for path in SQLITE_FILES:
            run_sqlite(path, sql)
            print(f"[OK] sqlite seeded: {path.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
