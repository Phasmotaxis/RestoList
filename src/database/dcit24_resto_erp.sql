-- ==============================================================================
-- DCIT24 Multi-Tenant Restaurant ERP & Reservation Platform
-- Unified Production, XAMPP, and In-Memory Genesis Schema + Seed Dataset
-- Clean-room standard SQL compatible with both MySQL 8.0 and SQLite3
-- ==============================================================================

/*!40014 SET FOREIGN_KEY_CHECKS=0 */;

-- 1. Tenants / Organizations Table
CREATE TABLE IF NOT EXISTS tenants (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    subdomain VARCHAR(64) NOT NULL UNIQUE,
    is_active INTEGER NOT NULL DEFAULT 1,
    is_listed INTEGER NOT NULL DEFAULT 1,
    bio VARCHAR(280) NULL,
    min_party_size INTEGER NOT NULL DEFAULT 1,
    max_party_size INTEGER NOT NULL DEFAULT 12,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. RBAC Roles Table
CREATE TABLE IF NOT EXISTS roles (
    id INTEGER PRIMARY KEY,
    name VARCHAR(64) NOT NULL UNIQUE,
    mask INTEGER NOT NULL UNIQUE,
    description VARCHAR(255)
);

-- 3. RBAC Permissions Table
CREATE TABLE IF NOT EXISTS permissions (
    id INTEGER PRIMARY KEY,
    name VARCHAR(64) NOT NULL UNIQUE,
    mask INTEGER NOT NULL UNIQUE,
    description VARCHAR(255)
);

-- 4. Users Table
CREATE TABLE IF NOT EXISTS users (
    id VARCHAR(36) PRIMARY KEY,
    tenant_id VARCHAR(36),
    email VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(128) NOT NULL,
    last_name VARCHAR(128) NOT NULL,
    role_mask INTEGER NOT NULL DEFAULT 4,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE
);

-- 5. Login Attempts (Brute Force Defense Engine)
CREATE TABLE IF NOT EXISTS login_attempts (
    id INTEGER PRIMARY KEY /*!40101 AUTO_INCREMENT */,
    scope VARCHAR(8) NOT NULL,
    subject VARCHAR(255) NOT NULL,
    attempted_at INTEGER NOT NULL
);

-- 6. Audit Logs (Compliance Trail)
CREATE TABLE IF NOT EXISTS audit_logs (
    id VARCHAR(36) PRIMARY KEY,
    tenant_id VARCHAR(36) NOT NULL,
    user_id VARCHAR(36),
    action VARCHAR(128) NOT NULL,
    entity VARCHAR(64) NOT NULL,
    entity_id VARCHAR(36),
    details TEXT,
    ip_address VARCHAR(45),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- 7. Organization Feature Flags
CREATE TABLE IF NOT EXISTS org_feature_flags (
    id VARCHAR(36) PRIMARY KEY,
    org_id VARCHAR(36) NOT NULL,
    flag_name VARCHAR(64) NOT NULL,
    enabled INTEGER NOT NULL DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (org_id) REFERENCES tenants(id) ON DELETE CASCADE
);

-- 8. Organization Invites
CREATE TABLE IF NOT EXISTS org_invites (
    id VARCHAR(36) PRIMARY KEY,
    org_id VARCHAR(36) NOT NULL,
    email VARCHAR(255) NOT NULL,
    role_mask INTEGER NOT NULL DEFAULT 4,
    token VARCHAR(64) NOT NULL UNIQUE,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    invited_by_user_id VARCHAR(36),
    FOREIGN KEY (org_id) REFERENCES tenants(id) ON DELETE CASCADE,
    FOREIGN KEY (invited_by_user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- 9. Dining Zones (Floor Plan Subdivisions)
CREATE TABLE IF NOT EXISTS dining_zones (
    id VARCHAR(36) PRIMARY KEY,
    org_id VARCHAR(36) NOT NULL,
    name VARCHAR(128) NOT NULL,
    capacity INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    archived_at TIMESTAMP NULL,
    FOREIGN KEY (org_id) REFERENCES tenants(id) ON DELETE CASCADE
);

-- 10. Dining Tables (Floor Plan Grid Layout)
CREATE TABLE IF NOT EXISTS dining_tables (
    id VARCHAR(36) PRIMARY KEY,
    org_id VARCHAR(36) NOT NULL,
    zone_id VARCHAR(36),
    label VARCHAR(64) NOT NULL,
    capacity INTEGER NOT NULL,
    x_coord INTEGER NOT NULL DEFAULT 0,
    y_coord INTEGER NOT NULL DEFAULT 0,
    is_combinable INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    archived_at TIMESTAMP NULL,
    FOREIGN KEY (org_id) REFERENCES tenants(id) ON DELETE CASCADE,
    FOREIGN KEY (zone_id) REFERENCES dining_zones(id) ON DELETE SET NULL
);

-- 11. Ingredients (Inventory ERP — Parent of Recipes, POs, Stock Movements)
CREATE TABLE IF NOT EXISTS ingredients (
    id VARCHAR(36) PRIMARY KEY,
    org_id VARCHAR(36) NOT NULL,
    name VARCHAR(255) NOT NULL,
    unit VARCHAR(32) NOT NULL,
    on_hand DECIMAL(10,2) NOT NULL DEFAULT 0,
    reorder_level DECIMAL(10,2) NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    archived_at TIMESTAMP NULL,
    FOREIGN KEY (org_id) REFERENCES tenants(id) ON DELETE CASCADE
);

-- 12. Reservations Table
CREATE TABLE IF NOT EXISTS reservations (
    id VARCHAR(36) PRIMARY KEY,
    org_id VARCHAR(36) NOT NULL,
    customer_id VARCHAR(36),
    customer_email VARCHAR(255) NULL,
    party_size INTEGER NOT NULL,
    start_at DATETIME NOT NULL,
    end_at DATETIME NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'pending',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (org_id) REFERENCES tenants(id) ON DELETE CASCADE
);

-- 13. Reservation Tables Junction (Combinable multi-table allocation)
CREATE TABLE IF NOT EXISTS reservation_tables (
    reservation_id VARCHAR(36) NOT NULL,
    table_id VARCHAR(36) NOT NULL,
    PRIMARY KEY (reservation_id, table_id),
    FOREIGN KEY (reservation_id) REFERENCES reservations(id) ON DELETE CASCADE,
    FOREIGN KEY (table_id) REFERENCES dining_tables(id) ON DELETE CASCADE
);

-- 14. Reservation Slots (15-Minute Discretized Buckets — Concurrency Lock)
CREATE TABLE IF NOT EXISTS reservation_slots (
    org_id VARCHAR(36) NOT NULL,
    table_id VARCHAR(36) NOT NULL,
    slot_start_utc DATETIME NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (org_id, table_id, slot_start_utc),
    FOREIGN KEY (org_id) REFERENCES tenants(id) ON DELETE CASCADE,
    FOREIGN KEY (table_id) REFERENCES dining_tables(id) ON DELETE CASCADE
);

-- 15. Waitlist Entries
CREATE TABLE IF NOT EXISTS waitlist_entries (
    id VARCHAR(36) PRIMARY KEY,
    org_id VARCHAR(36) NOT NULL,
    customer_id VARCHAR(36),
    party_size INTEGER NOT NULL,
    preferred_zone VARCHAR(36),
    position INTEGER NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'waiting',
    join_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    promoted_to_reservation_id VARCHAR(36),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (org_id) REFERENCES tenants(id) ON DELETE CASCADE
);

-- 16. Menu Items (Prices in signed centavos: BIGINT)
CREATE TABLE IF NOT EXISTS menu_items (
    id VARCHAR(36) PRIMARY KEY,
    org_id VARCHAR(36) NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price_centavos BIGINT NOT NULL,
    is_available INTEGER NOT NULL DEFAULT 1,
    dietary_tags VARCHAR(255),
    allergen_tags VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    archived_at TIMESTAMP NULL,
    FOREIGN KEY (org_id) REFERENCES tenants(id) ON DELETE CASCADE
);

-- 17. Menu Item Recipes (Bill of Materials — BOM)
CREATE TABLE IF NOT EXISTS menu_item_recipes (
    id VARCHAR(36) PRIMARY KEY,
    item_id VARCHAR(36) NOT NULL,
    ingredient_id VARCHAR(36) NOT NULL,
    quantity_required DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (item_id) REFERENCES menu_items(id) ON DELETE CASCADE,
    FOREIGN KEY (ingredient_id) REFERENCES ingredients(id) ON DELETE RESTRICT,
    UNIQUE (item_id, ingredient_id)
);

-- 18. Purchase Orders
CREATE TABLE IF NOT EXISTS purchase_orders (
    id VARCHAR(36) PRIMARY KEY,
    org_id VARCHAR(36) NOT NULL,
    ingredient_id VARCHAR(36) NOT NULL,
    quantity DECIMAL(10,2) NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    received_at TIMESTAMP NULL,
    FOREIGN KEY (org_id) REFERENCES tenants(id) ON DELETE CASCADE,
    FOREIGN KEY (ingredient_id) REFERENCES ingredients(id) ON DELETE RESTRICT
);

-- 19. Stock Movements (Append-only inventory audit ledger)
CREATE TABLE IF NOT EXISTS stock_movements (
    id VARCHAR(36) PRIMARY KEY,
    org_id VARCHAR(36) NOT NULL,
    ingredient_id VARCHAR(36) NOT NULL,
    quantity_delta DECIMAL(10,2) NOT NULL,
    reason VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (org_id) REFERENCES tenants(id) ON DELETE CASCADE,
    FOREIGN KEY (ingredient_id) REFERENCES ingredients(id) ON DELETE CASCADE
);

-- 20. Reviews & Ratings
CREATE TABLE IF NOT EXISTS reviews (
    id VARCHAR(36) PRIMARY KEY,
    org_id VARCHAR(36) NOT NULL,
    reservation_id VARCHAR(36),
    customer_id VARCHAR(36),
    rating INTEGER NOT NULL,
    comment TEXT,
    approved INTEGER NOT NULL DEFAULT 0,
    restaurant_response TEXT,
    response_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (org_id) REFERENCES tenants(id) ON DELETE CASCADE,
    FOREIGN KEY (reservation_id) REFERENCES reservations(id) ON DELETE SET NULL,
    FOREIGN KEY (customer_id) REFERENCES users(id) ON DELETE SET NULL
);

-- 21. Deposit Ledger (Append-only integer centavos)
CREATE TABLE IF NOT EXISTS deposit_ledger (
    id VARCHAR(36) PRIMARY KEY,
    org_id VARCHAR(36) NOT NULL,
    customer_id VARCHAR(36),
    amount_centavos BIGINT NOT NULL,
    action VARCHAR(32) NOT NULL,
    reason VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (org_id) REFERENCES tenants(id) ON DELETE CASCADE,
    FOREIGN KEY (customer_id) REFERENCES users(id) ON DELETE RESTRICT
);

-- 22. Loyalty Ledger (Append-only points transactions)
CREATE TABLE IF NOT EXISTS loyalty_ledger (
    id VARCHAR(36) PRIMARY KEY,
    org_id VARCHAR(36) NOT NULL,
    customer_id VARCHAR(36),
    points_delta INTEGER NOT NULL,
    reason VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (org_id) REFERENCES tenants(id) ON DELETE CASCADE,
    FOREIGN KEY (customer_id) REFERENCES users(id) ON DELETE RESTRICT
);

-- ==============================================================================
-- REALISTIC SEED DATASET (Parents strictly inserted before children)
-- 2+ Multi-Tenant Restaurants: Hiraya Bistro & Katipunan Grill
-- 5 Roles: SuperAdmin, Admin, Staff, FrontOfHouse, Kitchen, plus Customer
-- Password for all accounts: Password123!
-- ==============================================================================

-- 1. Seed RBAC Roles
REPLACE INTO roles (id, name, mask, description) VALUES
(1, 'SuperAdmin', 1, 'Full platform governance across all organizations'),
(2, 'Admin', 2, 'Restaurant organization owner and administrator'),
(3, 'User', 4, 'Standard restaurant operational staff member'),
(4, 'FrontOfHouse', 8, 'Host and server managing reservations and tables'),
(5, 'Kitchen', 16, 'Chef and kitchen team viewing orders and recipes');

-- 2. Seed Permissions
REPLACE INTO permissions (id, name, mask, description) VALUES
(1, 'TENANT_MANAGE', 1, 'Manage tenant settings and lifecycle'),
(2, 'USER_MANAGE', 2, 'Provision, configure, and archive users'),
(3, 'DATA_READ', 4, 'Read operational restaurant data'),
(4, 'DATA_WRITE', 8, 'Create and modify restaurant data'),
(5, 'RESERVATION_MANAGE', 16, 'Full access to floor plan, tables, and reservations'),
(6, 'RECIPE_VIEW', 32, 'Access to kitchen recipes, ingredients, and BOM');

-- 3. Seed Tenants (Restaurants)
REPLACE INTO tenants (id, name, subdomain, is_active) VALUES
('tenant-cvsu-main-001', 'CvSU Main Institutional Commissary', 'cvsu-main', 1),
('tenant-hiraya-001', 'Hiraya Bistro & Farm-to-Table', 'hiraya-bistro', 1),
('tenant-katipunan-002', 'Katipunan Grill & Smokehouse', 'katipunan-grill', 1);

-- Tenant storefront bios (Spotify-style short taglines shown to diners)
UPDATE tenants SET bio = 'The university commissary kitchen — affordable meals for students, staff, and visitors.' WHERE subdomain = 'cvsu-main';
UPDATE tenants SET bio = 'Farm-to-table Filipino dining with seasonal ingredients from our own backyard garden.' WHERE subdomain = 'hiraya-bistro';
UPDATE tenants SET bio = 'Smoked meats, inasal, and grill favorites fired up daily over charcoal.' WHERE subdomain = 'katipunan-grill';

-- 4. Seed Feature Flags
REPLACE INTO org_feature_flags (id, org_id, flag_name, enabled) VALUES
('ff-hiraya-001', 'tenant-hiraya-001', 'enable_floor_plan', 1),
('ff-hiraya-002', 'tenant-hiraya-001', 'enable_inventory_erp', 1),
('ff-hiraya-003', 'tenant-hiraya-001', 'enable_deposits', 1),
('ff-hiraya-004', 'tenant-hiraya-001', 'enable_loyalty', 1),
('ff-katipunan-001', 'tenant-katipunan-002', 'enable_floor_plan', 1),
('ff-katipunan-002', 'tenant-katipunan-002', 'enable_inventory_erp', 0),
('ff-katipunan-003', 'tenant-katipunan-002', 'enable_deposits', 0),
('ff-katipunan-004', 'tenant-katipunan-002', 'enable_loyalty', 1);

-- 5. Seed Users (Bcrypt hash for Password123!)
REPLACE INTO users (id, tenant_id, email, password_hash, first_name, last_name, role_mask) VALUES
('usr-superadmin-001', 'tenant-cvsu-main-001', 'superadmin@cvsu.edu.ph', '$2y$10$Jcoo52mXYib70fPHpAuIiO63hUzxiti7d.mhPuicyx6b.JYhcYqne', 'System', 'SuperAdmin', 1),
('usr-admin-002', 'tenant-cvsu-main-001', 'admin@cvsu.edu.ph', '$2y$10$Jcoo52mXYib70fPHpAuIiO63hUzxiti7d.mhPuicyx6b.JYhcYqne', 'Main', 'Admin', 2),
('usr-cvsu-manager', 'tenant-cvsu-main-001', 'manager@cvsu.edu.ph', '$2y$10$Jcoo52mXYib70fPHpAuIiO63hUzxiti7d.mhPuicyx6b.JYhcYqne', 'xxza', 'Demo', 2),
('usr-user-003', 'tenant-cvsu-main-001', 'user@cvsu.edu.ph', '$2y$10$Jcoo52mXYib70fPHpAuIiO63hUzxiti7d.mhPuicyx6b.JYhcYqne', 'Standard', 'Staff', 4),
('usr-hiraya-admin', 'tenant-hiraya-001', 'manager@hirayabistro.ph', '$2y$10$Jcoo52mXYib70fPHpAuIiO63hUzxiti7d.mhPuicyx6b.JYhcYqne', 'Yani', 'Demo', 2),
('usr-hiraya-foh', 'tenant-hiraya-001', 'foh@cvsu.edu.ph', '$2y$10$Jcoo52mXYib70fPHpAuIiO63hUzxiti7d.mhPuicyx6b.JYhcYqne', 'arezione', 'Demo', 8),
('usr-hiraya-kitchen', 'tenant-hiraya-001', 'kitchen@cvsu.edu.ph', '$2y$10$Jcoo52mXYib70fPHpAuIiO63hUzxiti7d.mhPuicyx6b.JYhcYqne', 'eyaa_b', 'Demo', 16),
('usr-katipunan-admin', 'tenant-katipunan-002', 'admin@katipunangrill.ph', '$2y$10$Jcoo52mXYib70fPHpAuIiO63hUzxiti7d.mhPuicyx6b.JYhcYqne', 'Shiella', 'Demo', 2),
('usr-kokoks-admin', 'tenant-kokoks-003', 'admin@kokoks.ph', '$2y$10$Jcoo52mXYib70fPHpAuIiO63hUzxiti7d.mhPuicyx6b.JYhcYqne', 'chyi', 'Demo', 2),
('usr-customer-001', 'tenant-hiraya-001', 'customer@cvsu.edu.ph', '$2y$10$Jcoo52mXYib70fPHpAuIiO63hUzxiti7d.mhPuicyx6b.JYhcYqne', 'zylin', 'Demo', 32);

-- 6. Seed Login Attempts
REPLACE INTO login_attempts (id, scope, subject, attempted_at) VALUES
(1, 'ip', '192.168.1.105', 1763648530),
(2, 'email', 'unknown@attacker.local', 1763648530),
(3, 'ip', '10.0.0.42', 1763712900);

-- 7. Seed Organization Invites
REPLACE INTO org_invites (id, org_id, email, role_mask, token, expires_at, created_at, invited_by_user_id) VALUES
('inv-001', 'tenant-hiraya-001', 'sommelier@hirayabistro.ph', 8, 'tok_inv_hiraya_sommelier_98234710', '2026-12-01 00:00:00', '2026-11-20 10:00:00', 'usr-hiraya-admin'),
('inv-002', 'tenant-katipunan-002', 'grillmaster@katipunangrill.ph', 16, 'tok_inv_katipunan_grillmaster_123498', '2026-12-01 00:00:00', '2026-11-20 11:30:00', 'usr-katipunan-admin');

-- 8. Seed Dining Zones
REPLACE INTO dining_zones (id, org_id, name, capacity) VALUES
('zone-hiraya-main', 'tenant-hiraya-001', 'Main Dining Hall', 40),
('zone-hiraya-patio', 'tenant-hiraya-001', 'Garden Patio', 24),
('zone-hiraya-private', 'tenant-hiraya-001', 'Silid Hiraya Private Room', 12),
('zone-katipunan-hall', 'tenant-katipunan-002', 'Pitmaster Main Hall', 50),
('zone-katipunan-deck', 'tenant-katipunan-002', 'Al Fresco Deck', 30);

-- 9. Seed Dining Tables (with 12x8 grid coordinates)
REPLACE INTO dining_tables (id, org_id, zone_id, label, capacity, x_coord, y_coord, is_combinable) VALUES
('tbl-h-01', 'tenant-hiraya-001', 'zone-hiraya-main', 'T1', 4, 1, 1, 1),
('tbl-h-02', 'tenant-hiraya-001', 'zone-hiraya-main', 'T2', 4, 3, 1, 1),
('tbl-h-03', 'tenant-hiraya-001', 'zone-hiraya-main', 'T3', 6, 5, 1, 0),
('tbl-h-04', 'tenant-hiraya-001', 'zone-hiraya-main', 'T4', 2, 1, 3, 0),
('tbl-h-05', 'tenant-hiraya-001', 'zone-hiraya-main', 'T5', 2, 3, 3, 0),
('tbl-h-06', 'tenant-hiraya-001', 'zone-hiraya-main', 'T6', 4, 5, 3, 1),
('tbl-h-07', 'tenant-hiraya-001', 'zone-hiraya-patio', 'P1', 4, 1, 5, 1),
('tbl-h-08', 'tenant-hiraya-001', 'zone-hiraya-patio', 'P2', 4, 3, 5, 1),
('tbl-h-09', 'tenant-hiraya-001', 'zone-hiraya-private', 'VIP-1', 12, 1, 7, 0),
('tbl-k-01', 'tenant-katipunan-002', 'zone-katipunan-hall', 'K1', 4, 1, 1, 1),
('tbl-k-02', 'tenant-katipunan-002', 'zone-katipunan-hall', 'K2', 4, 3, 1, 1),
('tbl-k-03', 'tenant-katipunan-002', 'zone-katipunan-hall', 'K3', 8, 5, 1, 0);

-- 10. Seed Ingredients (Inventory ERP)
REPLACE INTO ingredients (id, org_id, name, unit, on_hand, reorder_level) VALUES
('ing-h-001', 'tenant-hiraya-001', 'Pork Belly (Liempo)', 'kg', 45.50, 15.00),
('ing-h-002', 'tenant-hiraya-001', 'Beef Shank (Kamto)', 'kg', 30.00, 10.00),
('ing-h-003', 'tenant-hiraya-001', 'Roasted Peanut Butter Paste', 'kg', 18.00, 5.00),
('ing-h-004', 'tenant-hiraya-001', 'Fresh Tamarind Fruit', 'kg', 12.00, 3.00),
('ing-h-005', 'tenant-hiraya-001', 'Egg Noodles', 'kg', 25.00, 8.00),
('ing-h-006', 'tenant-hiraya-001', 'Ube Ice Cream Tub', 'liter', 20.00, 6.00),
('ing-k-001', 'tenant-katipunan-002', 'Beef Brisket Raw', 'kg', 80.00, 20.00),
('ing-k-002', 'tenant-katipunan-002', 'Whole Dressed Chicken', 'kg', 50.00, 15.00);

-- 11. Seed Menu Items (Prices in signed centavos: PHP 380.00 = 38000)
REPLACE INTO menu_items (id, org_id, name, description, price_centavos, is_available, dietary_tags, allergen_tags) VALUES
('menu-h-001', 'tenant-hiraya-001', 'Sinigang na Baboy sa Sampalok', 'Tender pork belly simmered in fresh tamarind broth with local water spinach and radish', 38000, 1, 'Pork, Gluten-Free', 'None'),
('menu-h-002', 'tenant-hiraya-001', 'Kare-Kareng Baka', 'Slow-braised beef shank and oxtail in roasted peanut sauce with native bagoong alamang', 52000, 1, 'Beef', 'Peanuts, Shellfish'),
('menu-h-003', 'tenant-hiraya-001', 'Crispy Pata Hiraya Style', 'Deep-fried pork knuckle served with spiced soy-vinegar dipping sauce', 75000, 1, 'Pork', 'Soy'),
('menu-h-004', 'tenant-hiraya-001', 'Pancit Canton Special', 'Wok-tossed egg noodles with shredded chicken, shrimp, cabbage, and carrots', 28000, 1, 'Chicken, Pork', 'Gluten, Shellfish'),
('menu-h-005', 'tenant-hiraya-001', 'Halo-Halo Supreme', 'Shaved ice with sweetened beans, nata de coco, macapuno, leche flan, and ube ice cream', 16000, 1, 'Vegetarian', 'Dairy'),
('menu-h-006', 'tenant-hiraya-001', 'Fresh Calamansi Cooler', 'Freshly squeezed Philippine lime with wild forest honey over crushed ice', 8500, 1, 'Vegan, Gluten-Free', 'None'),
('menu-k-001', 'tenant-katipunan-002', 'Smoked Beef Brisket Platter', '14-hour hickory smoked Batangas beef brisket with house barbecue glaze', 68000, 1, 'Beef', 'Soy, Mustard'),
('menu-k-002', 'tenant-katipunan-002', 'Inasal Chicken Leg Quarter', 'Marinated in annatto, lemongrass, and coconut vinegar, char-grilled over coconut charcoal', 26000, 1, 'Chicken', 'None');

-- 12. Seed Menu Item Recipes (Bill of Materials)
REPLACE INTO menu_item_recipes (id, item_id, ingredient_id, quantity_required) VALUES
('rec-001', 'menu-h-001', 'ing-h-001', 0.35),
('rec-002', 'menu-h-001', 'ing-h-004', 0.10),
('rec-003', 'menu-h-002', 'ing-h-002', 0.40),
('rec-004', 'menu-h-002', 'ing-h-003', 0.15),
('rec-005', 'menu-h-004', 'ing-h-005', 0.20),
('rec-006', 'menu-h-005', 'ing-h-006', 0.15),
('rec-007', 'menu-k-001', 'ing-k-001', 0.50),
('rec-008', 'menu-k-002', 'ing-k-002', 0.45);

-- 13. Seed Purchase Orders (Procurement ERP)
REPLACE INTO purchase_orders (id, org_id, ingredient_id, quantity, status, created_at, received_at) VALUES
('po-h-001', 'tenant-hiraya-001', 'ing-h-001', 50.00, 'received', '2026-11-18 08:00:00', '2026-11-19 14:00:00'),
('po-h-002', 'tenant-hiraya-001', 'ing-h-002', 30.00, 'pending', '2026-11-22 09:00:00', NULL),
('po-k-001', 'tenant-katipunan-002', 'ing-k-001', 100.00, 'received', '2026-11-17 07:30:00', '2026-11-18 11:00:00');

-- 14. Seed Stock Movements (Inventory Ledger)
REPLACE INTO stock_movements (id, org_id, ingredient_id, quantity_delta, reason, created_at) VALUES
('mov-h-001', 'tenant-hiraya-001', 'ing-h-001', 50.00, 'Purchase Order po-h-001 fulfillment', '2026-11-19 14:00:00'),
('mov-h-002', 'tenant-hiraya-001', 'ing-h-001', -4.50, 'Daily kitchen consumption batch 2026-11-20', '2026-11-20 22:00:00'),
('mov-h-003', 'tenant-hiraya-001', 'ing-h-002', -2.80, 'Daily kitchen consumption batch 2026-11-20', '2026-11-20 22:00:00'),
('mov-k-001', 'tenant-katipunan-002', 'ing-k-001', 100.00, 'Purchase Order po-k-001 fulfillment', '2026-11-18 11:00:00'),
('mov-k-002', 'tenant-katipunan-002', 'ing-k-001', -20.00, 'Smoked brisket weekend prep', '2026-11-20 06:00:00');

-- 15. Seed Sample Reservations
REPLACE INTO reservations (id, org_id, customer_id, party_size, start_at, end_at, status, notes) VALUES
('res-demo-001', 'tenant-hiraya-001', 'usr-customer-001', 4, '2026-11-25 18:00:00', '2026-11-25 19:30:00', 'confirmed', 'Window seating requested; birthday dinner'),
('res-demo-002', 'tenant-hiraya-001', 'usr-customer-001', 2, '2026-11-25 20:00:00', '2026-11-25 21:00:00', 'confirmed', 'Quiet table for two');

-- 16. Seed Reservation Tables
REPLACE INTO reservation_tables (reservation_id, table_id) VALUES
('res-demo-001', 'tbl-h-01'),
('res-demo-002', 'tbl-h-04');

-- 17. Seed Reservation Slots (15-minute intervals)
REPLACE INTO reservation_slots (org_id, table_id, slot_start_utc) VALUES
('tenant-hiraya-001', 'tbl-h-01', '2026-11-25 18:00:00'),
('tenant-hiraya-001', 'tbl-h-01', '2026-11-25 18:15:00'),
('tenant-hiraya-001', 'tbl-h-01', '2026-11-25 18:30:00'),
('tenant-hiraya-001', 'tbl-h-01', '2026-11-25 18:45:00'),
('tenant-hiraya-001', 'tbl-h-01', '2026-11-25 19:00:00'),
('tenant-hiraya-001', 'tbl-h-01', '2026-11-25 19:15:00'),
('tenant-hiraya-001', 'tbl-h-04', '2026-11-25 20:00:00'),
('tenant-hiraya-001', 'tbl-h-04', '2026-11-25 20:15:00'),
('tenant-hiraya-001', 'tbl-h-04', '2026-11-25 20:30:00'),
('tenant-hiraya-001', 'tbl-h-04', '2026-11-25 20:45:00');

-- 18. Seed Waitlist Entries
REPLACE INTO waitlist_entries (id, org_id, customer_id, party_size, preferred_zone, position, status) VALUES
('wl-demo-001', 'tenant-hiraya-001', 'usr-customer-001', 4, 'zone-hiraya-main', 1, 'waiting'),
('wl-demo-002', 'tenant-hiraya-001', NULL, 2, 'zone-hiraya-patio', 2, 'waiting');

-- 19. Seed Deposit Ledger
REPLACE INTO deposit_ledger (id, org_id, customer_id, amount_centavos, action, reason) VALUES
('dep-001', 'tenant-hiraya-001', 'usr-customer-001', 100000, 'hold', 'Deposit hold for VIP reservation res-demo-001');

-- 20. Seed Loyalty Ledger
REPLACE INTO loyalty_ledger (id, org_id, customer_id, points_delta, reason) VALUES
('loy-001', 'tenant-hiraya-001', 'usr-customer-001', 150, 'Points earned for dining reservation res-demo-001');

-- 21. Seed Reviews
REPLACE INTO reviews (id, org_id, reservation_id, customer_id, rating, comment, approved, restaurant_response, response_at) VALUES
('rev-001', 'tenant-hiraya-001', 'res-demo-001', 'usr-customer-001', 5, 'Exquisite Sinigang broth and authentic Kare-Kare. Impeccable service by front-of-house team!', 1, 'Thank you for dining with us! We look forward to welcoming you back to Hiraya Bistro.', '2026-11-26 10:00:00');

-- 22. Seed Initial Audit Logs
REPLACE INTO audit_logs (id, tenant_id, user_id, action, entity, entity_id, details, ip_address) VALUES
('log-init-001', 'tenant-cvsu-main-001', 'usr-superadmin-001', 'SYSTEM_INIT', 'system', 'root', 'Initial system genesis provisioning executed', '127.0.0.1'),
('log-init-002', 'tenant-hiraya-001', 'usr-hiraya-admin', 'TENANT_PROVISION', 'tenants', 'tenant-hiraya-001', 'Hiraya Bistro organization activated with floor plan and ERP flags', '127.0.0.1'),
('log-init-003', 'tenant-katipunan-002', 'usr-katipunan-admin', 'TENANT_PROVISION', 'tenants', 'tenant-katipunan-002', 'Katipunan Grill activated with standard dining configuration', '127.0.0.1');

-- 23. Featured Filipino Partner Restaurants (Indang, Cavite trail)
-- Six additional tenant organizations with dining zones, floor-plan tables,
-- full menu catalogs (prices in integer centavos), feature flags, and approved reviews.
-- Mirrors database/seeds/003_featured_partners.sql for migrate.py dual-driver seeding.

-- 23.1 Featured partner tenants
REPLACE INTO tenants (id, name, subdomain, is_active) VALUES
('tenant-kokoks-003', 'KOKOKS', 'kokoks', 1),
('tenant-dostres-004', 'Dos Tres', 'dos-tres', 1),
('tenant-kripy-005', 'KripyPapi', 'kripy-papi', 1),
('tenant-kape-006', 'Kape & Pandesal', 'kape-pandesal', 1),
('tenant-ondwings-007', 'On D Wings', 'on-d-wings', 1),
('tenant-samgyup-008', 'Samgyup sa Farm Fresca Indang', 'samgyup-farm', 1);

-- Featured partner storefront bios
UPDATE tenants SET bio = 'Late-night Filipino comfort food — crispy, hearty, and always sharing-sized.' WHERE subdomain = 'kokoks';
UPDATE tenants SET bio = 'Three generations of adobo and silog recipes, cooked the way lola intended.' WHERE subdomain = 'dos-tres';
UPDATE tenants SET bio = 'Korean-style fried chicken and rice bowls — extra crispy, extra sarap.' WHERE subdomain = 'kripy-papi';
UPDATE tenants SET bio = 'Fresh pandesal at dawn, kapeng barako all day — the neighborhood bakery stop.' WHERE subdomain = 'kape-pandesal';
UPDATE tenants SET bio = 'Saucy, spicy, shareable wings — eat messy, leave happy.' WHERE subdomain = 'on-d-wings';
UPDATE tenants SET bio = 'All-you-can-eat Korean BBQ fresh off the grill, garden-side seating.' WHERE subdomain = 'samgyup-farm';

-- Per-tenant party size bounds (online reservations). Defaults are 1-12;
-- smaller venues tighten the cap, group-dining spots raise it.
UPDATE tenants SET min_party_size = 1, max_party_size = 8 WHERE subdomain = 'kape-pandesal';
UPDATE tenants SET min_party_size = 1, max_party_size = 10 WHERE subdomain = 'dos-tres';
UPDATE tenants SET min_party_size = 2, max_party_size = 20 WHERE subdomain = 'samgyup-farm';

-- 23.2 Feature flags (floor plan, inventory ERP, deposits, loyalty enabled)
REPLACE INTO org_feature_flags (id, org_id, flag_name, enabled) VALUES
('ff-kokoks-001', 'tenant-kokoks-003', 'enable_floor_plan', 1),
('ff-kokoks-002', 'tenant-kokoks-003', 'enable_inventory_erp', 1),
('ff-kokoks-003', 'tenant-kokoks-003', 'enable_deposits', 1),
('ff-kokoks-004', 'tenant-kokoks-003', 'enable_loyalty', 1),
('ff-dostres-001', 'tenant-dostres-004', 'enable_floor_plan', 1),
('ff-dostres-002', 'tenant-dostres-004', 'enable_inventory_erp', 1),
('ff-dostres-003', 'tenant-dostres-004', 'enable_deposits', 1),
('ff-dostres-004', 'tenant-dostres-004', 'enable_loyalty', 1),
('ff-kripy-001', 'tenant-kripy-005', 'enable_floor_plan', 1),
('ff-kripy-002', 'tenant-kripy-005', 'enable_inventory_erp', 1),
('ff-kripy-003', 'tenant-kripy-005', 'enable_deposits', 1),
('ff-kripy-004', 'tenant-kripy-005', 'enable_loyalty', 1),
('ff-kape-001', 'tenant-kape-006', 'enable_floor_plan', 1),
('ff-kape-002', 'tenant-kape-006', 'enable_inventory_erp', 1),
('ff-kape-003', 'tenant-kape-006', 'enable_deposits', 1),
('ff-kape-004', 'tenant-kape-006', 'enable_loyalty', 1),
('ff-ondwings-001', 'tenant-ondwings-007', 'enable_floor_plan', 1),
('ff-ondwings-002', 'tenant-ondwings-007', 'enable_inventory_erp', 1),
('ff-ondwings-003', 'tenant-ondwings-007', 'enable_deposits', 1),
('ff-ondwings-004', 'tenant-ondwings-007', 'enable_loyalty', 1),
('ff-samgyup-001', 'tenant-samgyup-008', 'enable_floor_plan', 1),
('ff-samgyup-002', 'tenant-samgyup-008', 'enable_inventory_erp', 1),
('ff-samgyup-003', 'tenant-samgyup-008', 'enable_deposits', 1),
('ff-samgyup-004', 'tenant-samgyup-008', 'enable_loyalty', 1);

-- 23.3 Dining zones (Main Dining Hall + Garden Terrace per partner)
REPLACE INTO dining_zones (id, org_id, name, capacity) VALUES
('zone-kok-main', 'tenant-kokoks-003', 'Inasal Main Hall', 30),
('zone-kok-terrace', 'tenant-kokoks-003', 'Kanto Terrace', 16),
('zone-dt-main', 'tenant-dostres-004', 'Kusina Main Hall', 30),
('zone-dt-terrace', 'tenant-dostres-004', 'Sampaguita Terrace', 16),
('zone-kp-main', 'tenant-kripy-005', 'Lechon House Main Hall', 30),
('zone-kp-terrace', 'tenant-kripy-005', 'Kusina Terrace', 16),
('zone-kpnd-main', 'tenant-kape-006', 'Kapehouse Main Floor', 24),
('zone-kpnd-terrace', 'tenant-kape-006', 'Patisserie Corner', 12),
('zone-odw-main', 'tenant-ondwings-007', 'Wings Arena Main Hall', 34),
('zone-odw-terrace', 'tenant-ondwings-007', 'Beer Garden Terrace', 18),
('zone-sg-main', 'tenant-samgyup-008', 'Samgyup Main Hall', 30),
('zone-sg-terrace', 'tenant-samgyup-008', 'Farm Fresh Terrace', 16);

-- 23.4 Dining tables (12x8 grid coordinates, mix of 2/4/6/8-seat and combinable)
REPLACE INTO dining_tables (id, org_id, zone_id, label, capacity, x_coord, y_coord, is_combinable) VALUES
('tbl-kok-01', 'tenant-kokoks-003', 'zone-kok-main', 'K1', 4, 1, 1, 1),
('tbl-kok-02', 'tenant-kokoks-003', 'zone-kok-main', 'K2', 4, 3, 1, 1),
('tbl-kok-03', 'tenant-kokoks-003', 'zone-kok-main', 'K3', 6, 5, 1, 0),
('tbl-kok-04', 'tenant-kokoks-003', 'zone-kok-terrace', 'KT1', 2, 1, 3, 0),
('tbl-kok-05', 'tenant-kokoks-003', 'zone-kok-terrace', 'KT2', 4, 3, 3, 1),
('tbl-kok-06', 'tenant-kokoks-003', 'zone-kok-terrace', 'KT3', 8, 5, 3, 0),
('tbl-dt-01', 'tenant-dostres-004', 'zone-dt-main', 'D1', 4, 1, 1, 1),
('tbl-dt-02', 'tenant-dostres-004', 'zone-dt-main', 'D2', 4, 3, 1, 1),
('tbl-dt-03', 'tenant-dostres-004', 'zone-dt-main', 'D3', 6, 5, 1, 0),
('tbl-dt-04', 'tenant-dostres-004', 'zone-dt-terrace', 'DT1', 2, 1, 3, 0),
('tbl-dt-05', 'tenant-dostres-004', 'zone-dt-terrace', 'DT2', 4, 3, 3, 1),
('tbl-dt-06', 'tenant-dostres-004', 'zone-dt-terrace', 'DT3', 8, 5, 3, 0),
('tbl-kp-01', 'tenant-kripy-005', 'zone-kp-main', 'P1', 4, 1, 1, 1),
('tbl-kp-02', 'tenant-kripy-005', 'zone-kp-main', 'P2', 4, 3, 1, 1),
('tbl-kp-03', 'tenant-kripy-005', 'zone-kp-main', 'P3', 6, 5, 1, 0),
('tbl-kp-04', 'tenant-kripy-005', 'zone-kp-terrace', 'PT1', 2, 1, 3, 0),
('tbl-kp-05', 'tenant-kripy-005', 'zone-kp-terrace', 'PT2', 4, 3, 3, 1),
('tbl-kp-06', 'tenant-kripy-005', 'zone-kp-terrace', 'PT3', 8, 5, 3, 0),
('tbl-kpnd-01', 'tenant-kape-006', 'zone-kpnd-main', 'ND1', 2, 1, 1, 0),
('tbl-kpnd-02', 'tenant-kape-006', 'zone-kpnd-main', 'ND2', 4, 3, 1, 1),
('tbl-kpnd-03', 'tenant-kape-006', 'zone-kpnd-main', 'ND3', 4, 5, 1, 1),
('tbl-kpnd-04', 'tenant-kape-006', 'zone-kpnd-terrace', 'NDT1', 2, 1, 3, 0),
('tbl-kpnd-05', 'tenant-kape-006', 'zone-kpnd-terrace', 'NDT2', 4, 3, 3, 1),
('tbl-kpnd-06', 'tenant-kape-006', 'zone-kpnd-terrace', 'NDT3', 6, 5, 3, 0),
('tbl-odw-01', 'tenant-ondwings-007', 'zone-odw-main', 'W1', 4, 1, 1, 1),
('tbl-odw-02', 'tenant-ondwings-007', 'zone-odw-main', 'W2', 4, 3, 1, 1),
('tbl-odw-03', 'tenant-ondwings-007', 'zone-odw-main', 'W3', 6, 5, 1, 0),
('tbl-odw-04', 'tenant-ondwings-007', 'zone-odw-terrace', 'WT1', 2, 1, 3, 0),
('tbl-odw-05', 'tenant-ondwings-007', 'zone-odw-terrace', 'WT2', 4, 3, 3, 1),
('tbl-odw-06', 'tenant-ondwings-007', 'zone-odw-terrace', 'WT3', 8, 5, 3, 0),
('tbl-sg-01', 'tenant-samgyup-008', 'zone-sg-main', 'S1', 4, 1, 1, 1),
('tbl-sg-02', 'tenant-samgyup-008', 'zone-sg-main', 'S2', 4, 3, 1, 1),
('tbl-sg-03', 'tenant-samgyup-008', 'zone-sg-main', 'S3', 6, 5, 1, 0),
('tbl-sg-04', 'tenant-samgyup-008', 'zone-sg-terrace', 'ST1', 2, 1, 3, 0),
('tbl-sg-05', 'tenant-samgyup-008', 'zone-sg-terrace', 'ST2', 4, 3, 3, 1),
('tbl-sg-06', 'tenant-samgyup-008', 'zone-sg-terrace', 'ST3', 8, 5, 3, 0);

-- 23.5 Menu items (prices in signed centavos: PHP 220.00 = 22000)
REPLACE INTO menu_items (id, org_id, name, description, price_centavos, is_available, dietary_tags, allergen_tags) VALUES
('menu-kok-001', 'tenant-kokoks-003', 'Chicken Inasal Paa', 'Cavite-style grilled chicken leg quarter basted in annatto, lemongrass, and calamansi-soy glaze', 22000, 1, 'Chicken', 'Soy'),
('menu-kok-002', 'tenant-kokoks-003', 'Chicken Inasal Pecho', 'Tender grilled chicken breast in house inasal marinade with spiced vinegar dip', 25000, 1, 'Chicken', 'Soy'),
('menu-kok-003', 'tenant-kokoks-003', 'Inasal Liempo', 'Char-grilled pork belly inasal-style over hot coals, served with java rice', 28000, 1, 'Pork', 'Soy'),
('menu-kok-004', 'tenant-kokoks-003', 'Java Rice', 'Garlic-fried rice cooked with java (flame-of-the-forest) leaves', 5500, 1, 'Vegetarian', 'None'),
('menu-kok-005', 'tenant-kokoks-003', 'Chicken Isaw', 'Grilled chicken intestines skewers with smoky barbecue basting', 9000, 1, 'Chicken', 'Soy'),
('menu-dt-001', 'tenant-dostres-004', 'Pork Sinigang', 'Sour tamarind broth with pork ribs, kangkong, radish, and string beans', 22000, 1, 'Pork', 'Fish Sauce'),
('menu-dt-002', 'tenant-dostres-004', 'Beef Kare-Kare', 'Oxtail and peanut stew with banana blossom, eggplant, and toasted rice', 26000, 1, 'Beef', 'Peanuts'),
('menu-dt-003', 'tenant-dostres-004', 'Chicken Adobo', 'Classic vinegar-braised chicken with garlic, bay leaf, and peppercorns', 19000, 1, 'Chicken', 'Soy'),
('menu-dt-004', 'tenant-dostres-004', 'Pork Menudo', 'Tomato-based pork stew with potatoes, carrots, raisins, and bell peppers', 18000, 1, 'Pork', 'Soy'),
('menu-dt-005', 'tenant-dostres-004', 'Pancit Canton', 'Stir-fried egg noodles with chicken, shrimp, cabbage, and carrots in soy gravy', 15000, 1, 'Chicken, Shrimp', 'Gluten, Shellfish, Soy'),
('menu-kp-001', 'tenant-kripy-005', 'Lechon Kawali', 'Deep-fried pork belly cubes with spiced vinegar and atchara', 25000, 1, 'Pork', 'None'),
('menu-kp-002', 'tenant-kripy-005', 'Lechon Belly', 'Crispy roasted pork belly strips with liver sauce and singkamas', 32000, 1, 'Pork', 'Soy'),
('menu-kp-003', 'tenant-kripy-005', 'Classic Cebu Lechon', 'Whole-roasted suckling pig with crackling skin, served by the kilo', 35000, 1, 'Pork', 'None'),
('menu-kp-004', 'tenant-kripy-005', 'Lechon Sisig', 'Sizzling minced lechon with egg, calamansi, and spicy soy-calamansi sauce', 22000, 1, 'Pork, Egg', 'Soy, Egg'),
('menu-kp-005', 'tenant-kripy-005', 'Lechon Rice Meal', 'Two pieces of crispy lechon belly over garlic rice with pickled papaya', 18000, 1, 'Pork', 'None'),
('menu-kpnd-001', 'tenant-kape-006', 'Classic Pandesal', 'Fresh-baked crusty bread roll, best enjoyed warm with butter', 3500, 1, 'Vegetarian', 'Gluten, Dairy'),
('menu-kpnd-002', 'tenant-kape-006', 'Cheese Pandesal', 'Stuffed pandesal roll filled with melted cheddar cheese', 5500, 1, 'Vegetarian', 'Gluten, Dairy'),
('menu-kpnd-003', 'tenant-kape-006', 'Ube Pandesal', 'Sweet ube-flavored pandesal roll with purple yam paste filling', 6000, 1, 'Vegetarian', 'Gluten, Dairy'),
('menu-kpnd-004', 'tenant-kape-006', 'Kapeng Barako', 'Robusta coffee brewed strong, the breakfast staple of Cavite', 7500, 1, 'Vegan, Gluten-Free', 'None'),
('menu-kpnd-005', 'tenant-kape-006', 'Iced Café Latte', 'Espresso with cold milk and ice, lightly sweetened', 11000, 1, 'Vegetarian', 'Dairy'),
('menu-odw-001', 'tenant-ondwings-007', 'Classic Buffalo', 'Fried chicken wings tossed in tangy buffalo hot sauce', 22000, 1, 'Chicken', 'Soy, Dairy'),
('menu-odw-002', 'tenant-ondwings-007', 'Garlic Parmesan', 'Wings tossed in garlic butter, parmesan, and parsley', 24000, 1, 'Chicken', 'Dairy'),
('menu-odw-003', 'tenant-ondwings-007', 'Honey BBQ', 'Sticky honey barbecue glaze with toasted sesame finish', 23000, 1, 'Chicken', 'Soy, Sesame'),
('menu-odw-004', 'tenant-ondwings-007', 'Korean Soy Garlic', 'Gochujang-free sweet soy garlic glaze, Korean street style', 24000, 1, 'Chicken', 'Soy, Sesame'),
('menu-odw-005', 'tenant-ondwings-007', 'Spicy Korean', 'Fiery gochugaru chili glaze with garlic and spring onion', 24000, 1, 'Chicken', 'Soy, Sesame'),
('menu-sg-001', 'tenant-samgyup-008', 'Samgyupsal Set', 'All-you-can-eat Korean BBQ pork belly set with sides and rice', 39900, 1, 'Pork', 'Soy, Sesame'),
('menu-sg-002', 'tenant-samgyup-008', 'Beef Bulgogi', 'Thinly sliced marinated beef grilled tableside with ssam wraps', 42000, 1, 'Beef', 'Soy, Sesame'),
('menu-sg-003', 'tenant-samgyup-008', 'Spicy Pork Bulgogi', 'Pork belly in spicy gochujang marinade, grilled to order', 39000, 1, 'Pork', 'Soy, Sesame'),
('menu-sg-004', 'tenant-samgyup-008', 'Korean Side Dish Set', 'Banchan spread: kimchi, japchae, seasoned spinach, and pickles', 12000, 1, 'Vegetarian', 'Soy, Sesame'),
('menu-sg-005', 'tenant-samgyup-008', 'Kimchi Fried Rice', 'Kimchi fried rice with egg, scallions, and sesame oil', 18000, 1, 'Egg', 'Egg, Soy, Sesame');

-- 23.6 Approved guest reviews (average ratings track partner scores 4.6-4.8)
REPLACE INTO reviews (id, org_id, reservation_id, customer_id, rating, comment, approved, restaurant_response, response_at) VALUES
('rev-kok-001', 'tenant-kokoks-003', NULL, NULL, 5, 'Best Chicken Inasal paa in Indang! Smoky, juicy, and the java rice is perfect.', 1, 'Salamat! See you again soon at KOKOKS.', '2026-11-28 09:00:00'),
('rev-kok-002', 'tenant-kokoks-003', NULL, NULL, 5, 'The Inasal Liempo is huge and worth every peso. Great value for a big group.', 1, NULL, NULL),
('rev-kok-003', 'tenant-kokoks-003', NULL, NULL, 5, 'Cavite inasal done right. Fast service, generous portions, and affordable prices.', 1, NULL, NULL),
('rev-kok-004', 'tenant-kokoks-003', NULL, NULL, 4, 'Delicious food and friendly staff. Gets crowded on weekends so book ahead.', 1, NULL, NULL),
('rev-dt-001', 'tenant-dostres-004', NULL, NULL, 5, 'Pork Sinigang here is the real deal. Very sour in the best way, super satisfying.', 1, 'Mabuhay! Dos Tres always welcomes you back to the table.', '2026-11-27 14:00:00'),
('rev-dt-002', 'tenant-dostres-004', NULL, NULL, 5, 'Chicken Adobo and Pork Menudo combo is unbeatable home-style cooking.', 1, NULL, NULL),
('rev-dt-003', 'tenant-dostres-004', NULL, NULL, 5, 'Beef Kare-Kare rich and flavorful. A must-try Filipino comfort meal.', 1, NULL, NULL),
('rev-dt-004', 'tenant-dostres-004', NULL, NULL, 5, 'Authentic lutong ulam at carinderia prices. Pancit Canton is a crowd favorite.', 1, NULL, NULL),
('rev-dt-005', 'tenant-dostres-004', NULL, NULL, 4, 'Tasty all around. Slight wait during lunch rush but worth it.', 1, NULL, NULL),
('rev-kp-001', 'tenant-kripy-005', NULL, NULL, 5, 'Lechon Kawali so crispy outside and melt-in-your-mouth inside. Legendary!', 1, 'Maraming salamat! KripyPapi loves feeding happy eaters.', '2026-11-26 18:00:00'),
('rev-kp-002', 'tenant-kripy-005', NULL, NULL, 5, 'The Classic Cebu Lechon was perfect for our family gathering. Skin crackled beautifully.', 1, NULL, NULL),
('rev-kp-003', 'tenant-kripy-005', NULL, NULL, 5, 'Lechon Sisig is an amazing twist. Spicy, savory, and addicting with rice.', 1, NULL, NULL),
('rev-kp-004', 'tenant-kripy-005', NULL, NULL, 4, 'Great lechon and friendly service. Picky eaters in our group all approved.', 1, NULL, NULL),
('rev-kpnd-001', 'tenant-kape-006', NULL, NULL, 5, 'Warm pandesal and Kapeng Barako at sunrise is peak Cavite life. Perfect coffee.', 1, 'Salamat sa piling! Balik kayo ulit sa Kape at Pandesal.', '2026-11-29 06:30:00'),
('rev-kpnd-002', 'tenant-kape-006', NULL, NULL, 5, 'Cheese Pandesal is freshly baked and gooey. Ube Pandesal is a sweet treat.', 1, NULL, NULL),
('rev-kpnd-003', 'tenant-kape-006', NULL, NULL, 5, 'Cozy little kapehouse. The Iced Café Latte is smooth and not too sweet.', 1, NULL, NULL),
('rev-kpnd-004', 'tenant-kape-006', NULL, NULL, 5, 'Best breakfast spot in Indang. Cheap, fast, and always fresh.', 1, NULL, NULL),
('rev-kpnd-005', 'tenant-kape-006', NULL, NULL, 4, 'Reliable morning stop. Could use more seating during rush hour.', 1, NULL, NULL),
('rev-odw-001', 'tenant-ondwings-007', NULL, NULL, 5, 'Garlic Parmesan wings are dangerously good. Crispy skin, flavorful sauce.', 1, 'Sarap! On D Wings sees you again soon.', '2026-11-28 20:00:00'),
('rev-odw-002', 'tenant-ondwings-007', NULL, NULL, 5, 'Honey BBQ wings with ice-cold beer is the best combo. Portions are generous.', 1, NULL, NULL),
('rev-odw-003', 'tenant-ondwings-007', NULL, NULL, 4, 'Solid wings and cold drinks. Spicy Korean is a nice kick.', 1, NULL, NULL),
('rev-odw-004', 'tenant-ondwings-007', NULL, NULL, 4, 'Good value for a wing night out with friends. Service was quick.', 1, NULL, NULL),
('rev-odw-005', 'tenant-ondwings-007', NULL, NULL, 5, 'Korean Soy Garlic wings are my new favorite. Highly recommended!', 1, NULL, NULL),
('rev-sg-001', 'tenant-samgyup-008', NULL, NULL, 5, 'Samgyupsal Set at the farm is such a relaxing experience. Meat quality is top notch.', 1, 'Samgyup sa Farm Fresca thanks you! Book ahead for a farm table.', '2026-11-27 19:00:00'),
('rev-sg-002', 'tenant-samgyup-008', NULL, NULL, 5, 'Beef Bulgogi marinated perfectly. The ssam wraps with fresh lettuce were amazing.', 1, NULL, NULL),
('rev-sg-003', 'tenant-samgyup-008', NULL, NULL, 5, 'Fresh air, fresh food. Kimchi Fried Rice is the perfect ending.', 1, NULL, NULL),
('rev-sg-004', 'tenant-samgyup-008', NULL, NULL, 4, 'Great Korean BBQ experience with a view of the farm. A bit pricey but worth it.', 1, NULL, NULL);

/*!40014 SET FOREIGN_KEY_CHECKS=1 */;
