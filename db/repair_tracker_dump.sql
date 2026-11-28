-- MySQL dump 10.13  Distrib 8.4.9, for Win64 (x86_64)
--
-- Host: localhost    Database: repair_tracker
-- ------------------------------------------------------
-- Server version	8.4.9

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

--
-- Current Database: `repair_tracker`
--

/*!40000 DROP DATABASE IF EXISTS `repair_tracker`*/;

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `repair_tracker` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `repair_tracker`;

--
-- Table structure for table `appliance`
--

DROP TABLE IF EXISTS `appliance`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `appliance` (
  `id` int NOT NULL AUTO_INCREMENT,
  `client_id` int NOT NULL,
  `appliance_type_id` int NOT NULL,
  `brand` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `model` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `serial_number` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `warranty_end` date DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `serial_number` (`serial_number`),
  KEY `fk_appliance_type` (`appliance_type_id`),
  KEY `idx_appliance_client` (`client_id`),
  CONSTRAINT `fk_appliance_client` FOREIGN KEY (`client_id`) REFERENCES `client` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_appliance_type` FOREIGN KEY (`appliance_type_id`) REFERENCES `appliance_type` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `appliance`
--

LOCK TABLES `appliance` WRITE;
/*!40000 ALTER TABLE `appliance` DISABLE KEYS */;
INSERT INTO `appliance` VALUES (1,1,1,'LG','GC-B509','LX1111','2025-05-01'),(2,2,2,'Bosch','WHA200','BX2222','2024-10-01'),(3,3,4,'Samsung','UE-50','SH3333',NULL),(4,1,3,'Gorenje','EC51','GR4444','2026-01-01');
/*!40000 ALTER TABLE `appliance` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `appliance_type`
--

DROP TABLE IF EXISTS `appliance_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `appliance_type` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `appliance_type`
--

LOCK TABLES `appliance_type` WRITE;
/*!40000 ALTER TABLE `appliance_type` DISABLE KEYS */;
INSERT INTO `appliance_type` VALUES (2,'╨б╤В╨╕╤А╨░╨╗╤М╨╜╨░╤П ╨╝╨░╤И╨╕╨╜╨░'),(4,'╨в╨╡╨╗╨╡╨▓╨╕╨╖╨╛╤А'),(1,'╨е╨╛╨╗╨╛╨┤╨╕╨╗╤М╨╜╨╕╨║'),(3,'╨Я╨╗╨╕╤В╨░'),(5,'╨Я╨╛╤Б╤Г╨┤╨╛╨╝╨╛╨╡╤З╨╜╨░╤П ╨╝╨░╤И╨╕╨╜╨░');
/*!40000 ALTER TABLE `appliance_type` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `client`
--

DROP TABLE IF EXISTS `client`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `client` (
  `id` int NOT NULL AUTO_INCREMENT,
  `last_name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `first_name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `middle_name` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `phone` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `email` varchar(128) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `address` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `client`
--

LOCK TABLES `client` WRITE;
/*!40000 ALTER TABLE `client` DISABLE KEYS */;
INSERT INTO `client` VALUES (1,'╨Ш╨▓╨░╨╜╨╛╨▓','╨Ш╨▓╨░╨╜','╨Ш╨▓╨░╨╜╨╛╨▓╨╕╤З','+7 (900) 111-22-33','ivanov@example.ru','╨│. ╨Ь╨╛╤Б╨║╨▓╨░, ╤Г╨╗. ╨Ы╨╡╨╜╨╕╨╜╨░, ╨┤. 1, ╨║╨▓. 5'),(2,'╨Я╨╡╤В╤А╨╛╨▓╨░','╨Ю╨╗╤М╨│╨░','╨б╨╡╤А╨│╨╡╨╡╨▓╨╜╨░','+7 (901) 222-33-44','petrova@example.ru','╨│. ╨Ь╨╛╤Б╨║╨▓╨░, ╤Г╨╗. ╨У╨░╨│╨░╤А╨╕╨╜╨░, ╨┤. 10, ╨║╨▓. 2'),(3,'╨б╨╕╨┤╨╛╤А╨╛╨▓','╨Я╨░╨▓╨╡╨╗','╨Р╨╜╨┤╤А╨╡╨╡╨▓╨╕╤З','+7 (902) 333-44-55','sidorov@example.ru','╨│. ╨Ь╨╛╤Б╨║╨▓╨░, ╤Г╨╗. ╨ж╨╡╨╜╤В╤А╨░╨╗╤М╨╜╨░╤П, ╨┤. 3, ╨║╨▓. 18');
/*!40000 ALTER TABLE `client` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `master`
--

DROP TABLE IF EXISTS `master`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `master` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `specialization` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`),
  CONSTRAINT `fk_master_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `master`
--

LOCK TABLES `master` WRITE;
/*!40000 ALTER TABLE `master` DISABLE KEYS */;
INSERT INTO `master` VALUES (1,3,'╨е╨╛╨╗╨╛╨┤╨╕╨╗╤М╨╜╨░╤П ╤В╨╡╤Е╨╜╨╕╨║╨░, ╤Б╤В╨╕╤А╨░╨╗╤М╨╜╤Л╨╡ ╨╝╨░╤И╨╕╨╜╤Л');
/*!40000 ALTER TABLE `master` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `request`
--

DROP TABLE IF EXISTS `request`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `request` (
  `id` int NOT NULL AUTO_INCREMENT,
  `client_id` int NOT NULL,
  `appliance_id` int NOT NULL,
  `status_id` int NOT NULL,
  `master_id` int DEFAULT NULL,
  `created_at` datetime NOT NULL,
  `planned_start` datetime DEFAULT NULL,
  `start_repair` datetime DEFAULT NULL,
  `finish_repair` datetime DEFAULT NULL,
  `description` text COLLATE utf8mb4_unicode_ci,
  PRIMARY KEY (`id`),
  KEY `fk_request_client` (`client_id`),
  KEY `fk_request_appliance` (`appliance_id`),
  KEY `fk_request_status` (`status_id`),
  KEY `idx_request_dates` (`created_at`,`status_id`),
  KEY `idx_request_master` (`master_id`),
  CONSTRAINT `fk_request_appliance` FOREIGN KEY (`appliance_id`) REFERENCES `appliance` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_request_client` FOREIGN KEY (`client_id`) REFERENCES `client` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_request_master` FOREIGN KEY (`master_id`) REFERENCES `master` (`id`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_request_status` FOREIGN KEY (`status_id`) REFERENCES `request_status` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `request`
--

LOCK TABLES `request` WRITE;
/*!40000 ALTER TABLE `request` DISABLE KEYS */;
INSERT INTO `request` VALUES (1,1,1,3,1,'2026-11-15 04:56:22',NULL,'2026-11-16 04:56:22','2026-11-17 04:56:22','╨е╨╛╨╗╨╛╨┤╨╕╨╗╤М╨╜╨╕╨║ ╨╜╨╡ ╨╝╨╛╤А╨╛╨╖╨╕╤В.'),(2,2,2,3,1,'2026-11-19 04:56:22',NULL,'2026-11-20 04:56:22','2026-11-21 04:56:22','╨и╤Г╨╝ ╨┐╤А╨╕ ╨╛╤В╨╢╨╕╨╝╨╡.'),(3,3,3,2,1,'2026-11-24 04:56:22',NULL,'2026-11-25 04:56:22',NULL,'╨Э╨╡ ╨│╨╛╤А╨╕╤В ╤Н╨║╤А╨░╨╜.'),(4,1,4,1,NULL,'2026-11-26 23:56:22',NULL,NULL,NULL,'╨Я╨╗╨╕╤В╨░ ╨╜╨╡ ╨▓╨║╨╗╤О╤З╨░╨╡╤В╤Б╤П.'),(5,3,3,4,NULL,'2026-11-07 04:56:22',NULL,NULL,NULL,'╨Я╨╡╤А╨╡╨┤╤Г╨╝╨░╨╗ ╤А╨╡╨╝╨╛╨╜╤В╨╕╤А╨╛╨▓╨░╤В╤М.');
/*!40000 ALTER TABLE `request` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `request_service`
--

DROP TABLE IF EXISTS `request_service`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `request_service` (
  `id` int NOT NULL AUTO_INCREMENT,
  `request_id` int NOT NULL,
  `service_id` int NOT NULL,
  `quantity` int NOT NULL,
  `unit_price` decimal(10,2) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `fk_rs_request` (`request_id`),
  KEY `fk_rs_service` (`service_id`),
  CONSTRAINT `fk_rs_request` FOREIGN KEY (`request_id`) REFERENCES `request` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_rs_service` FOREIGN KEY (`service_id`) REFERENCES `service` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `chk_rs_quantity` CHECK ((`quantity` > 0))
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `request_service`
--

LOCK TABLES `request_service` WRITE;
/*!40000 ALTER TABLE `request_service` DISABLE KEYS */;
INSERT INTO `request_service` VALUES (1,1,1,1,4500.00),(2,1,2,1,2500.00),(3,1,5,1,500.00),(4,2,4,1,3800.00),(5,2,5,1,500.00),(6,3,5,1,500.00);
/*!40000 ALTER TABLE `request_service` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `request_status`
--

DROP TABLE IF EXISTS `request_status`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `request_status` (
  `id` int NOT NULL AUTO_INCREMENT,
  `cache_code` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `cache_code` (`cache_code`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `request_status`
--

LOCK TABLES `request_status` WRITE;
/*!40000 ALTER TABLE `request_status` DISABLE KEYS */;
INSERT INTO `request_status` VALUES (1,'NEW','╨Э╨╛╨▓╨░╤П'),(2,'WORK','╨Т ╤А╨░╨▒╨╛╤В╨╡'),(3,'DONE','╨Т╤Л╨┐╨╛╨╗╨╜╨╡╨╜╨░'),(4,'CANCELLED','╨Ю╤В╨╝╨╡╨╜╨╡╨╜╨░');
/*!40000 ALTER TABLE `request_status` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `role`
--

DROP TABLE IF EXISTS `role`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `role` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `role`
--

LOCK TABLES `role` WRITE;
/*!40000 ALTER TABLE `role` DISABLE KEYS */;
INSERT INTO `role` VALUES (1,'╨Р╨┤╨╝╨╕╨╜╨╕╤Б╤В╤А╨░╤В╨╛╤А'),(2,'╨Ф╨╕╤Б╨┐╨╡╤В╤З╨╡╤А'),(4,'╨Ь╨╡╨╜╨╡╨┤╨╢╨╡╤А'),(3,'╨Ь╨░╤Б╤В╨╡╤А');
/*!40000 ALTER TABLE `role` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `service`
--

DROP TABLE IF EXISTS `service`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `service` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `price` decimal(10,2) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`),
  CONSTRAINT `chk_service_price` CHECK ((`price` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `service`
--

LOCK TABLES `service` WRITE;
/*!40000 ALTER TABLE `service` DISABLE KEYS */;
INSERT INTO `service` VALUES (1,'╨Ч╨░╨╝╨╡╨╜╨░ ╨║╨╛╨╝╨┐╤А╨╡╤Б╤Б╨╛╤А╨░',4500.00),(2,'╨Ч╨░╨┐╤А╨░╨▓╨║╨░ ╤Д╤А╨╡╨╛╨╜╨░',2500.00),(3,'╨а╨╡╨╝╨╛╨╜╤В ╤Н╨╗╨╡╨║╤В╤А╨╛╨╜╨╜╨╛╨│╨╛ ╨╝╨╛╨┤╤Г╨╗╤П',3200.00),(4,'╨Ч╨░╨╝╨╡╨╜╨░ ╨┐╨╛╨┤╤И╨╕╨┐╨╜╨╕╨║╨░',3800.00),(5,'╨Ф╨╕╨░╨│╨╜╨╛╤Б╤В╨╕╨║╨░',500.00),(6,'╨Ч╨░╨╝╨╡╨╜╨░ ╨┐╨╛╨┤╤Б╨▓╨╡╤В╨║╨╕',2000.00);
/*!40000 ALTER TABLE `service` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `user`
--

DROP TABLE IF EXISTS `user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `user` (
  `id` int NOT NULL AUTO_INCREMENT,
  `login` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `password_hash` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `full_name` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `role_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `login` (`login`),
  KEY `fk_user_role` (`role_id`),
  CONSTRAINT `fk_user_role` FOREIGN KEY (`role_id`) REFERENCES `role` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `user`
--

LOCK TABLES `user` WRITE;
/*!40000 ALTER TABLE `user` DISABLE KEYS */;
INSERT INTO `user` VALUES (1,'admin','$2b$12$demo_admin','╨Р╨┤╨╝╨╕╨╜╨╛╨▓ ╨Р╨┤╨╝╨╕╨╜ ╨Р╨┤╨╝╨╕╨╜╨╛╨▓╨╕╤З',1),(2,'dispatcher','$2b$12$demo_dispatcher','╨Ф╨╕╤Б╨┐╨╡╤В╤З╨╡╤А╨╛╨▓╨░ ╨Ф╨░╤А╤М╤П ╨Ф╨╕╤Б╨┐╨╡╤В╤З╨╡╤А╨╛╨▓╨╜╨░',2),(3,'master1','$2b$12$demo_master','╨Ь╨░╤Б╤В╨╡╤А╨╛╨▓ ╨Ь╨░╨║╤Б╨╕╨╝ ╨Ь╨░╤Б╤В╨╡╤А╨╛╨▓╨╕╤З',3),(4,'manager','$2b$12$demo_manager','╨Ь╨╡╨╜╨╡╨┤╨╢╨╡╤А╨╛╨▓╨░ ╨Ь╨░╤А╨╕╤П ╨Ь╨╡╨╜╨╡╨┤╨╢╨╡╤А╨╛╨▓╨╜╨░',4);
/*!40000 ALTER TABLE `user` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-11-27  4:56:35
