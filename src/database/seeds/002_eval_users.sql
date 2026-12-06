-- Seed Data: Evaluation Tenant Restaurants & Documented Demo Users
-- Cross-driver compatible (ANSI SQL / MySQL / SQLite) using REPLACE INTO for idempotency.
-- Password for all users: Password123! (bcrypt $2y$10$...)

REPLACE INTO tenants (id, name, subdomain, is_active) VALUES
('tenant-hiraya-001', 'Hiraya Bistro & Farm-to-Table', 'hiraya-bistro', 1),
('tenant-katipunan-002', 'Katipunan Grill & Smokehouse', 'katipunan-grill', 1);

REPLACE INTO users (id, tenant_id, email, password_hash, first_name, last_name, role_mask) VALUES
('usr-superadmin-001', 'tenant-cvsu-main-001', 'superadmin@cvsu.edu.ph', '$2y$10$Jcoo52mXYib70fPHpAuIiO63hUzxiti7d.mhPuicyx6b.JYhcYqne', 'System', 'SuperAdmin', 1),
('usr-hiraya-admin', 'tenant-hiraya-001', 'manager@hirayabistro.ph', '$2y$10$Jcoo52mXYib70fPHpAuIiO63hUzxiti7d.mhPuicyx6b.JYhcYqne', 'Maria', 'Santos', 2),
('usr-user-003', 'tenant-cvsu-main-001', 'user@cvsu.edu.ph', '$2y$10$Jcoo52mXYib70fPHpAuIiO63hUzxiti7d.mhPuicyx6b.JYhcYqne', 'Standard', 'Staff', 4),
('usr-hiraya-foh', 'tenant-hiraya-001', 'foh@cvsu.edu.ph', '$2y$10$Jcoo52mXYib70fPHpAuIiO63hUzxiti7d.mhPuicyx6b.JYhcYqne', 'Paolo', 'Reyes', 8),
('usr-hiraya-kitchen', 'tenant-hiraya-001', 'kitchen@cvsu.edu.ph', '$2y$10$Jcoo52mXYib70fPHpAuIiO63hUzxiti7d.mhPuicyx6b.JYhcYqne', 'Chef Marco', 'Cruz', 16),
('usr-customer-001', 'tenant-hiraya-001', 'customer@cvsu.edu.ph', '$2y$10$Jcoo52mXYib70fPHpAuIiO63hUzxiti7d.mhPuicyx6b.JYhcYqne', 'Ana', 'Bautista', 32);
