-- Seed Data: Roles, Permissions, Default Tenants, Users & Audit Logs
-- Cross-driver compatible (ANSI SQL / MySQL / SQLite) using REPLACE INTO
REPLACE INTO roles (id, name, mask, description) VALUES
(1, 'SuperAdmin', 1, 'Full cross-tenant system control'),
(2, 'Admin', 2, 'Tenant administrator'),
(3, 'User', 4, 'Standard tenant user'),
(4, 'FrontOfHouse', 8, 'Host and server managing reservations and tables'),
(5, 'Kitchen', 16, 'Chef and kitchen team viewing orders and recipes');

REPLACE INTO permissions (id, name, mask, description) VALUES
(1, 'TENANT_MANAGE', 1, 'Manage tenant configuration'),
(2, 'USER_MANAGE', 2, 'Provision and edit tenant users'),
(3, 'DATA_READ', 4, 'Read operational tenant data'),
(4, 'DATA_WRITE', 8, 'Create and update operational tenant data'),
(5, 'RESERVATION_MANAGE', 16, 'Full access to floor plan, tables, and reservations'),
(6, 'RECIPE_VIEW', 32, 'Access to kitchen recipes, ingredients, and BOM');

REPLACE INTO tenants (id, name, subdomain, is_active) VALUES
('tenant-cvsu-main-001', 'Cavite State University Main Campus', 'cvsu-main', 1),
('tenant-cvsu-educ-002', 'CvSU College of Education', 'cvsu-educ', 1),
('tenant-hiraya-001', 'Hiraya Bistro & Farm-to-Table', 'hiraya-bistro', 1),
('tenant-katipunan-002', 'Katipunan Grill & Smokehouse', 'katipunan-grill', 1);

-- Feature flags for optional ERP modules (floor plan, inventory, deposits, loyalty)
REPLACE INTO org_feature_flags (id, org_id, flag_name, enabled) VALUES
('ff-hiraya-001', 'tenant-hiraya-001', 'enable_floor_plan', 1),
('ff-hiraya-002', 'tenant-hiraya-001', 'enable_inventory_erp', 1),
('ff-hiraya-003', 'tenant-hiraya-001', 'enable_deposits', 1),
('ff-hiraya-004', 'tenant-hiraya-001', 'enable_loyalty', 1),
('ff-katipunan-001', 'tenant-katipunan-002', 'enable_floor_plan', 1),
('ff-katipunan-002', 'tenant-katipunan-002', 'enable_inventory_erp', 0),
('ff-katipunan-003', 'tenant-katipunan-002', 'enable_deposits', 0),
('ff-katipunan-004', 'tenant-katipunan-002', 'enable_loyalty', 1);

-- Evaluation accounts (all passwords: Password123!)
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

REPLACE INTO audit_logs (id, tenant_id, user_id, action, entity, entity_id, details, ip_address) VALUES
('log-init-001', 'tenant-cvsu-main-001', 'usr-superadmin-001', 'SYSTEM_INIT', 'system', 'root', 'Initial system genesis provisioning executed', '127.0.0.1'),
('log-init-002', 'tenant-cvsu-main-001', 'usr-admin-002', 'TENANT_PROVISION', 'tenants', 'tenant-cvsu-main-001', 'Tenant verified and activated', '127.0.0.1'),
('log-init-003', 'tenant-cvsu-main-001', 'usr-user-003', 'USER_ONBOARD', 'users', 'usr-user-003', 'Standard user initialized', '127.0.0.1');
