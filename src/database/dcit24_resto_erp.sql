-- Panlasang Pinoy EIMS - MySQL 8.0 export (DCIT 24 deliverable)
-- Schema: 25 tables, 28 foreign keys. Sample records: 8 venues, 48 menu items, 8 users, 32 reservations.
-- Default password for all demo accounts: DemoPass!2026


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
DROP TABLE IF EXISTS `admin_venues`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `admin_venues` (
  `user_id` varchar(36) NOT NULL,
  `org_id` varchar(36) NOT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`user_id`,`org_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `admin_venues` WRITE;
/*!40000 ALTER TABLE `admin_venues` DISABLE KEYS */;
INSERT INTO `admin_venues` (`user_id`, `org_id`, `created_at`) VALUES ('usr-admin-001','tenant-banawe-008','2026-01-12 09:00:00');
INSERT INTO `admin_venues` (`user_id`, `org_id`, `created_at`) VALUES ('usr-admin-001','tenant-casa-003','2026-01-12 09:00:00');
INSERT INTO `admin_venues` (`user_id`, `org_id`, `created_at`) VALUES ('usr-admin-001','tenant-ember-001','2026-01-12 09:00:00');
INSERT INTO `admin_venues` (`user_id`, `org_id`, `created_at`) VALUES ('usr-admin-001','tenant-miso-002','2026-01-12 09:00:00');
INSERT INTO `admin_venues` (`user_id`, `org_id`, `created_at`) VALUES ('usr-admin-001','tenant-nori-007','2026-01-12 09:00:00');
INSERT INTO `admin_venues` (`user_id`, `org_id`, `created_at`) VALUES ('usr-admin-001','tenant-ocho-005','2026-01-12 09:00:00');
INSERT INTO `admin_venues` (`user_id`, `org_id`, `created_at`) VALUES ('usr-admin-001','tenant-saffron-006','2026-01-12 09:00:00');
INSERT INTO `admin_venues` (`user_id`, `org_id`, `created_at`) VALUES ('usr-admin-001','tenant-tide-004','2026-01-12 09:00:00');
INSERT INTO `admin_venues` (`user_id`, `org_id`, `created_at`) VALUES ('usr-ops-002','tenant-miso-002','2026-01-12 09:00:00');
INSERT INTO `admin_venues` (`user_id`, `org_id`, `created_at`) VALUES ('usr-ops-002','tenant-nori-007','2026-01-12 09:00:00');
INSERT INTO `admin_venues` (`user_id`, `org_id`, `created_at`) VALUES ('usr-super-001','tenant-banawe-008','2026-01-12 09:00:00');
INSERT INTO `admin_venues` (`user_id`, `org_id`, `created_at`) VALUES ('usr-super-001','tenant-casa-003','2026-01-12 09:00:00');
INSERT INTO `admin_venues` (`user_id`, `org_id`, `created_at`) VALUES ('usr-super-001','tenant-ember-001','2026-01-12 09:00:00');
INSERT INTO `admin_venues` (`user_id`, `org_id`, `created_at`) VALUES ('usr-super-001','tenant-miso-002','2026-01-12 09:00:00');
INSERT INTO `admin_venues` (`user_id`, `org_id`, `created_at`) VALUES ('usr-super-001','tenant-nori-007','2026-01-12 09:00:00');
INSERT INTO `admin_venues` (`user_id`, `org_id`, `created_at`) VALUES ('usr-super-001','tenant-ocho-005','2026-01-12 09:00:00');
INSERT INTO `admin_venues` (`user_id`, `org_id`, `created_at`) VALUES ('usr-super-001','tenant-saffron-006','2026-01-12 09:00:00');
INSERT INTO `admin_venues` (`user_id`, `org_id`, `created_at`) VALUES ('usr-super-001','tenant-tide-004','2026-01-12 09:00:00');
/*!40000 ALTER TABLE `admin_venues` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `audit_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `audit_logs` (
  `id` varchar(36) NOT NULL,
  `tenant_id` varchar(36) NOT NULL,
  `user_id` varchar(36) DEFAULT NULL,
  `action` varchar(128) NOT NULL,
  `entity` varchar(64) NOT NULL,
  `entity_id` varchar(36) DEFAULT NULL,
  `details` text,
  `ip_address` varchar(45) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `tenant_id` (`tenant_id`),
  KEY `idx_audit_logs_created_at` (`created_at`),
  CONSTRAINT `audit_logs_ibfk_1` FOREIGN KEY (`tenant_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `audit_logs` WRITE;
/*!40000 ALTER TABLE `audit_logs` DISABLE KEYS */;
INSERT INTO `audit_logs` (`id`, `tenant_id`, `user_id`, `action`, `entity`, `entity_id`, `details`, `ip_address`, `created_at`) VALUES ('log-seed-001','tenant-ember-001','usr-super-001','PLATFORM_SEED','system','root','Clean-room dataset seeded','127.0.0.1','2026-01-10 08:00:00');
INSERT INTO `audit_logs` (`id`, `tenant_id`, `user_id`, `action`, `entity`, `entity_id`, `details`, `ip_address`, `created_at`) VALUES ('log-seed-002','tenant-ember-001','usr-admin-001','VENUE_CONFIG','tenants','tenant-ember-001','Venue profile configured','127.0.0.1','2026-01-10 08:05:00');
INSERT INTO `audit_logs` (`id`, `tenant_id`, `user_id`, `action`, `entity`, `entity_id`, `details`, `ip_address`, `created_at`) VALUES ('log-seed-003','tenant-miso-002','usr-ops-002','VENUE_CONFIG','tenants','tenant-miso-002','Venue profile configured','127.0.0.1','2026-01-10 08:06:00');
/*!40000 ALTER TABLE `audit_logs` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `deposit_ledger`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `deposit_ledger` (
  `id` varchar(36) NOT NULL,
  `org_id` varchar(36) NOT NULL,
  `customer_id` varchar(36) DEFAULT NULL,
  `amount_centavos` bigint NOT NULL,
  `action` varchar(32) NOT NULL,
  `reason` varchar(255) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `org_id` (`org_id`),
  KEY `customer_id` (`customer_id`),
  CONSTRAINT `deposit_ledger_ibfk_1` FOREIGN KEY (`org_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE,
  CONSTRAINT `deposit_ledger_ibfk_2` FOREIGN KEY (`customer_id`) REFERENCES `users` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `deposit_ledger` WRITE;
/*!40000 ALTER TABLE `deposit_ledger` DISABLE KEYS */;
/*!40000 ALTER TABLE `deposit_ledger` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `dining_tables`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `dining_tables` (
  `id` varchar(36) NOT NULL,
  `org_id` varchar(36) NOT NULL,
  `zone_id` varchar(36) DEFAULT NULL,
  `label` varchar(64) NOT NULL,
  `capacity` int NOT NULL,
  `x_coord` int NOT NULL DEFAULT '0',
  `y_coord` int NOT NULL DEFAULT '0',
  `is_combinable` int NOT NULL DEFAULT '0',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `archived_at` timestamp NULL DEFAULT NULL,
  `status` varchar(20) NOT NULL DEFAULT 'available',
  `status_changed_at` datetime DEFAULT NULL,
  `current_reservation_id` varchar(36) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `org_id` (`org_id`),
  KEY `zone_id` (`zone_id`),
  CONSTRAINT `dining_tables_ibfk_1` FOREIGN KEY (`org_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE,
  CONSTRAINT `dining_tables_ibfk_2` FOREIGN KEY (`zone_id`) REFERENCES `dining_zones` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `dining_tables` WRITE;
/*!40000 ALTER TABLE `dining_tables` DISABLE KEYS */;
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-banawe-noodle-bar-1','tenant-banawe-008','zone-banawe-noodle-bar-1','Q1',2,120,0,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-banawe-noodle-bar-2','tenant-banawe-008','zone-banawe-noodle-bar-1','Q2',2,240,0,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-banawe-noodle-bar-3','tenant-banawe-008','zone-banawe-noodle-bar-2','Q3',4,0,120,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-banawe-noodle-bar-4','tenant-banawe-008','zone-banawe-noodle-bar-2','Q4',4,120,120,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-banawe-noodle-bar-5','tenant-banawe-008','zone-banawe-noodle-bar-2','Q5',6,240,120,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-banawe-noodle-bar-6','tenant-banawe-008','zone-banawe-noodle-bar-3','M1',8,0,240,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-casa-verde-1','tenant-casa-003','zone-casa-verde-1','G1',2,120,0,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-casa-verde-2','tenant-casa-003','zone-casa-verde-1','G2',4,240,0,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-casa-verde-3','tenant-casa-003','zone-casa-verde-1','G3',6,0,120,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-casa-verde-4','tenant-casa-003','zone-casa-verde-2','R1',4,120,120,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-casa-verde-5','tenant-casa-003','zone-casa-verde-2','R2',2,240,120,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-casa-verde-6','tenant-casa-003','zone-casa-verde-3','S1',8,0,240,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-ember-rye-1','tenant-ember-001','zone-ember-rye-1','D1',2,120,0,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-ember-rye-2','tenant-ember-001','zone-ember-rye-1','D2',4,240,0,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-ember-rye-3','tenant-ember-001','zone-ember-rye-1','D3',6,0,120,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-ember-rye-4','tenant-ember-001','zone-ember-rye-2','T1',4,120,120,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-ember-rye-5','tenant-ember-001','zone-ember-rye-2','T2',2,240,120,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-ember-rye-6','tenant-ember-001','zone-ember-rye-3','C1',8,0,240,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-miso-modern-1','tenant-miso-002','zone-miso-modern-1','K1',2,120,0,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-miso-modern-2','tenant-miso-002','zone-miso-modern-1','K2',2,240,0,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-miso-modern-3','tenant-miso-002','zone-miso-modern-2','M1',4,0,120,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-miso-modern-4','tenant-miso-002','zone-miso-modern-2','M2',4,120,120,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-miso-modern-5','tenant-miso-002','zone-miso-modern-2','M3',6,240,120,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-miso-modern-6','tenant-miso-002','zone-miso-modern-3','P1',10,0,240,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-nori-ash-1','tenant-nori-007','zone-nori-ash-1','N1',2,120,0,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-nori-ash-2','tenant-nori-007','zone-nori-ash-1','N2',2,240,0,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-nori-ash-3','tenant-nori-007','zone-nori-ash-2','R1',4,0,120,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-nori-ash-4','tenant-nori-007','zone-nori-ash-2','R2',4,120,120,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-nori-ash-5','tenant-nori-007','zone-nori-ash-2','R3',6,240,120,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-nori-ash-6','tenant-nori-007','zone-nori-ash-3','T1',8,0,240,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-ocho-coffee-lab-1','tenant-ocho-005','zone-ocho-coffee-lab-1','B1',2,120,0,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-ocho-coffee-lab-2','tenant-ocho-005','zone-ocho-coffee-lab-1','B2',2,240,0,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-ocho-coffee-lab-3','tenant-ocho-005','zone-ocho-coffee-lab-2','G1',4,0,120,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-ocho-coffee-lab-4','tenant-ocho-005','zone-ocho-coffee-lab-2','G2',4,120,120,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-ocho-coffee-lab-5','tenant-ocho-005','zone-ocho-coffee-lab-3','L1',6,240,120,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-ocho-coffee-lab-6','tenant-ocho-005','zone-ocho-coffee-lab-3','L2',2,0,240,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-saffron-courtyard-1','tenant-saffron-006','zone-saffron-courtyard-1','Y1',2,120,0,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-saffron-courtyard-2','tenant-saffron-006','zone-saffron-courtyard-1','Y2',4,240,0,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-saffron-courtyard-3','tenant-saffron-006','zone-saffron-courtyard-1','Y3',4,0,120,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-saffron-courtyard-4','tenant-saffron-006','zone-saffron-courtyard-2','H1',2,120,120,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-saffron-courtyard-5','tenant-saffron-006','zone-saffron-courtyard-2','H2',6,240,120,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-saffron-courtyard-6','tenant-saffron-006','zone-saffron-courtyard-3','V1',8,0,240,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-tide-tamarind-1','tenant-tide-004','zone-tide-tamarind-1','W1',2,120,0,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-tide-tamarind-2','tenant-tide-004','zone-tide-tamarind-1','W2',4,240,0,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-tide-tamarind-3','tenant-tide-004','zone-tide-tamarind-2','W3',4,0,120,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-tide-tamarind-4','tenant-tide-004','zone-tide-tamarind-2','W4',6,120,120,1,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-tide-tamarind-5','tenant-tide-004','zone-tide-tamarind-2','W5',2,240,120,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
INSERT INTO `dining_tables` (`id`, `org_id`, `zone_id`, `label`, `capacity`, `x_coord`, `y_coord`, `is_combinable`, `created_at`, `archived_at`, `status`, `status_changed_at`, `current_reservation_id`) VALUES ('tbl-tide-tamarind-6','tenant-tide-004','zone-tide-tamarind-3','C1',8,0,240,0,'2026-01-10 08:00:00',NULL,'available',NULL,NULL);
/*!40000 ALTER TABLE `dining_tables` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `dining_zones`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `dining_zones` (
  `id` varchar(36) NOT NULL,
  `org_id` varchar(36) NOT NULL,
  `name` varchar(128) NOT NULL,
  `capacity` int NOT NULL DEFAULT '0',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `archived_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `org_id` (`org_id`),
  CONSTRAINT `dining_zones_ibfk_1` FOREIGN KEY (`org_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `dining_zones` WRITE;
/*!40000 ALTER TABLE `dining_zones` DISABLE KEYS */;
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-banawe-noodle-bar-1','tenant-banawe-008','Noodle Counter',4,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-banawe-noodle-bar-2','tenant-banawe-008','Dining Room',14,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-banawe-noodle-bar-3','tenant-banawe-008','Meeting Room',8,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-casa-verde-1','tenant-casa-003','Garden',12,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-casa-verde-2','tenant-casa-003','Dining Room',6,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-casa-verde-3','tenant-casa-003','Sala',8,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-ember-rye-1','tenant-ember-001','Dining Room',12,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-ember-rye-2','tenant-ember-001','Terrace',6,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-ember-rye-3','tenant-ember-001','Chef\'s Counter',8,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-miso-modern-1','tenant-miso-002','Counter',4,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-miso-modern-2','tenant-miso-002','Dining Room',14,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-miso-modern-3','tenant-miso-002','Private Room',10,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-nori-ash-1','tenant-nori-007','Robata Counter',4,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-nori-ash-2','tenant-nori-007','Dining Room',14,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-nori-ash-3','tenant-nori-007','Tatami Room',8,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-ocho-coffee-lab-1','tenant-ocho-005','Roastery Bar',4,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-ocho-coffee-lab-2','tenant-ocho-005','Garden',8,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-ocho-coffee-lab-3','tenant-ocho-005','Loft',8,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-saffron-courtyard-1','tenant-saffron-006','Courtyard',10,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-saffron-courtyard-2','tenant-saffron-006','Dining Hall',8,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-saffron-courtyard-3','tenant-saffron-006','Haveli Room',8,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-tide-tamarind-1','tenant-tide-004','Pier Deck',6,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-tide-tamarind-2','tenant-tide-004','Dining Room',12,'2026-01-10 08:00:00',NULL);
INSERT INTO `dining_zones` (`id`, `org_id`, `name`, `capacity`, `created_at`, `archived_at`) VALUES ('zone-tide-tamarind-3','tenant-tide-004','Cabana',8,'2026-01-10 08:00:00',NULL);
/*!40000 ALTER TABLE `dining_zones` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `ingredients`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ingredients` (
  `id` varchar(36) NOT NULL,
  `org_id` varchar(36) NOT NULL,
  `name` varchar(255) NOT NULL,
  `unit` varchar(32) NOT NULL,
  `on_hand` decimal(10,2) NOT NULL DEFAULT '0.00',
  `reorder_level` decimal(10,2) NOT NULL DEFAULT '0.00',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `archived_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `org_id` (`org_id`),
  CONSTRAINT `ingredients_ibfk_1` FOREIGN KEY (`org_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `ingredients` WRITE;
/*!40000 ALTER TABLE `ingredients` DISABLE KEYS */;
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-banawe-noodle-bar-1','tenant-banawe-008','Sea salt (banawe-noodle-bar)','kg',18.00,4.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-banawe-noodle-bar-2','tenant-banawe-008','Cooking oil (banawe-noodle-bar)','L',12.00,3.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-banawe-noodle-bar-3','tenant-banawe-008','House spice blend (banawe-noodle-bar)','kg',6.50,2.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-casa-verde-1','tenant-casa-003','Sea salt (casa-verde)','kg',18.00,4.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-casa-verde-2','tenant-casa-003','Cooking oil (casa-verde)','L',12.00,3.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-casa-verde-3','tenant-casa-003','House spice blend (casa-verde)','kg',6.50,2.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-ember-rye-1','tenant-ember-001','Sea salt (ember-rye)','kg',18.00,4.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-ember-rye-2','tenant-ember-001','Cooking oil (ember-rye)','L',12.00,3.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-ember-rye-3','tenant-ember-001','House spice blend (ember-rye)','kg',6.50,2.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-miso-modern-1','tenant-miso-002','Sea salt (miso-modern)','kg',18.00,4.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-miso-modern-2','tenant-miso-002','Cooking oil (miso-modern)','L',12.00,3.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-miso-modern-3','tenant-miso-002','House spice blend (miso-modern)','kg',6.50,2.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-nori-ash-1','tenant-nori-007','Sea salt (nori-ash)','kg',18.00,4.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-nori-ash-2','tenant-nori-007','Cooking oil (nori-ash)','L',12.00,3.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-nori-ash-3','tenant-nori-007','House spice blend (nori-ash)','kg',6.50,2.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-ocho-coffee-lab-1','tenant-ocho-005','Sea salt (ocho-coffee-lab)','kg',18.00,4.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-ocho-coffee-lab-2','tenant-ocho-005','Cooking oil (ocho-coffee-lab)','L',12.00,3.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-ocho-coffee-lab-3','tenant-ocho-005','House spice blend (ocho-coffee-lab)','kg',6.50,2.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-saffron-courtyard-1','tenant-saffron-006','Sea salt (saffron-courtyard)','kg',18.00,4.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-saffron-courtyard-2','tenant-saffron-006','Cooking oil (saffron-courtyard)','L',12.00,3.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-saffron-courtyard-3','tenant-saffron-006','House spice blend (saffron-courtyard)','kg',6.50,2.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-tide-tamarind-1','tenant-tide-004','Sea salt (tide-tamarind)','kg',18.00,4.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-tide-tamarind-2','tenant-tide-004','Cooking oil (tide-tamarind)','L',12.00,3.00,'2026-01-10 08:00:00',NULL);
INSERT INTO `ingredients` (`id`, `org_id`, `name`, `unit`, `on_hand`, `reorder_level`, `created_at`, `archived_at`) VALUES ('ing-tide-tamarind-3','tenant-tide-004','House spice blend (tide-tamarind)','kg',6.50,2.00,'2026-01-10 08:00:00',NULL);
/*!40000 ALTER TABLE `ingredients` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `login_attempts`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `login_attempts` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `scope` varchar(8) NOT NULL,
  `subject` varchar(255) NOT NULL,
  `attempted_at` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_login_attempts_lookup` (`scope`,`subject`,`attempted_at`)
) ENGINE=InnoDB AUTO_INCREMENT=224 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `login_attempts` WRITE;
/*!40000 ALTER TABLE `login_attempts` DISABLE KEYS */;
/*!40000 ALTER TABLE `login_attempts` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `loyalty_ledger`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `loyalty_ledger` (
  `id` varchar(36) NOT NULL,
  `org_id` varchar(36) NOT NULL,
  `customer_id` varchar(36) DEFAULT NULL,
  `points_delta` int NOT NULL,
  `reason` varchar(255) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `org_id` (`org_id`),
  KEY `customer_id` (`customer_id`),
  CONSTRAINT `loyalty_ledger_ibfk_1` FOREIGN KEY (`org_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE,
  CONSTRAINT `loyalty_ledger_ibfk_2` FOREIGN KEY (`customer_id`) REFERENCES `users` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `loyalty_ledger` WRITE;
/*!40000 ALTER TABLE `loyalty_ledger` DISABLE KEYS */;
/*!40000 ALTER TABLE `loyalty_ledger` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `menu_item_recipes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `menu_item_recipes` (
  `id` varchar(36) NOT NULL,
  `item_id` varchar(36) NOT NULL,
  `ingredient_id` varchar(36) NOT NULL,
  `quantity_required` decimal(10,2) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `item_id` (`item_id`,`ingredient_id`),
  KEY `ingredient_id` (`ingredient_id`),
  CONSTRAINT `menu_item_recipes_ibfk_1` FOREIGN KEY (`item_id`) REFERENCES `menu_items` (`id`) ON DELETE CASCADE,
  CONSTRAINT `menu_item_recipes_ibfk_2` FOREIGN KEY (`ingredient_id`) REFERENCES `ingredients` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `menu_item_recipes` WRITE;
/*!40000 ALTER TABLE `menu_item_recipes` DISABLE KEYS */;
/*!40000 ALTER TABLE `menu_item_recipes` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `menu_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `menu_items` (
  `id` varchar(36) NOT NULL,
  `org_id` varchar(36) NOT NULL,
  `name` varchar(255) NOT NULL,
  `description` text,
  `price_centavos` bigint NOT NULL,
  `is_available` int NOT NULL DEFAULT '1',
  `dietary_tags` varchar(255) DEFAULT NULL,
  `allergen_tags` varchar(255) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `archived_at` timestamp NULL DEFAULT NULL,
  `category` varchar(64) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `org_id` (`org_id`),
  CONSTRAINT `menu_items_ibfk_1` FOREIGN KEY (`org_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `menu_items` WRITE;
/*!40000 ALTER TABLE `menu_items` DISABLE KEYS */;
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-banawe-noodle-bar-01','tenant-banawe-008','Beef Brisket Noodle Soup','Clear broth, hand-pulled noodles, braised brisket.',44000,1,NULL,'gluten,soy','2026-01-10 08:00:00',NULL,'Noodles');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-banawe-noodle-bar-02','tenant-banawe-008','Char Siu Dry Noodles','Springy noodles, honey-glazed pork, scallion oil.',38000,1,NULL,'gluten,soy','2026-01-10 08:00:00',NULL,'Noodles');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-banawe-noodle-bar-03','tenant-banawe-008','Shrimp Wonton Soup','Pork and prawn wontons in aromatic broth.',36000,1,NULL,'shellfish,gluten,soy','2026-01-10 08:00:00',NULL,'Soup');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-banawe-noodle-bar-04','tenant-banawe-008','Scallion Pancake','Flaky griddled pancake with ginger vinegar.',22000,1,'vegan','gluten,soy','2026-01-10 08:00:00',NULL,'Sides');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-banawe-noodle-bar-05','tenant-banawe-008','Braised Tofu Claypot','Silken tofu, shiitake, glass noodles.',34000,1,'vegetarian,vegan','soy','2026-01-10 08:00:00',NULL,'Mains');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-banawe-noodle-bar-06','tenant-banawe-008','HK Milk Tea','Strong black tea with evaporated milk.',15000,1,'vegetarian,gluten-free','dairy','2026-01-10 08:00:00',NULL,'Drinks');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-casa-verde-01','tenant-casa-003','Charred Halloumi Salad','Grilled halloumi, watermelon, mint, sumac vinaigrette.',52000,1,'vegetarian,gluten-free','dairy','2026-01-10 08:00:00',NULL,'Salads');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-casa-verde-02','tenant-casa-003','Lamb Kofta Skewers','Spiced lamb, charred flatbread, cucumber yogurt.',68000,1,NULL,'gluten,dairy','2026-01-10 08:00:00',NULL,'Grill');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-casa-verde-03','tenant-casa-003','Wild Mushroom Orzo','Toasted orzo, forest mushrooms, aged parmesan.',54000,1,'vegetarian','gluten,dairy','2026-01-10 08:00:00',NULL,'Mains');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-casa-verde-04','tenant-casa-003','Roasted Pepper Hummus','Smoky capsicum, chickpea puree, olive oil.',36000,1,'vegetarian,vegan,gluten-free','sesame','2026-01-10 08:00:00',NULL,'Mezze');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-casa-verde-05','tenant-casa-003','Lemon Olive Cake','Syrup-soaked cake with whipped mascarpone.',34000,1,'vegetarian','gluten,dairy,eggs','2026-01-10 08:00:00',NULL,'Dessert');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-casa-verde-06','tenant-casa-003','Sparkling Blood Orange','Cold-pressed orange with rosemary tonic.',19000,1,'vegan,gluten-free',NULL,'2026-01-10 08:00:00',NULL,'Drinks');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-ember-rye-01','tenant-ember-001','Charred Ribeye','Dry-aged 45 days, bone marrow butter, watercress.',185000,1,'gluten-free',NULL,'2026-01-10 08:00:00',NULL,'Grill');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-ember-rye-02','tenant-ember-001','Smoked Brisket Plate','Fourteen-hour oak-smoked brisket with pickled mustard seed.',98000,1,NULL,NULL,'2026-01-10 08:00:00',NULL,'Grill');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-ember-rye-03','tenant-ember-001','Ember Cauliflower','Blistered florets, tahini crema, toasted hazelnut.',42000,1,'vegetarian,vegan','nuts','2026-01-10 08:00:00',NULL,'Vegetables');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-ember-rye-04','tenant-ember-001','Duck Fat Potatoes','Crisp smashed potatoes finished with chive creme fraiche.',38000,1,'vegetarian','dairy','2026-01-10 08:00:00',NULL,'Sides');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-ember-rye-05','tenant-ember-001','Burnt Honey Carrots','Heirloom carrots, labneh, sunflower seeds.',36000,1,'vegetarian,gluten-free','dairy','2026-01-10 08:00:00',NULL,'Sides');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-ember-rye-06','tenant-ember-001','Dark Chocolate Torte','Flourless cocoa torte with sea salt and olive oil.',45000,1,'vegetarian,gluten-free','eggs','2026-01-10 08:00:00',NULL,'Dessert');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-miso-modern-01','tenant-miso-002','Salmon Aburi Don','Torched salmon, citrus soy, shiso over warm rice.',68000,1,NULL,'fish,soy','2026-01-10 08:00:00',NULL,'Rice Bowls');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-miso-modern-02','tenant-miso-002','Miso Glazed Eggplant','Nasu dengaku with sesame and scallion.',38000,1,'vegetarian,vegan','soy,sesame','2026-01-10 08:00:00',NULL,'Small Plates');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-miso-modern-03','tenant-miso-002','Chicken Karaage','Ginger-marinated thigh with yuzu kewpie.',46000,1,NULL,'gluten,eggs','2026-01-10 08:00:00',NULL,'Small Plates');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-miso-modern-04','tenant-miso-002','Beef Tataki','Seared tenderloin, ponzu, crispy garlic.',72000,1,NULL,'soy','2026-01-10 08:00:00',NULL,'Small Plates');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-miso-modern-05','tenant-miso-002','Yuzu Soda','House yuzu cordial with sparkling water.',18000,1,'vegan',NULL,'2026-01-10 08:00:00',NULL,'Drinks');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-miso-modern-06','tenant-miso-002','Matcha Warabimochi','Chilled matcha jelly dusted with kinako.',32000,1,'vegetarian,gluten-free','soy','2026-01-10 08:00:00',NULL,'Dessert');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-nori-ash-01','tenant-nori-007','Binchotan Salmon','Charcoal-grilled salmon, smoked shoyu glaze.',84000,1,NULL,'fish,soy','2026-01-10 08:00:00',NULL,'Robata');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-nori-ash-02','tenant-nori-007','Charcoal Wagyu Skewers','A5 sirloin over binchotan with sansho pepper.',96000,1,'gluten-free','soy','2026-01-10 08:00:00',NULL,'Robata');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-nori-ash-03','tenant-nori-007','Shiso Cucumber Salad','Crushed cucumber, shiso, plum dressing.',32000,1,'vegan,gluten-free','soy','2026-01-10 08:00:00',NULL,'Small Plates');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-nori-ash-04','tenant-nori-007','Smoked Eel Nigiri','Two pieces, smoked kabayaki, toasted nori.',58000,1,NULL,'fish,soy','2026-01-10 08:00:00',NULL,'Sushi');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-nori-ash-05','tenant-nori-007','Sesame Miso Soup','White miso, toasted sesame, wakame.',18000,1,'vegetarian','soy,sesame','2026-01-10 08:00:00',NULL,'Soup');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-nori-ash-06','tenant-nori-007','Black Sesame Panna Cotta','Silky sesame custard with kinako crumble.',36000,1,'vegetarian,gluten-free','dairy,sesame','2026-01-10 08:00:00',NULL,'Dessert');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-ocho-coffee-lab-01','tenant-ocho-005','Single Origin Pour Over','Rotating washed lots, brewed to order.',22000,1,'vegan,gluten-free',NULL,'2026-01-10 08:00:00',NULL,'Coffee');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-ocho-coffee-lab-02','tenant-ocho-005','Burnt Basque Cheesecake','Deeply caramelized top, soft center.',32000,1,'vegetarian','dairy,eggs','2026-01-10 08:00:00',NULL,'Pastry');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-ocho-coffee-lab-03','tenant-ocho-005','Truffle Egg Toast','Sourdough, soft eggs, mushroom duxelles.',46000,1,NULL,'gluten,eggs,dairy','2026-01-10 08:00:00',NULL,'Brunch');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-ocho-coffee-lab-04','tenant-ocho-005','Slow Roast Pork Benedict','Crisp pork belly, hollandaise, watercress.',52000,1,NULL,'gluten,eggs,dairy','2026-01-10 08:00:00',NULL,'Brunch');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-ocho-coffee-lab-05','tenant-ocho-005','Iced Coconut Americano','Double shot with toasted coconut water.',19000,1,'vegan,gluten-free',NULL,'2026-01-10 08:00:00',NULL,'Coffee');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-ocho-coffee-lab-06','tenant-ocho-005','Banana Buckwheat Pancakes','Brown butter, roasted banana, maple.',41000,1,'vegetarian','gluten,eggs,dairy','2026-01-10 08:00:00',NULL,'Brunch');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-saffron-courtyard-01','tenant-saffron-006','Chicken Dum Biryani','Saffron rice layered with spiced chicken, sealed with dough.',56000,1,NULL,'dairy,gluten','2026-01-10 08:00:00',NULL,'Biryani');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-saffron-courtyard-02','tenant-saffron-006','Paneer Tikka Tandoor','Chargrilled paneer, bell pepper, ajwain.',48000,1,'vegetarian,gluten-free','dairy','2026-01-10 08:00:00',NULL,'Tandoor');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-saffron-courtyard-03','tenant-saffron-006','Dal Makhani','Black lentils simmered overnight with butter.',42000,1,'vegetarian,gluten-free','dairy','2026-01-10 08:00:00',NULL,'Curries');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-saffron-courtyard-04','tenant-saffron-006','Garlic Naan Basket','Three freshly baked naans with herb butter.',24000,1,'vegetarian','gluten,dairy','2026-01-10 08:00:00',NULL,'Breads');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-saffron-courtyard-05','tenant-saffron-006','Lamb Rogan Josh','Kashmiri chili, fennel, slow-braised lamb.',68000,1,'gluten-free','dairy','2026-01-10 08:00:00',NULL,'Curries');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-saffron-courtyard-06','tenant-saffron-006','Mango Lassi','Alphonso mango, thick yogurt, cardamom.',18000,1,'vegetarian,gluten-free','dairy','2026-01-10 08:00:00',NULL,'Drinks');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-tide-tamarind-01','tenant-tide-004','Grilled Pompano','Whole catch stuffed with lemongrass and calamansi.',88000,1,'gluten-free','fish','2026-01-10 08:00:00',NULL,'From the Grill');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-tide-tamarind-02','tenant-tide-004','Tamarind Prawn Skewers','Charred prawns brushed with palm sugar tamarind.',74000,1,'gluten-free','shellfish','2026-01-10 08:00:00',NULL,'Small Plates');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-tide-tamarind-03','tenant-tide-004','Charred Squid Ink Rice','Smoky squid, chili crisp, burnt lime.',62000,1,NULL,'shellfish','2026-01-10 08:00:00',NULL,'Mains');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-tide-tamarind-04','tenant-tide-004','Coconut Lime Ceviche','Daily fish cured in coconut milk and lime.',54000,1,'gluten-free','fish','2026-01-10 08:00:00',NULL,'Small Plates');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-tide-tamarind-05','tenant-tide-004','Garlic Butter Clams','Steamed clams, toasted garlic, sourdough.',66000,1,NULL,'shellfish,gluten,dairy','2026-01-10 08:00:00',NULL,'Mains');
INSERT INTO `menu_items` (`id`, `org_id`, `name`, `description`, `price_centavos`, `is_available`, `dietary_tags`, `allergen_tags`, `created_at`, `archived_at`, `category`) VALUES ('item-tide-tamarind-06','tenant-tide-004','Mango Sorbet','Carabao mango with chili salt.',28000,1,'vegan,gluten-free',NULL,'2026-01-10 08:00:00',NULL,'Dessert');
/*!40000 ALTER TABLE `menu_items` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `notification_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `notification_logs` (
  `id` varchar(36) NOT NULL,
  `org_id` varchar(36) NOT NULL,
  `channel` varchar(16) NOT NULL,
  `recipient` varchar(255) NOT NULL,
  `subject` varchar(255) DEFAULT NULL,
  `body` text,
  `status` varchar(16) NOT NULL DEFAULT 'sent',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `notification_logs` WRITE;
/*!40000 ALTER TABLE `notification_logs` DISABLE KEYS */;
/*!40000 ALTER TABLE `notification_logs` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `org_feature_flags`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `org_feature_flags` (
  `id` varchar(36) NOT NULL,
  `org_id` varchar(36) NOT NULL,
  `flag_name` varchar(64) NOT NULL,
  `enabled` int DEFAULT '0',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `org_id` (`org_id`,`flag_name`),
  CONSTRAINT `org_feature_flags_ibfk_1` FOREIGN KEY (`org_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `org_feature_flags` WRITE;
/*!40000 ALTER TABLE `org_feature_flags` DISABLE KEYS */;
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-031981370f2a','tenant-casa-003','enable_loyalty',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-0acc93f5877f','tenant-tide-004','enable_floor_plan',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-0f7fbd86850e','tenant-miso-002','enable_floor_plan',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-1493e74f61c4','tenant-saffron-006','enable_floor_plan',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-23afc1794bd6','tenant-ocho-005','enable_deposits',0,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-279602b61614','tenant-saffron-006','enable_deposits',0,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-28c749aed5a7','tenant-miso-002','enable_inventory_erp',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-3033ada913d3','tenant-ember-001','enable_floor_plan',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-33283b2fd37c','tenant-banawe-008','enable_deposits',0,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-353f7f80c3be','tenant-miso-002','enable_loyalty',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-43cdf0daece3','tenant-banawe-008','enable_loyalty',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-4459b717dfb5','tenant-casa-003','enable_inventory_erp',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-51e70af7c11d','tenant-saffron-006','enable_inventory_erp',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-56b91cb642b7','tenant-tide-004','enable_deposits',0,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-5a68d523c3e4','tenant-saffron-006','enable_loyalty',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-5b905cb55e50','tenant-casa-003','enable_deposits',0,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-5d53238427e7','tenant-ember-001','enable_loyalty',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-6811dd8dc38d','tenant-ember-001','enable_inventory_erp',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-68748a39b670','tenant-banawe-008','enable_floor_plan',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-7fe0da9d6d7c','tenant-ember-001','enable_deposits',0,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-94e94a29369c','tenant-ocho-005','enable_floor_plan',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-9670a3b9b862','tenant-nori-007','enable_loyalty',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-9d004e475423','tenant-nori-007','enable_inventory_erp',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-a79ccecc2ec5','tenant-ocho-005','enable_loyalty',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-ae7e16fb74c3','tenant-tide-004','enable_loyalty',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-b89b53e63b2a','tenant-miso-002','enable_deposits',0,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-be52dcb6dbe4','tenant-banawe-008','enable_inventory_erp',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-cd669b4b0de5','tenant-tide-004','enable_inventory_erp',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-d21a09a04824','tenant-casa-003','enable_floor_plan',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-ea376fd45175','tenant-nori-007','enable_floor_plan',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-f8d3f8881f59','tenant-nori-007','enable_deposits',0,'2026-01-10 08:00:00','2026-01-10 08:00:00');
INSERT INTO `org_feature_flags` (`id`, `org_id`, `flag_name`, `enabled`, `created_at`, `updated_at`) VALUES ('ff-f9f9c28d60d0','tenant-ocho-005','enable_inventory_erp',1,'2026-01-10 08:00:00','2026-01-10 08:00:00');
/*!40000 ALTER TABLE `org_feature_flags` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `org_invites`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `org_invites` (
  `id` varchar(36) NOT NULL,
  `org_id` varchar(36) NOT NULL,
  `role_mask` int NOT NULL DEFAULT '4',
  `email` varchar(255) NOT NULL,
  `token_hash` varchar(64) NOT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `expires_at` timestamp NOT NULL,
  `claimed_by_user_id` varchar(36) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `token_hash` (`token_hash`),
  KEY `org_id` (`org_id`),
  CONSTRAINT `org_invites_ibfk_1` FOREIGN KEY (`org_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `org_invites` WRITE;
/*!40000 ALTER TABLE `org_invites` DISABLE KEYS */;
/*!40000 ALTER TABLE `org_invites` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `permissions` (
  `id` int NOT NULL,
  `name` varchar(64) NOT NULL,
  `mask` int NOT NULL,
  `description` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`),
  UNIQUE KEY `mask` (`mask`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `permissions` WRITE;
/*!40000 ALTER TABLE `permissions` DISABLE KEYS */;
INSERT INTO `permissions` (`id`, `name`, `mask`, `description`) VALUES (1,'TENANT_MANAGE',1,'Manage platform venues');
INSERT INTO `permissions` (`id`, `name`, `mask`, `description`) VALUES (2,'USER_MANAGE',2,'Provision and edit venue users');
INSERT INTO `permissions` (`id`, `name`, `mask`, `description`) VALUES (3,'DATA_READ',4,'Read operational data');
INSERT INTO `permissions` (`id`, `name`, `mask`, `description`) VALUES (4,'DATA_WRITE',8,'Create and update operational data');
INSERT INTO `permissions` (`id`, `name`, `mask`, `description`) VALUES (5,'RESERVATION_MANAGE',16,'Manage tables and reservations');
INSERT INTO `permissions` (`id`, `name`, `mask`, `description`) VALUES (6,'RECIPE_VIEW',32,'View kitchen recipes and stock');
/*!40000 ALTER TABLE `permissions` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `platform_settings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `platform_settings` (
  `setting_key` varchar(64) NOT NULL,
  `setting_value` varchar(255) NOT NULL,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`setting_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `platform_settings` WRITE;
/*!40000 ALTER TABLE `platform_settings` DISABLE KEYS */;
INSERT INTO `platform_settings` (`setting_key`, `setting_value`, `updated_at`) VALUES ('advance_booking_days','30','2026-01-10 08:00:00');
INSERT INTO `platform_settings` (`setting_key`, `setting_value`, `updated_at`) VALUES ('auto_confirm','0','2026-01-10 08:00:00');
INSERT INTO `platform_settings` (`setting_key`, `setting_value`, `updated_at`) VALUES ('cancellation_cutoff_hours','2','2026-01-10 08:00:00');
INSERT INTO `platform_settings` (`setting_key`, `setting_value`, `updated_at`) VALUES ('maintenance_mode','0','2026-01-10 08:00:00');
/*!40000 ALTER TABLE `platform_settings` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `purchase_orders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `purchase_orders` (
  `id` varchar(36) NOT NULL,
  `org_id` varchar(36) NOT NULL,
  `ingredient_id` varchar(36) NOT NULL,
  `supplier_name` varchar(255) DEFAULT NULL,
  `quantity` decimal(10,2) NOT NULL,
  `status` varchar(32) NOT NULL DEFAULT 'pending',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `received_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `org_id` (`org_id`),
  KEY `ingredient_id` (`ingredient_id`),
  CONSTRAINT `purchase_orders_ibfk_1` FOREIGN KEY (`org_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE,
  CONSTRAINT `purchase_orders_ibfk_2` FOREIGN KEY (`ingredient_id`) REFERENCES `ingredients` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `purchase_orders` WRITE;
/*!40000 ALTER TABLE `purchase_orders` DISABLE KEYS */;
INSERT INTO `purchase_orders` (`id`, `org_id`, `ingredient_id`, `supplier_name`, `quantity`, `status`, `created_at`, `received_at`) VALUES ('po-banawe-noodle-bar-1','tenant-banawe-008','ing-banawe-noodle-bar-1',NULL,10.00,'pending','2026-12-15 09:00:00',NULL);
INSERT INTO `purchase_orders` (`id`, `org_id`, `ingredient_id`, `supplier_name`, `quantity`, `status`, `created_at`, `received_at`) VALUES ('po-casa-verde-1','tenant-casa-003','ing-casa-verde-1',NULL,10.00,'pending','2026-12-15 09:00:00',NULL);
INSERT INTO `purchase_orders` (`id`, `org_id`, `ingredient_id`, `supplier_name`, `quantity`, `status`, `created_at`, `received_at`) VALUES ('po-ember-rye-1','tenant-ember-001','ing-ember-rye-1',NULL,10.00,'pending','2026-12-15 09:00:00',NULL);
INSERT INTO `purchase_orders` (`id`, `org_id`, `ingredient_id`, `supplier_name`, `quantity`, `status`, `created_at`, `received_at`) VALUES ('po-miso-modern-1','tenant-miso-002','ing-miso-modern-1',NULL,10.00,'pending','2026-12-15 09:00:00',NULL);
INSERT INTO `purchase_orders` (`id`, `org_id`, `ingredient_id`, `supplier_name`, `quantity`, `status`, `created_at`, `received_at`) VALUES ('po-nori-ash-1','tenant-nori-007','ing-nori-ash-1',NULL,10.00,'pending','2026-12-15 09:00:00',NULL);
INSERT INTO `purchase_orders` (`id`, `org_id`, `ingredient_id`, `supplier_name`, `quantity`, `status`, `created_at`, `received_at`) VALUES ('po-ocho-coffee-lab-1','tenant-ocho-005','ing-ocho-coffee-lab-1',NULL,10.00,'pending','2026-12-15 09:00:00',NULL);
INSERT INTO `purchase_orders` (`id`, `org_id`, `ingredient_id`, `supplier_name`, `quantity`, `status`, `created_at`, `received_at`) VALUES ('po-saffron-courtyard-1','tenant-saffron-006','ing-saffron-courtyard-1',NULL,10.00,'pending','2026-12-15 09:00:00',NULL);
INSERT INTO `purchase_orders` (`id`, `org_id`, `ingredient_id`, `supplier_name`, `quantity`, `status`, `created_at`, `received_at`) VALUES ('po-tide-tamarind-1','tenant-tide-004','ing-tide-tamarind-1',NULL,10.00,'pending','2026-12-15 09:00:00',NULL);
/*!40000 ALTER TABLE `purchase_orders` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `reservation_slots`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `reservation_slots` (
  `org_id` varchar(36) NOT NULL,
  `table_id` varchar(36) NOT NULL,
  `slot_start_utc` datetime NOT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`org_id`,`table_id`,`slot_start_utc`),
  KEY `table_id` (`table_id`),
  CONSTRAINT `reservation_slots_ibfk_1` FOREIGN KEY (`org_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE,
  CONSTRAINT `reservation_slots_ibfk_2` FOREIGN KEY (`table_id`) REFERENCES `dining_tables` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `reservation_slots` WRITE;
/*!40000 ALTER TABLE `reservation_slots` DISABLE KEYS */;
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-banawe-008','tbl-banawe-noodle-bar-6','2026-12-20 10:00:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-banawe-008','tbl-banawe-noodle-bar-6','2026-12-20 10:15:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-banawe-008','tbl-banawe-noodle-bar-6','2026-12-20 10:30:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-banawe-008','tbl-banawe-noodle-bar-6','2026-12-20 10:45:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-banawe-008','tbl-banawe-noodle-bar-6','2026-12-20 11:00:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-banawe-008','tbl-banawe-noodle-bar-6','2026-12-20 11:15:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-casa-003','tbl-casa-verde-6','2026-12-20 10:00:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-casa-003','tbl-casa-verde-6','2026-12-20 10:15:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-casa-003','tbl-casa-verde-6','2026-12-20 10:30:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-casa-003','tbl-casa-verde-6','2026-12-20 10:45:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-casa-003','tbl-casa-verde-6','2026-12-20 11:00:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-casa-003','tbl-casa-verde-6','2026-12-20 11:15:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-ember-001','tbl-ember-rye-6','2026-12-20 10:00:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-ember-001','tbl-ember-rye-6','2026-12-20 10:15:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-ember-001','tbl-ember-rye-6','2026-12-20 10:30:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-ember-001','tbl-ember-rye-6','2026-12-20 10:45:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-ember-001','tbl-ember-rye-6','2026-12-20 11:00:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-ember-001','tbl-ember-rye-6','2026-12-20 11:15:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-miso-002','tbl-miso-modern-6','2026-12-20 10:00:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-miso-002','tbl-miso-modern-6','2026-12-20 10:15:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-miso-002','tbl-miso-modern-6','2026-12-20 10:30:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-miso-002','tbl-miso-modern-6','2026-12-20 10:45:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-miso-002','tbl-miso-modern-6','2026-12-20 11:00:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-miso-002','tbl-miso-modern-6','2026-12-20 11:15:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-nori-007','tbl-nori-ash-6','2026-12-20 10:00:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-nori-007','tbl-nori-ash-6','2026-12-20 10:15:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-nori-007','tbl-nori-ash-6','2026-12-20 10:30:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-nori-007','tbl-nori-ash-6','2026-12-20 10:45:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-nori-007','tbl-nori-ash-6','2026-12-20 11:00:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-nori-007','tbl-nori-ash-6','2026-12-20 11:15:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-ocho-005','tbl-ocho-coffee-lab-6','2026-12-20 10:00:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-ocho-005','tbl-ocho-coffee-lab-6','2026-12-20 10:15:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-ocho-005','tbl-ocho-coffee-lab-6','2026-12-20 10:30:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-ocho-005','tbl-ocho-coffee-lab-6','2026-12-20 10:45:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-ocho-005','tbl-ocho-coffee-lab-6','2026-12-20 11:00:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-ocho-005','tbl-ocho-coffee-lab-6','2026-12-20 11:15:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-saffron-006','tbl-saffron-courtyard-6','2026-12-20 10:00:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-saffron-006','tbl-saffron-courtyard-6','2026-12-20 10:15:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-saffron-006','tbl-saffron-courtyard-6','2026-12-20 10:30:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-saffron-006','tbl-saffron-courtyard-6','2026-12-20 10:45:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-saffron-006','tbl-saffron-courtyard-6','2026-12-20 11:00:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-saffron-006','tbl-saffron-courtyard-6','2026-12-20 11:15:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-tide-004','tbl-tide-tamarind-6','2026-12-20 10:00:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-tide-004','tbl-tide-tamarind-6','2026-12-20 10:15:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-tide-004','tbl-tide-tamarind-6','2026-12-20 10:30:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-tide-004','tbl-tide-tamarind-6','2026-12-20 10:45:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-tide-004','tbl-tide-tamarind-6','2026-12-20 11:00:00','2026-12-17 10:00:00');
INSERT INTO `reservation_slots` (`org_id`, `table_id`, `slot_start_utc`, `created_at`) VALUES ('tenant-tide-004','tbl-tide-tamarind-6','2026-12-20 11:15:00','2026-12-17 10:00:00');
/*!40000 ALTER TABLE `reservation_slots` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `reservation_tables`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `reservation_tables` (
  `reservation_id` varchar(36) NOT NULL,
  `table_id` varchar(36) NOT NULL,
  PRIMARY KEY (`reservation_id`,`table_id`),
  KEY `table_id` (`table_id`),
  CONSTRAINT `reservation_tables_ibfk_1` FOREIGN KEY (`reservation_id`) REFERENCES `reservations` (`id`) ON DELETE CASCADE,
  CONSTRAINT `reservation_tables_ibfk_2` FOREIGN KEY (`table_id`) REFERENCES `dining_tables` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `reservation_tables` WRITE;
/*!40000 ALTER TABLE `reservation_tables` DISABLE KEYS */;
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-banawe-noodle-bar-hist-1','tbl-banawe-noodle-bar-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-banawe-noodle-bar-hist-2','tbl-banawe-noodle-bar-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-banawe-noodle-bar-hist-3','tbl-banawe-noodle-bar-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-banawe-noodle-bar-up-1','tbl-banawe-noodle-bar-6');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-casa-verde-hist-1','tbl-casa-verde-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-casa-verde-hist-2','tbl-casa-verde-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-casa-verde-hist-3','tbl-casa-verde-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-casa-verde-up-1','tbl-casa-verde-6');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-ember-rye-hist-1','tbl-ember-rye-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-ember-rye-hist-2','tbl-ember-rye-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-ember-rye-hist-3','tbl-ember-rye-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-ember-rye-up-1','tbl-ember-rye-6');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-miso-modern-hist-1','tbl-miso-modern-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-miso-modern-hist-2','tbl-miso-modern-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-miso-modern-hist-3','tbl-miso-modern-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-miso-modern-up-1','tbl-miso-modern-6');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-nori-ash-hist-1','tbl-nori-ash-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-nori-ash-hist-2','tbl-nori-ash-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-nori-ash-hist-3','tbl-nori-ash-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-nori-ash-up-1','tbl-nori-ash-6');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-ocho-coffee-lab-hist-1','tbl-ocho-coffee-lab-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-ocho-coffee-lab-hist-2','tbl-ocho-coffee-lab-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-ocho-coffee-lab-hist-3','tbl-ocho-coffee-lab-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-ocho-coffee-lab-up-1','tbl-ocho-coffee-lab-6');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-saffron-courtyard-hist-1','tbl-saffron-courtyard-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-saffron-courtyard-hist-2','tbl-saffron-courtyard-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-saffron-courtyard-hist-3','tbl-saffron-courtyard-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-saffron-courtyard-up-1','tbl-saffron-courtyard-6');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-tide-tamarind-hist-1','tbl-tide-tamarind-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-tide-tamarind-hist-2','tbl-tide-tamarind-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-tide-tamarind-hist-3','tbl-tide-tamarind-1');
INSERT INTO `reservation_tables` (`reservation_id`, `table_id`) VALUES ('res-tide-tamarind-up-1','tbl-tide-tamarind-6');
/*!40000 ALTER TABLE `reservation_tables` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `reservations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `reservations` (
  `id` varchar(36) NOT NULL,
  `org_id` varchar(36) NOT NULL,
  `customer_id` varchar(36) DEFAULT NULL,
  `customer_email` varchar(255) DEFAULT NULL,
  `party_size` int NOT NULL,
  `start_at` datetime NOT NULL,
  `end_at` datetime NOT NULL,
  `status` varchar(32) NOT NULL DEFAULT 'pending',
  `notes` text,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `guest_email` varchar(255) DEFAULT NULL,
  `guest_email_verified_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `org_id` (`org_id`),
  CONSTRAINT `reservations_ibfk_1` FOREIGN KEY (`org_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `reservations` WRITE;
/*!40000 ALTER TABLE `reservations` DISABLE KEYS */;
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-banawe-noodle-bar-hist-1','tenant-banawe-008','usr-diner-001','diner1@example.com',2,'2026-10-12 04:00:00','2026-10-12 05:30:00','completed','Seeded historical visit','2026-10-12 04:00:00','2026-10-12 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-banawe-noodle-bar-hist-2','tenant-banawe-008','usr-diner-002','diner2@example.com',2,'2026-11-08 04:00:00','2026-11-08 05:30:00','completed','Seeded historical visit','2026-11-08 04:00:00','2026-11-08 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-banawe-noodle-bar-hist-3','tenant-banawe-008','usr-diner-003','diner3@example.com',2,'2026-11-22 04:00:00','2026-11-22 05:30:00','completed','Seeded historical visit','2026-11-22 04:00:00','2026-11-22 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-banawe-noodle-bar-up-1','tenant-banawe-008','usr-diner-001','diner1@example.com',4,'2026-12-20 10:00:00','2026-12-20 11:30:00','pending','Window seat requested','2026-12-17 10:00:00','2026-12-17 10:00:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-casa-verde-hist-1','tenant-casa-003','usr-diner-001','diner1@example.com',2,'2026-10-12 04:00:00','2026-10-12 05:30:00','completed','Seeded historical visit','2026-10-12 04:00:00','2026-10-12 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-casa-verde-hist-2','tenant-casa-003','usr-diner-002','diner2@example.com',2,'2026-11-08 04:00:00','2026-11-08 05:30:00','completed','Seeded historical visit','2026-11-08 04:00:00','2026-11-08 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-casa-verde-hist-3','tenant-casa-003','usr-diner-003','diner3@example.com',2,'2026-11-22 04:00:00','2026-11-22 05:30:00','completed','Seeded historical visit','2026-11-22 04:00:00','2026-11-22 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-casa-verde-up-1','tenant-casa-003','usr-diner-001','diner1@example.com',4,'2026-12-20 10:00:00','2026-12-20 11:30:00','pending','Window seat requested','2026-12-17 10:00:00','2026-12-17 10:00:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-ember-rye-hist-1','tenant-ember-001','usr-diner-001','diner1@example.com',2,'2026-10-12 04:00:00','2026-10-12 05:30:00','completed','Seeded historical visit','2026-10-12 04:00:00','2026-10-12 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-ember-rye-hist-2','tenant-ember-001','usr-diner-002','diner2@example.com',2,'2026-11-08 04:00:00','2026-11-08 05:30:00','completed','Seeded historical visit','2026-11-08 04:00:00','2026-11-08 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-ember-rye-hist-3','tenant-ember-001','usr-diner-003','diner3@example.com',2,'2026-11-22 04:00:00','2026-11-22 05:30:00','completed','Seeded historical visit','2026-11-22 04:00:00','2026-11-22 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-ember-rye-up-1','tenant-ember-001','usr-diner-001','diner1@example.com',4,'2026-12-20 10:00:00','2026-12-20 11:30:00','pending','Window seat requested','2026-12-17 10:00:00','2026-12-17 10:00:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-miso-modern-hist-1','tenant-miso-002','usr-diner-001','diner1@example.com',2,'2026-10-12 04:00:00','2026-10-12 05:30:00','completed','Seeded historical visit','2026-10-12 04:00:00','2026-10-12 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-miso-modern-hist-2','tenant-miso-002','usr-diner-002','diner2@example.com',2,'2026-11-08 04:00:00','2026-11-08 05:30:00','completed','Seeded historical visit','2026-11-08 04:00:00','2026-11-08 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-miso-modern-hist-3','tenant-miso-002','usr-diner-003','diner3@example.com',2,'2026-11-22 04:00:00','2026-11-22 05:30:00','completed','Seeded historical visit','2026-11-22 04:00:00','2026-11-22 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-miso-modern-up-1','tenant-miso-002','usr-diner-001','diner1@example.com',4,'2026-12-20 10:00:00','2026-12-20 11:30:00','pending','Window seat requested','2026-12-17 10:00:00','2026-12-17 10:00:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-nori-ash-hist-1','tenant-nori-007','usr-diner-001','diner1@example.com',2,'2026-10-12 04:00:00','2026-10-12 05:30:00','completed','Seeded historical visit','2026-10-12 04:00:00','2026-10-12 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-nori-ash-hist-2','tenant-nori-007','usr-diner-002','diner2@example.com',2,'2026-11-08 04:00:00','2026-11-08 05:30:00','completed','Seeded historical visit','2026-11-08 04:00:00','2026-11-08 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-nori-ash-hist-3','tenant-nori-007','usr-diner-003','diner3@example.com',2,'2026-11-22 04:00:00','2026-11-22 05:30:00','completed','Seeded historical visit','2026-11-22 04:00:00','2026-11-22 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-nori-ash-up-1','tenant-nori-007','usr-diner-001','diner1@example.com',4,'2026-12-20 10:00:00','2026-12-20 11:30:00','pending','Window seat requested','2026-12-17 10:00:00','2026-12-17 10:00:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-ocho-coffee-lab-hist-1','tenant-ocho-005','usr-diner-001','diner1@example.com',2,'2026-10-12 04:00:00','2026-10-12 05:30:00','completed','Seeded historical visit','2026-10-12 04:00:00','2026-10-12 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-ocho-coffee-lab-hist-2','tenant-ocho-005','usr-diner-002','diner2@example.com',2,'2026-11-08 04:00:00','2026-11-08 05:30:00','completed','Seeded historical visit','2026-11-08 04:00:00','2026-11-08 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-ocho-coffee-lab-hist-3','tenant-ocho-005','usr-diner-003','diner3@example.com',2,'2026-11-22 04:00:00','2026-11-22 05:30:00','completed','Seeded historical visit','2026-11-22 04:00:00','2026-11-22 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-ocho-coffee-lab-up-1','tenant-ocho-005','usr-diner-001','diner1@example.com',2,'2026-12-20 10:00:00','2026-12-20 11:30:00','pending','Window seat requested','2026-12-17 10:00:00','2026-12-17 10:00:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-saffron-courtyard-hist-1','tenant-saffron-006','usr-diner-001','diner1@example.com',2,'2026-10-12 04:00:00','2026-10-12 05:30:00','completed','Seeded historical visit','2026-10-12 04:00:00','2026-10-12 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-saffron-courtyard-hist-2','tenant-saffron-006','usr-diner-002','diner2@example.com',2,'2026-11-08 04:00:00','2026-11-08 05:30:00','completed','Seeded historical visit','2026-11-08 04:00:00','2026-11-08 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-saffron-courtyard-hist-3','tenant-saffron-006','usr-diner-003','diner3@example.com',2,'2026-11-22 04:00:00','2026-11-22 05:30:00','completed','Seeded historical visit','2026-11-22 04:00:00','2026-11-22 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-saffron-courtyard-up-1','tenant-saffron-006','usr-diner-001','diner1@example.com',4,'2026-12-20 10:00:00','2026-12-20 11:30:00','pending','Window seat requested','2026-12-17 10:00:00','2026-12-17 10:00:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-tide-tamarind-hist-1','tenant-tide-004','usr-diner-001','diner1@example.com',2,'2026-10-12 04:00:00','2026-10-12 05:30:00','completed','Seeded historical visit','2026-10-12 04:00:00','2026-10-12 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-tide-tamarind-hist-2','tenant-tide-004','usr-diner-002','diner2@example.com',2,'2026-11-08 04:00:00','2026-11-08 05:30:00','completed','Seeded historical visit','2026-11-08 04:00:00','2026-11-08 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-tide-tamarind-hist-3','tenant-tide-004','usr-diner-003','diner3@example.com',2,'2026-11-22 04:00:00','2026-11-22 05:30:00','completed','Seeded historical visit','2026-11-22 04:00:00','2026-11-22 05:30:00',NULL,NULL);
INSERT INTO `reservations` (`id`, `org_id`, `customer_id`, `customer_email`, `party_size`, `start_at`, `end_at`, `status`, `notes`, `created_at`, `updated_at`, `guest_email`, `guest_email_verified_at`) VALUES ('res-tide-tamarind-up-1','tenant-tide-004','usr-diner-001','diner1@example.com',4,'2026-12-20 10:00:00','2026-12-20 11:30:00','pending','Window seat requested','2026-12-17 10:00:00','2026-12-17 10:00:00',NULL,NULL);
/*!40000 ALTER TABLE `reservations` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `reviews`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `reviews` (
  `id` varchar(36) NOT NULL,
  `org_id` varchar(36) NOT NULL,
  `reservation_id` varchar(36) DEFAULT NULL,
  `customer_id` varchar(36) DEFAULT NULL,
  `rating` int NOT NULL,
  `comment` text,
  `approved` int NOT NULL DEFAULT '0',
  `restaurant_response` text,
  `response_at` timestamp NULL DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `org_id` (`org_id`),
  KEY `reservation_id` (`reservation_id`),
  KEY `customer_id` (`customer_id`),
  CONSTRAINT `reviews_ibfk_1` FOREIGN KEY (`org_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE,
  CONSTRAINT `reviews_ibfk_2` FOREIGN KEY (`reservation_id`) REFERENCES `reservations` (`id`) ON DELETE SET NULL,
  CONSTRAINT `reviews_ibfk_3` FOREIGN KEY (`customer_id`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `reviews` WRITE;
/*!40000 ALTER TABLE `reviews` DISABLE KEYS */;
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-banawe-noodle-bar-1','tenant-banawe-008',NULL,'usr-diner-001',5,'Thoughtful service and every plate landed at the right temperature.',1,NULL,NULL,'2026-11-11 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-banawe-noodle-bar-2','tenant-banawe-008',NULL,'usr-diner-002',4,'Great room for a long dinner, and the pacing between courses was spot on.',1,NULL,NULL,'2026-11-12 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-banawe-noodle-bar-3','tenant-banawe-008',NULL,'usr-diner-003',5,'Booked on a whim and left impressed. Will bring the whole team next time.',1,NULL,NULL,'2026-11-13 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-banawe-noodle-bar-4','tenant-banawe-008',NULL,'usr-diner-001',4,'Solid flavors and a thoughtful drinks list. The terrace is the seat to ask for.',1,NULL,NULL,'2026-11-14 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-casa-verde-1','tenant-casa-003',NULL,'usr-diner-001',5,'Thoughtful service and every plate landed at the right temperature.',1,NULL,NULL,'2026-11-11 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-casa-verde-2','tenant-casa-003',NULL,'usr-diner-002',4,'Great room for a long dinner, and the pacing between courses was spot on.',1,NULL,NULL,'2026-11-12 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-casa-verde-3','tenant-casa-003',NULL,'usr-diner-003',5,'Booked on a whim and left impressed. Will bring the whole team next time.',1,NULL,NULL,'2026-11-13 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-casa-verde-4','tenant-casa-003',NULL,'usr-diner-001',4,'Solid flavors and a thoughtful drinks list. The terrace is the seat to ask for.',1,NULL,NULL,'2026-11-14 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-ember-pending','tenant-ember-001',NULL,'usr-diner-001',4,'Lovely evening overall, though the dessert took a little longer than expected.',0,NULL,NULL,'2026-12-16 19:30:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-ember-rye-1','tenant-ember-001',NULL,'usr-diner-001',5,'Thoughtful service and every plate landed at the right temperature.',1,NULL,NULL,'2026-11-11 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-ember-rye-2','tenant-ember-001',NULL,'usr-diner-002',4,'Great room for a long dinner, and the pacing between courses was spot on.',1,NULL,NULL,'2026-11-12 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-ember-rye-3','tenant-ember-001',NULL,'usr-diner-003',5,'Booked on a whim and left impressed. Will bring the whole team next time.',1,NULL,NULL,'2026-11-13 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-ember-rye-4','tenant-ember-001',NULL,'usr-diner-001',4,'Solid flavors and a thoughtful drinks list. The terrace is the seat to ask for.',1,NULL,NULL,'2026-11-14 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-miso-modern-1','tenant-miso-002',NULL,'usr-diner-001',5,'Thoughtful service and every plate landed at the right temperature.',1,NULL,NULL,'2026-11-11 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-miso-modern-2','tenant-miso-002',NULL,'usr-diner-002',4,'Great room for a long dinner, and the pacing between courses was spot on.',1,NULL,NULL,'2026-11-12 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-miso-modern-3','tenant-miso-002',NULL,'usr-diner-003',5,'Booked on a whim and left impressed. Will bring the whole team next time.',1,NULL,NULL,'2026-11-13 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-miso-modern-4','tenant-miso-002',NULL,'usr-diner-001',4,'Solid flavors and a thoughtful drinks list. The terrace is the seat to ask for.',1,NULL,NULL,'2026-11-14 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-nori-ash-1','tenant-nori-007',NULL,'usr-diner-001',5,'Thoughtful service and every plate landed at the right temperature.',1,NULL,NULL,'2026-11-11 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-nori-ash-2','tenant-nori-007',NULL,'usr-diner-002',4,'Great room for a long dinner, and the pacing between courses was spot on.',1,NULL,NULL,'2026-11-12 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-nori-ash-3','tenant-nori-007',NULL,'usr-diner-003',5,'Booked on a whim and left impressed. Will bring the whole team next time.',1,NULL,NULL,'2026-11-13 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-nori-ash-4','tenant-nori-007',NULL,'usr-diner-001',4,'Solid flavors and a thoughtful drinks list. The terrace is the seat to ask for.',1,NULL,NULL,'2026-11-14 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-ocho-coffee-lab-1','tenant-ocho-005',NULL,'usr-diner-001',5,'Thoughtful service and every plate landed at the right temperature.',1,NULL,NULL,'2026-11-11 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-ocho-coffee-lab-2','tenant-ocho-005',NULL,'usr-diner-002',4,'Great room for a long dinner, and the pacing between courses was spot on.',1,NULL,NULL,'2026-11-12 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-ocho-coffee-lab-3','tenant-ocho-005',NULL,'usr-diner-003',5,'Booked on a whim and left impressed. Will bring the whole team next time.',1,NULL,NULL,'2026-11-13 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-ocho-coffee-lab-4','tenant-ocho-005',NULL,'usr-diner-001',4,'Solid flavors and a thoughtful drinks list. The terrace is the seat to ask for.',1,NULL,NULL,'2026-11-14 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-saffron-courtyard-1','tenant-saffron-006',NULL,'usr-diner-001',5,'Thoughtful service and every plate landed at the right temperature.',1,NULL,NULL,'2026-11-11 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-saffron-courtyard-2','tenant-saffron-006',NULL,'usr-diner-002',4,'Great room for a long dinner, and the pacing between courses was spot on.',1,NULL,NULL,'2026-11-12 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-saffron-courtyard-3','tenant-saffron-006',NULL,'usr-diner-003',5,'Booked on a whim and left impressed. Will bring the whole team next time.',1,NULL,NULL,'2026-11-13 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-saffron-courtyard-4','tenant-saffron-006',NULL,'usr-diner-001',4,'Solid flavors and a thoughtful drinks list. The terrace is the seat to ask for.',1,NULL,NULL,'2026-11-14 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-tide-tamarind-1','tenant-tide-004',NULL,'usr-diner-001',5,'Thoughtful service and every plate landed at the right temperature.',1,NULL,NULL,'2026-11-11 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-tide-tamarind-2','tenant-tide-004',NULL,'usr-diner-002',4,'Great room for a long dinner, and the pacing between courses was spot on.',1,NULL,NULL,'2026-11-12 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-tide-tamarind-3','tenant-tide-004',NULL,'usr-diner-003',5,'Booked on a whim and left impressed. Will bring the whole team next time.',1,NULL,NULL,'2026-11-13 12:00:00');
INSERT INTO `reviews` (`id`, `org_id`, `reservation_id`, `customer_id`, `rating`, `comment`, `approved`, `restaurant_response`, `response_at`, `created_at`) VALUES ('rev-tide-tamarind-4','tenant-tide-004',NULL,'usr-diner-001',4,'Solid flavors and a thoughtful drinks list. The terrace is the seat to ask for.',1,NULL,NULL,'2026-11-14 12:00:00');
/*!40000 ALTER TABLE `reviews` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `roles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `roles` (
  `id` int NOT NULL,
  `name` varchar(64) NOT NULL,
  `mask` int NOT NULL,
  `description` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`),
  UNIQUE KEY `mask` (`mask`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `roles` WRITE;
/*!40000 ALTER TABLE `roles` DISABLE KEYS */;
INSERT INTO `roles` (`id`, `name`, `mask`, `description`) VALUES (1,'SuperAdmin',1,'Full cross-tenant platform control');
INSERT INTO `roles` (`id`, `name`, `mask`, `description`) VALUES (2,'Admin',2,'Venue operations administrator');
INSERT INTO `roles` (`id`, `name`, `mask`, `description`) VALUES (3,'User',4,'Standard user account');
INSERT INTO `roles` (`id`, `name`, `mask`, `description`) VALUES (4,'FrontOfHouse',8,'Floor host and service team');
INSERT INTO `roles` (`id`, `name`, `mask`, `description`) VALUES (5,'Kitchen',16,'Kitchen and menu availability team');
INSERT INTO `roles` (`id`, `name`, `mask`, `description`) VALUES (6,'Customer',32,'Guest account');
/*!40000 ALTER TABLE `roles` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `stock_movements`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `stock_movements` (
  `id` varchar(36) NOT NULL,
  `org_id` varchar(36) NOT NULL,
  `ingredient_id` varchar(36) NOT NULL,
  `quantity_delta` decimal(10,2) NOT NULL,
  `reason` varchar(255) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `org_id` (`org_id`),
  KEY `ingredient_id` (`ingredient_id`),
  CONSTRAINT `stock_movements_ibfk_1` FOREIGN KEY (`org_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE,
  CONSTRAINT `stock_movements_ibfk_2` FOREIGN KEY (`ingredient_id`) REFERENCES `ingredients` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `stock_movements` WRITE;
/*!40000 ALTER TABLE `stock_movements` DISABLE KEYS */;
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-banawe-noodle-bar-1','tenant-banawe-008','ing-banawe-noodle-bar-1',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-banawe-noodle-bar-2','tenant-banawe-008','ing-banawe-noodle-bar-2',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-banawe-noodle-bar-3','tenant-banawe-008','ing-banawe-noodle-bar-3',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-casa-verde-1','tenant-casa-003','ing-casa-verde-1',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-casa-verde-2','tenant-casa-003','ing-casa-verde-2',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-casa-verde-3','tenant-casa-003','ing-casa-verde-3',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-ember-rye-1','tenant-ember-001','ing-ember-rye-1',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-ember-rye-2','tenant-ember-001','ing-ember-rye-2',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-ember-rye-3','tenant-ember-001','ing-ember-rye-3',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-miso-modern-1','tenant-miso-002','ing-miso-modern-1',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-miso-modern-2','tenant-miso-002','ing-miso-modern-2',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-miso-modern-3','tenant-miso-002','ing-miso-modern-3',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-nori-ash-1','tenant-nori-007','ing-nori-ash-1',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-nori-ash-2','tenant-nori-007','ing-nori-ash-2',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-nori-ash-3','tenant-nori-007','ing-nori-ash-3',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-ocho-coffee-lab-1','tenant-ocho-005','ing-ocho-coffee-lab-1',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-ocho-coffee-lab-2','tenant-ocho-005','ing-ocho-coffee-lab-2',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-ocho-coffee-lab-3','tenant-ocho-005','ing-ocho-coffee-lab-3',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-saffron-courtyard-1','tenant-saffron-006','ing-saffron-courtyard-1',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-saffron-courtyard-2','tenant-saffron-006','ing-saffron-courtyard-2',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-saffron-courtyard-3','tenant-saffron-006','ing-saffron-courtyard-3',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-tide-tamarind-1','tenant-tide-004','ing-tide-tamarind-1',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-tide-tamarind-2','tenant-tide-004','ing-tide-tamarind-2',2.50,'Opening stock count','2026-01-10 08:30:00');
INSERT INTO `stock_movements` (`id`, `org_id`, `ingredient_id`, `quantity_delta`, `reason`, `created_at`) VALUES ('mv-tide-tamarind-3','tenant-tide-004','ing-tide-tamarind-3',2.50,'Opening stock count','2026-01-10 08:30:00');
/*!40000 ALTER TABLE `stock_movements` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `tenants`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tenants` (
  `id` varchar(36) NOT NULL,
  `name` varchar(255) NOT NULL,
  `subdomain` varchar(64) NOT NULL,
  `is_active` int NOT NULL DEFAULT '1',
  `is_listed` tinyint(1) NOT NULL DEFAULT '1',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `bio` varchar(280) DEFAULT NULL,
  `min_party_size` tinyint unsigned NOT NULL DEFAULT '1',
  `max_party_size` tinyint unsigned NOT NULL DEFAULT '12',
  `cuisine` varchar(64) DEFAULT NULL,
  `location` varchar(160) DEFAULT NULL,
  `phone` varchar(32) DEFAULT NULL,
  `operating_hours` varchar(128) DEFAULT NULL,
  `parking` varchar(128) DEFAULT NULL,
  `price_tier` int NOT NULL DEFAULT '2',
  PRIMARY KEY (`id`),
  UNIQUE KEY `subdomain` (`subdomain`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `tenants` WRITE;
/*!40000 ALTER TABLE `tenants` DISABLE KEYS */;
INSERT INTO `tenants` (`id`, `name`, `subdomain`, `is_active`, `is_listed`, `created_at`, `updated_at`, `bio`, `min_party_size`, `max_party_size`, `cuisine`, `location`, `phone`, `operating_hours`, `parking`, `price_tier`) VALUES ('tenant-banawe-008','Banawe Noodle Bar','banawe-noodle-bar',1,1,'2026-01-10 08:00:00','2026-01-10 08:00:00','Hand-pulled noodles, clear broths, and roast meats carved to order.',1,12,'Cantonese','Binondo, Manila','+63 2 8808 5002','08:00 - 21:00 PHT','Public parking across Ongpin',2);
INSERT INTO `tenants` (`id`, `name`, `subdomain`, `is_active`, `is_listed`, `created_at`, `updated_at`, `bio`, `min_party_size`, `max_party_size`, `cuisine`, `location`, `phone`, `operating_hours`, `parking`, `price_tier`) VALUES ('tenant-casa-003','Casa Verde Kitchen','casa-verde',1,1,'2026-01-10 08:00:00','2026-01-10 08:00:00','Sunlit plates from the eastern Mediterranean, built for long lunches.',1,16,'Mediterranean','Katipunan, Quezon City','+63 2 8803 1154','10:00 - 22:00 PHT','Street parking and bicycle racks',2);
INSERT INTO `tenants` (`id`, `name`, `subdomain`, `is_active`, `is_listed`, `created_at`, `updated_at`, `bio`, `min_party_size`, `max_party_size`, `cuisine`, `location`, `phone`, `operating_hours`, `parking`, `price_tier`) VALUES ('tenant-ember-001','Ember & Rye','ember-rye',1,1,'2026-01-10 08:00:00','2026-01-10 08:00:00','Live-fire cooking, dry-aged steaks, and a cellar built around small growers.',1,14,'Modern Steakhouse','BGC, Taguig','+63 2 8801 4102','11:30 - 23:00 PHT','Valet parking on 5th Avenue',4);
INSERT INTO `tenants` (`id`, `name`, `subdomain`, `is_active`, `is_listed`, `created_at`, `updated_at`, `bio`, `min_party_size`, `max_party_size`, `cuisine`, `location`, `phone`, `operating_hours`, `parking`, `price_tier`) VALUES ('tenant-miso-002','Miso Modern','miso-modern',1,1,'2026-01-10 08:00:00','2026-01-10 08:00:00','A late-night izakaya pairing charcoal skewers with playful seasonal plates.',1,12,'Japanese Izakaya','Legazpi Village, Makati','+63 2 8802 7731','17:00 - 00:00 PHT','Basement parking at Legazpi Village',3);
INSERT INTO `tenants` (`id`, `name`, `subdomain`, `is_active`, `is_listed`, `created_at`, `updated_at`, `bio`, `min_party_size`, `max_party_size`, `cuisine`, `location`, `phone`, `operating_hours`, `parking`, `price_tier`) VALUES ('tenant-nori-007','Nori & Ash','nori-ash',1,1,'2026-01-10 08:00:00','2026-01-10 08:00:00','Binchotan robata, aged fish, and a tight list of sake by the glass.',1,12,'Japanese Robata','Kapitolyo, Pasig','+63 2 8807 3318','17:30 - 23:30 PHT','Limited street parking',4);
INSERT INTO `tenants` (`id`, `name`, `subdomain`, `is_active`, `is_listed`, `created_at`, `updated_at`, `bio`, `min_party_size`, `max_party_size`, `cuisine`, `location`, `phone`, `operating_hours`, `parking`, `price_tier`) VALUES ('tenant-ocho-005','Ocho Coffee Lab','ocho-coffee-lab',1,1,'2026-01-10 08:00:00','2026-01-10 08:00:00','Single-origin roasts, slow breakfasts, and a sunny corner for laptops.',1,10,'Specialty Cafe','Jaro, Iloilo City','+33 321 4405','07:00 - 20:00 PHT','Roadside parking bays',2);
INSERT INTO `tenants` (`id`, `name`, `subdomain`, `is_active`, `is_listed`, `created_at`, `updated_at`, `bio`, `min_party_size`, `max_party_size`, `cuisine`, `location`, `phone`, `operating_hours`, `parking`, `price_tier`) VALUES ('tenant-saffron-006','Saffron Courtyard','saffron-courtyard',1,1,'2026-01-10 08:00:00','2026-01-10 08:00:00','Tandoor smoke, long-simmered curries, and biryani sealed under pastry.',1,14,'North Indian','Intramuros, Manila','+63 2 8806 9220','11:00 - 22:00 PHT','Courtyard parking via Gate 2',3);
INSERT INTO `tenants` (`id`, `name`, `subdomain`, `is_active`, `is_listed`, `created_at`, `updated_at`, `bio`, `min_party_size`, `max_party_size`, `cuisine`, `location`, `phone`, `operating_hours`, `parking`, `price_tier`) VALUES ('tenant-tide-004','Tide & Tamarind','tide-tamarind',1,1,'2026-01-10 08:00:00','2026-01-10 08:00:00','Day-boat catch cooked over coconut husk and tamarind embers.',1,12,'Coastal Seafood','IT Park, Cebu City','+63 32 231 6604','11:00 - 22:30 PHT','Complimentary garage parking',3);
/*!40000 ALTER TABLE `tenants` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` varchar(36) NOT NULL,
  `tenant_id` varchar(36) NOT NULL,
  `email` varchar(255) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `first_name` varchar(128) NOT NULL,
  `last_name` varchar(128) NOT NULL,
  `role_mask` int NOT NULL DEFAULT '4',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `email_verified_at` datetime DEFAULT NULL,
  `email_verify_token_hash` varchar(64) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`),
  KEY `tenant_id` (`tenant_id`),
  CONSTRAINT `users_ibfk_1` FOREIGN KEY (`tenant_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` (`id`, `tenant_id`, `email`, `password_hash`, `first_name`, `last_name`, `role_mask`, `created_at`, `email_verified_at`, `email_verify_token_hash`) VALUES ('usr-admin-001','tenant-ember-001','admin@panlasangpinoy.ph','$2y$12$vZysYRQsIzsaNhJWHf1t8.QjP43hMOv0VN.K7PaTRBVx6see0Z1om','Morgan','Vale',2,'2026-01-12 09:00:00',NULL,NULL);
INSERT INTO `users` (`id`, `tenant_id`, `email`, `password_hash`, `first_name`, `last_name`, `role_mask`, `created_at`, `email_verified_at`, `email_verify_token_hash`) VALUES ('usr-diner-001','tenant-ember-001','diner1@example.com','$2y$12$vZysYRQsIzsaNhJWHf1t8.QjP43hMOv0VN.K7PaTRBVx6see0Z1om','Casey','Diaz',32,'2026-01-12 09:00:00',NULL,NULL);
INSERT INTO `users` (`id`, `tenant_id`, `email`, `password_hash`, `first_name`, `last_name`, `role_mask`, `created_at`, `email_verified_at`, `email_verify_token_hash`) VALUES ('usr-diner-002','tenant-miso-002','diner2@example.com','$2y$12$vZysYRQsIzsaNhJWHf1t8.QjP43hMOv0VN.K7PaTRBVx6see0Z1om','Taylor','Santos',32,'2026-01-12 09:00:00',NULL,NULL);
INSERT INTO `users` (`id`, `tenant_id`, `email`, `password_hash`, `first_name`, `last_name`, `role_mask`, `created_at`, `email_verified_at`, `email_verify_token_hash`) VALUES ('usr-diner-003','tenant-casa-003','diner3@example.com','$2y$12$vZysYRQsIzsaNhJWHf1t8.QjP43hMOv0VN.K7PaTRBVx6see0Z1om','Avery','Tan',32,'2026-01-12 09:00:00',NULL,NULL);
INSERT INTO `users` (`id`, `tenant_id`, `email`, `password_hash`, `first_name`, `last_name`, `role_mask`, `created_at`, `email_verified_at`, `email_verify_token_hash`) VALUES ('usr-foh-001','tenant-ember-001','foh@panlasangpinoy.ph','$2y$12$vZysYRQsIzsaNhJWHf1t8.QjP43hMOv0VN.K7PaTRBVx6see0Z1om','Riley','Cruz',8,'2026-01-12 09:00:00',NULL,NULL);
INSERT INTO `users` (`id`, `tenant_id`, `email`, `password_hash`, `first_name`, `last_name`, `role_mask`, `created_at`, `email_verified_at`, `email_verify_token_hash`) VALUES ('usr-kitchen-001','tenant-ember-001','kitchen@panlasangpinoy.ph','$2y$12$vZysYRQsIzsaNhJWHf1t8.QjP43hMOv0VN.K7PaTRBVx6see0Z1om','Jordan','Lim',16,'2026-01-12 09:00:00',NULL,NULL);
INSERT INTO `users` (`id`, `tenant_id`, `email`, `password_hash`, `first_name`, `last_name`, `role_mask`, `created_at`, `email_verified_at`, `email_verify_token_hash`) VALUES ('usr-ops-002','tenant-miso-002','ops@panlasangpinoy.ph','$2y$12$vZysYRQsIzsaNhJWHf1t8.QjP43hMOv0VN.K7PaTRBVx6see0Z1om','Quinn','Navarro',2,'2026-01-12 09:00:00',NULL,NULL);
INSERT INTO `users` (`id`, `tenant_id`, `email`, `password_hash`, `first_name`, `last_name`, `role_mask`, `created_at`, `email_verified_at`, `email_verify_token_hash`) VALUES ('usr-super-001','tenant-ember-001','superadmin@panlasangpinoy.ph','$2y$12$vZysYRQsIzsaNhJWHf1t8.QjP43hMOv0VN.K7PaTRBVx6see0Z1om','Alexis','Reyes',1,'2026-01-12 09:00:00',NULL,NULL);
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `waitlist_entries`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `waitlist_entries` (
  `id` varchar(36) NOT NULL,
  `org_id` varchar(36) NOT NULL,
  `customer_id` varchar(36) DEFAULT NULL,
  `party_size` int NOT NULL,
  `preferred_zone` varchar(36) DEFAULT NULL,
  `position` int NOT NULL,
  `status` varchar(32) NOT NULL DEFAULT 'waiting',
  `join_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `promoted_to_reservation_id` varchar(36) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `org_id` (`org_id`),
  CONSTRAINT `waitlist_entries_ibfk_1` FOREIGN KEY (`org_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `waitlist_entries` WRITE;
/*!40000 ALTER TABLE `waitlist_entries` DISABLE KEYS */;
INSERT INTO `waitlist_entries` (`id`, `org_id`, `customer_id`, `party_size`, `preferred_zone`, `position`, `status`, `join_at`, `promoted_to_reservation_id`, `created_at`) VALUES ('wl-banawe-noodle-bar-1','tenant-banawe-008','usr-diner-002',2,'zone-banawe-noodle-bar-2',1,'waiting','2026-12-18 09:30:00',NULL,'2026-12-18 09:30:00');
INSERT INTO `waitlist_entries` (`id`, `org_id`, `customer_id`, `party_size`, `preferred_zone`, `position`, `status`, `join_at`, `promoted_to_reservation_id`, `created_at`) VALUES ('wl-banawe-noodle-bar-2','tenant-banawe-008','usr-diner-003',4,'zone-banawe-noodle-bar-3',2,'waiting','2026-12-18 09:30:00',NULL,'2026-12-18 09:30:00');
INSERT INTO `waitlist_entries` (`id`, `org_id`, `customer_id`, `party_size`, `preferred_zone`, `position`, `status`, `join_at`, `promoted_to_reservation_id`, `created_at`) VALUES ('wl-casa-verde-1','tenant-casa-003','usr-diner-002',2,'zone-casa-verde-2',1,'waiting','2026-12-18 09:30:00',NULL,'2026-12-18 09:30:00');
INSERT INTO `waitlist_entries` (`id`, `org_id`, `customer_id`, `party_size`, `preferred_zone`, `position`, `status`, `join_at`, `promoted_to_reservation_id`, `created_at`) VALUES ('wl-casa-verde-2','tenant-casa-003','usr-diner-003',4,'zone-casa-verde-3',2,'waiting','2026-12-18 09:30:00',NULL,'2026-12-18 09:30:00');
INSERT INTO `waitlist_entries` (`id`, `org_id`, `customer_id`, `party_size`, `preferred_zone`, `position`, `status`, `join_at`, `promoted_to_reservation_id`, `created_at`) VALUES ('wl-ember-rye-1','tenant-ember-001','usr-diner-002',2,'zone-ember-rye-2',1,'waiting','2026-12-18 09:30:00',NULL,'2026-12-18 09:30:00');
INSERT INTO `waitlist_entries` (`id`, `org_id`, `customer_id`, `party_size`, `preferred_zone`, `position`, `status`, `join_at`, `promoted_to_reservation_id`, `created_at`) VALUES ('wl-ember-rye-2','tenant-ember-001','usr-diner-003',4,'zone-ember-rye-3',2,'waiting','2026-12-18 09:30:00',NULL,'2026-12-18 09:30:00');
INSERT INTO `waitlist_entries` (`id`, `org_id`, `customer_id`, `party_size`, `preferred_zone`, `position`, `status`, `join_at`, `promoted_to_reservation_id`, `created_at`) VALUES ('wl-miso-modern-1','tenant-miso-002','usr-diner-002',2,'zone-miso-modern-2',1,'waiting','2026-12-18 09:30:00',NULL,'2026-12-18 09:30:00');
INSERT INTO `waitlist_entries` (`id`, `org_id`, `customer_id`, `party_size`, `preferred_zone`, `position`, `status`, `join_at`, `promoted_to_reservation_id`, `created_at`) VALUES ('wl-miso-modern-2','tenant-miso-002','usr-diner-003',4,'zone-miso-modern-3',2,'waiting','2026-12-18 09:30:00',NULL,'2026-12-18 09:30:00');
INSERT INTO `waitlist_entries` (`id`, `org_id`, `customer_id`, `party_size`, `preferred_zone`, `position`, `status`, `join_at`, `promoted_to_reservation_id`, `created_at`) VALUES ('wl-nori-ash-1','tenant-nori-007','usr-diner-002',2,'zone-nori-ash-2',1,'waiting','2026-12-18 09:30:00',NULL,'2026-12-18 09:30:00');
INSERT INTO `waitlist_entries` (`id`, `org_id`, `customer_id`, `party_size`, `preferred_zone`, `position`, `status`, `join_at`, `promoted_to_reservation_id`, `created_at`) VALUES ('wl-nori-ash-2','tenant-nori-007','usr-diner-003',4,'zone-nori-ash-3',2,'waiting','2026-12-18 09:30:00',NULL,'2026-12-18 09:30:00');
INSERT INTO `waitlist_entries` (`id`, `org_id`, `customer_id`, `party_size`, `preferred_zone`, `position`, `status`, `join_at`, `promoted_to_reservation_id`, `created_at`) VALUES ('wl-ocho-coffee-lab-1','tenant-ocho-005','usr-diner-002',2,'zone-ocho-coffee-lab-2',1,'waiting','2026-12-18 09:30:00',NULL,'2026-12-18 09:30:00');
INSERT INTO `waitlist_entries` (`id`, `org_id`, `customer_id`, `party_size`, `preferred_zone`, `position`, `status`, `join_at`, `promoted_to_reservation_id`, `created_at`) VALUES ('wl-ocho-coffee-lab-2','tenant-ocho-005','usr-diner-003',4,'zone-ocho-coffee-lab-3',2,'waiting','2026-12-18 09:30:00',NULL,'2026-12-18 09:30:00');
INSERT INTO `waitlist_entries` (`id`, `org_id`, `customer_id`, `party_size`, `preferred_zone`, `position`, `status`, `join_at`, `promoted_to_reservation_id`, `created_at`) VALUES ('wl-saffron-courtyard-1','tenant-saffron-006','usr-diner-002',2,'zone-saffron-courtyard-2',1,'waiting','2026-12-18 09:30:00',NULL,'2026-12-18 09:30:00');
INSERT INTO `waitlist_entries` (`id`, `org_id`, `customer_id`, `party_size`, `preferred_zone`, `position`, `status`, `join_at`, `promoted_to_reservation_id`, `created_at`) VALUES ('wl-saffron-courtyard-2','tenant-saffron-006','usr-diner-003',4,'zone-saffron-courtyard-3',2,'waiting','2026-12-18 09:30:00',NULL,'2026-12-18 09:30:00');
INSERT INTO `waitlist_entries` (`id`, `org_id`, `customer_id`, `party_size`, `preferred_zone`, `position`, `status`, `join_at`, `promoted_to_reservation_id`, `created_at`) VALUES ('wl-tide-tamarind-1','tenant-tide-004','usr-diner-002',2,'zone-tide-tamarind-2',1,'waiting','2026-12-18 09:30:00',NULL,'2026-12-18 09:30:00');
INSERT INTO `waitlist_entries` (`id`, `org_id`, `customer_id`, `party_size`, `preferred_zone`, `position`, `status`, `join_at`, `promoted_to_reservation_id`, `created_at`) VALUES ('wl-tide-tamarind-2','tenant-tide-004','usr-diner-003',4,'zone-tide-tamarind-3',2,'waiting','2026-12-18 09:30:00',NULL,'2026-12-18 09:30:00');
/*!40000 ALTER TABLE `waitlist_entries` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

