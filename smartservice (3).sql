-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Apr 15, 2026 at 12:06 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `smartservice`
--

-- --------------------------------------------------------

--
-- Table structure for table `bookings`
--

CREATE TABLE `bookings` (
  `id` int(11) NOT NULL,
  `customer_id` int(11) NOT NULL,
  `provider_id` int(11) DEFAULT NULL,
  `delivery_manager_id` int(11) DEFAULT NULL,
  `booking_date` date DEFAULT NULL,
  `service_type` enum('Laundry','Shifting') NOT NULL,
  `pickup_address` text NOT NULL,
  `delivery_address` text DEFAULT NULL,
  `pickup_date` date NOT NULL,
  `pickup_time` time NOT NULL,
  `delivery_date` date DEFAULT NULL,
  `items_detail` text DEFAULT NULL,
  `extra_services` text DEFAULT NULL,
  `amount` decimal(10,2) NOT NULL,
  `payment_method` enum('Online','COD','Wallet') DEFAULT 'COD',
  `payment_status` enum('Pending','Paid','Refunded') DEFAULT 'Pending',
  `status` enum('New','Pickup Assigned','Picked Up','In Service','Out For Delivery','Delivered','Completed','Cancelled') DEFAULT 'New',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `transaction_id` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `bookings`
--

INSERT INTO `bookings` (`id`, `customer_id`, `provider_id`, `delivery_manager_id`, `booking_date`, `service_type`, `pickup_address`, `delivery_address`, `pickup_date`, `pickup_time`, `delivery_date`, `items_detail`, `extra_services`, `amount`, `payment_method`, `payment_status`, `status`, `created_at`, `transaction_id`) VALUES
(1, 1, NULL, NULL, '2026-03-12', 'Laundry', 'theni', 'N/A', '2026-03-28', '03:55:00', NULL, 'Clothes: 5', '6', 200.00, 'COD', 'Pending', 'New', '2026-03-05 03:02:08', NULL),
(2, 1, 1, NULL, '2026-03-12', 'Laundry', 'ooty', 'N/A', '2026-03-19', '06:07:00', NULL, 'Clothes: 5', NULL, 200.00, 'COD', 'Pending', 'Pickup Assigned', '2026-03-05 03:03:12', NULL),
(3, 1, 1, NULL, '2026-03-12', 'Laundry', '667', 'N/A', '2026-03-13', '09:00:00', NULL, 'Clothes: 10', NULL, 400.00, 'COD', 'Paid', 'Completed', '2026-03-05 03:18:55', NULL),
(4, 1, NULL, NULL, '2026-03-12', 'Shifting', 'theni', 'coimbatore', '2026-03-27', '08:00:00', NULL, 'House: 1BHK', 'Unpacking', 5700.00, 'COD', 'Paid', 'Pickup Assigned', '2026-03-05 07:39:10', NULL),
(5, 1, NULL, NULL, '2026-03-12', 'Laundry', 'theni', 'N/A', '2026-03-11', '11:14:00', NULL, 'Clothes: 5', '6', 200.00, 'COD', 'Pending', 'Out For Delivery', '2026-03-10 05:42:57', NULL),
(6, 3, 4, 4, NULL, 'Laundry', 'teni\r\n', 'N/A', '2026-03-17', '19:24:00', NULL, 'Clothes: 10', 'dry clean', 400.00, 'COD', 'Paid', 'Completed', '2026-03-17 07:54:25', NULL),
(7, 3, 4, 4, NULL, 'Shifting', 'theni', NULL, '2026-03-25', '16:36:00', NULL, 'House: 1BHK', 'None', 4500.00, 'COD', 'Paid', 'Completed', '2026-03-17 08:07:09', NULL),
(8, 3, 4, 4, NULL, 'Shifting', 'theni', 'coimbatore', '2026-03-19', '18:11:00', NULL, 'House: 2BHK', 'Packing', 9200.00, 'Online', 'Paid', 'Completed', '2026-03-17 09:42:00', 'CIB5HGK5TJR4'),
(9, 3, 4, 4, NULL, 'Shifting', 'theni', 'coimbatore', '2026-03-06', '07:04:00', NULL, 'House: 1BHK', 'Packing', 5700.00, 'Online', 'Paid', 'Completed', '2026-03-17 13:31:47', '22O3UGUUWJDV'),
(10, 3, NULL, NULL, NULL, 'Laundry', '2,3rd street', 'N/A', '2026-03-19', '10:05:00', NULL, 'Clothes: 5', 'dry clean', 200.00, 'COD', 'Paid', 'Completed', '2026-03-17 14:16:05', NULL),
(11, 3, 4, 4, NULL, 'Shifting', 'cubum', 'andipatti', '2026-03-17', '15:02:00', NULL, 'House: 3BHK', 'Packing', 13200.00, 'Online', 'Paid', 'Completed', '2026-03-17 17:08:24', 'C1XRU6RCUQXH'),
(12, 3, 4, 4, NULL, 'Laundry', 'hh', 'N/A', '2026-09-07', '10:05:00', NULL, 'Clothes: 5', NULL, 200.00, 'Online', 'Paid', 'Completed', '2026-03-17 17:31:37', '9F9W8ITXA311'),
(13, 3, 4, 4, NULL, 'Laundry', 'fghjkl', 'N/A', '2026-03-19', '07:08:00', NULL, 'Clothes: 5', 'vbnm', 200.00, 'COD', 'Pending', 'Completed', '2026-03-18 08:05:28', 'IPPM7JVHEPOT'),
(14, 1, NULL, NULL, NULL, 'Shifting', 'fghjk', 'fghjk', '2026-09-08', '05:06:00', NULL, 'House: 1BHK', 'Packing', 5700.00, 'COD', 'Pending', '', '2026-03-18 09:09:00', NULL),
(15, 3, NULL, NULL, NULL, 'Laundry', 'hjkl', 'N/A', '0009-08-07', '03:56:00', NULL, 'Clothes: 40', 'bhj', 1600.00, 'Online', 'Paid', '', '2026-03-18 10:19:40', 'O6VIF4J116JZ'),
(16, 3, 4, 4, NULL, 'Laundry', 'fghjkl', 'N/A', '2026-05-05', '10:00:00', NULL, 'Clothes: 15', 'fgh', 600.00, 'COD', 'Paid', 'Completed', '2026-03-18 10:25:16', NULL),
(17, 3, 4, 4, NULL, 'Laundry', '2,3rd street', 'N/A', '2026-03-21', '10:05:00', NULL, 'Clothes: 20', 'mild soap', 800.00, 'Online', 'Paid', 'Completed', '2026-03-20 06:35:57', 'CS79U3X4HOWU');

-- --------------------------------------------------------

--
-- Table structure for table `customer_registration`
--

CREATE TABLE `customer_registration` (
  `id` int(11) NOT NULL,
  `full_name` varchar(100) DEFAULT NULL,
  `mobile_number` varchar(15) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `password` varchar(100) DEFAULT NULL,
  `house_flat` varchar(50) DEFAULT NULL,
  `street_area` varchar(100) DEFAULT NULL,
  `city` varchar(50) DEFAULT NULL,
  `state` varchar(50) DEFAULT NULL,
  `pincode` varchar(10) DEFAULT NULL,
  `status` varchar(20) DEFAULT 'Active',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `profile_photo` varchar(255) DEFAULT 'default_user.png'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `customer_registration`
--

INSERT INTO `customer_registration` (`id`, `full_name`, `mobile_number`, `email`, `password`, `house_flat`, `street_area`, `city`, `state`, `pincode`, `status`, `created_at`, `profile_photo`) VALUES
(1, 'madhan', '09787689339', 'jaganathaa4@gmail.com', '1234', '2', 'east', 'Tirupattur', 'tamilnadu', '625512', 'Active', '2026-02-05 10:29:27', 'default_user.png'),
(2, 'Kumar', '09787689339', 'madh@gmail.com', '4321', '2', 'east', 'Tirupattur', 'tamilnadu', '625512', 'Active', '2026-03-05 06:43:36', 'default_user.png'),
(3, 'velu', '8765678767', 'velu1@gmail.com', '0000', '1', '2nd street', 'theni', 'tamilnadu', '625512', 'Active', '2026-03-17 07:48:15', 'default_user.png');

-- --------------------------------------------------------

--
-- Table structure for table `delivery_managers`
--

CREATE TABLE `delivery_managers` (
  `id` int(11) NOT NULL,
  `full_name` varchar(100) DEFAULT NULL,
  `mobile` varchar(15) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `password` varchar(255) DEFAULT NULL,
  `assigned_city` varchar(50) DEFAULT NULL,
  `assigned_area` varchar(50) DEFAULT NULL,
  `state` varchar(50) DEFAULT NULL,
  `pincode` varchar(10) DEFAULT NULL,
  `work_shift` varchar(20) DEFAULT NULL,
  `vehicle_type` varchar(20) DEFAULT NULL,
  `id_proof_type` varchar(50) DEFAULT NULL,
  `id_proof_file` varchar(255) DEFAULT NULL,
  `emergency_name` varchar(100) DEFAULT NULL,
  `emergency_mobile` varchar(15) DEFAULT NULL,
  `emergency_relation` varchar(50) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `status` enum('Pending','Approved','Rejected','Inactive') DEFAULT 'Pending'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `delivery_managers`
--

INSERT INTO `delivery_managers` (`id`, `full_name`, `mobile`, `email`, `password`, `assigned_city`, `assigned_area`, `state`, `pincode`, `work_shift`, `vehicle_type`, `id_proof_type`, `id_proof_file`, `emergency_name`, `emergency_mobile`, `emergency_relation`, `created_at`, `status`) VALUES
(3, 'dhanush', '9787689330', 'jaganathaa4@gmail.com', '65432', 'Tirupattur', 'chennai', 'tamilnadu', '625512', 'Morning', 'Bike', 'Aadhaar', 'passport size.jpg', 'JAGANATHAN.A', '09787689339', 'mother', '2026-02-10 14:01:48', 'Approved'),
(4, 'jeeva', '9823421234', 'jeeva3@gmail.com', '2222', 'salem', 'salem', '', '', 'Morning', 'Bike', 'Aadhaar', 'no_file.png', '', '', '', '2026-03-17 07:52:23', 'Approved');

-- --------------------------------------------------------

--
-- Table structure for table `notifications`
--

CREATE TABLE `notifications` (
  `id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `user_type` enum('Customer','Provider','Delivery') NOT NULL,
  `type` enum('Customer','Provider','Delivery','Booking','Payment','System') NOT NULL,
  `message` text NOT NULL,
  `is_read` tinyint(1) DEFAULT 0,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `notifications`
--

INSERT INTO `notifications` (`id`, `user_id`, `user_type`, `type`, `message`, `is_read`, `created_at`) VALUES
(1, 1, 'Delivery', 'Customer', 'New Pickup assigned for Booking #BK-105', 0, '2026-03-15 17:33:57'),
(2, 1, 'Delivery', 'Customer', 'Payment of ₹50 processed for Booking #BK-102', 0, '2026-03-15 17:33:57'),
(3, 5, 'Provider', 'Booking', 'New Order #BK-202 has been assigned to you.', 0, '2026-03-15 17:57:51'),
(4, 5, 'Provider', 'Delivery', 'Delivery Manager is arriving for Pickup of #BK-202.', 0, '2026-03-15 17:57:51'),
(5, 5, 'Provider', 'Customer', 'A customer left a 5-star review on your profile!', 0, '2026-03-15 17:57:51'),
(6, 0, '', 'System', 'New Customer \"Rahul Sharma\" has registered.', 0, '2026-03-15 19:08:52'),
(7, 0, '', 'Booking', 'New Booking Request #BK-99 received for AC Service.', 0, '2026-03-15 19:08:52'),
(8, 0, '', 'Payment', 'Payment of ₹1500 confirmed for Booking #BK-85.', 0, '2026-03-15 19:08:52'),
(9, 0, 'Customer', 'Payment', 'Payment of Pending received via COD for Booking #None', 0, '2026-03-17 08:14:22'),
(10, 0, 'Customer', 'Payment', 'Payment of Paid received via UPI for Booking #None', 0, '2026-03-17 08:14:29'),
(11, 0, 'Customer', 'Payment', 'Payment of Paid via UPI for #BK-8', 0, '2026-03-17 12:57:28'),
(12, 0, 'Customer', 'Payment', 'Payment of Paid via Card for #BK-9', 0, '2026-03-17 13:41:09'),
(13, 0, 'Customer', 'Payment', 'Payment of Pending via COD for #BK-11', 0, '2026-03-17 17:10:53'),
(14, 0, 'Customer', 'Payment', 'Payment of Paid via UPI for #BK-11', 0, '2026-03-17 17:11:05'),
(15, 0, 'Customer', 'Payment', 'Payment of Paid via UPI for #BK-12', 0, '2026-03-17 17:32:34'),
(23, 0, 'Customer', 'Payment', 'Payment of Paid via UPI for #BK-15', 0, '2026-03-18 12:05:02'),
(24, 0, '', 'Payment', 'New Payment of ₹1600.00 received for #BK-15', 0, '2026-03-18 12:05:02'),
(25, 0, 'Customer', 'Payment', 'Payment of Pending via COD for #BK-13', 0, '2026-03-18 12:05:15'),
(26, 0, '', 'Payment', 'New Payment of ₹200.00 received for #BK-13', 0, '2026-03-18 12:05:15'),
(27, 0, 'Customer', 'Payment', 'Payment of Paid via UPI for #BK-17', 0, '2026-03-20 06:37:40'),
(28, 0, '', 'Payment', 'New Payment of ₹800.00 received for #BK-17', 0, '2026-03-20 06:37:40');

-- --------------------------------------------------------

--
-- Table structure for table `reviews`
--

CREATE TABLE `reviews` (
  `id` int(11) NOT NULL,
  `booking_id` int(11) DEFAULT NULL,
  `customer_id` int(11) DEFAULT NULL,
  `rating` int(11) DEFAULT NULL,
  `comment` text DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `reviews`
--

INSERT INTO `reviews` (`id`, `booking_id`, `customer_id`, `rating`, `comment`, `created_at`) VALUES
(1, 7, 3, 4, 'good', '2026-03-17 09:28:48'),
(2, 8, 3, 5, 'very  good', '2026-03-17 13:00:00'),
(3, 9, 3, 3, 'normal', '2026-03-17 13:37:20'),
(4, 16, 3, 4, 'good', '2026-03-18 10:30:41'),
(5, 16, 3, 5, 'ok good', '2026-03-18 12:09:45');

-- --------------------------------------------------------

--
-- Table structure for table `service_providers`
--

CREATE TABLE `service_providers` (
  `id` int(11) NOT NULL,
  `business_name` varchar(255) NOT NULL,
  `owner_name` varchar(150) NOT NULL,
  `service_type` text DEFAULT NULL,
  `mobile` varchar(15) NOT NULL,
  `email` varchar(100) DEFAULT NULL,
  `password` varchar(255) NOT NULL,
  `address` text DEFAULT NULL,
  `city` varchar(100) DEFAULT NULL,
  `state` varchar(100) DEFAULT NULL,
  `pincode` varchar(10) DEFAULT NULL,
  `coverage_area` varchar(100) DEFAULT NULL,
  `id_proof_type` enum('Aadhaar Card','PAN Card','GST Certificate') DEFAULT 'Aadhaar Card',
  `reg_number` varchar(100) DEFAULT NULL,
  `id_proof_file` varchar(255) DEFAULT NULL,
  `license_file` varchar(255) DEFAULT NULL,
  `available_services` text DEFAULT NULL,
  `operating_hours` varchar(100) DEFAULT NULL,
  `max_orders_day` int(11) DEFAULT 0,
  `staff_count` int(11) DEFAULT 0,
  `vehicles_available` varchar(255) DEFAULT NULL,
  `billing_name` varchar(255) DEFAULT NULL,
  `payment_modes` text DEFAULT NULL,
  `bank_account_no` varchar(50) DEFAULT NULL,
  `ifsc_code` varchar(20) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `status` enum('Pending','Approved','Rejected','Inactive') DEFAULT 'Pending'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `service_providers`
--

INSERT INTO `service_providers` (`id`, `business_name`, `owner_name`, `service_type`, `mobile`, `email`, `password`, `address`, `city`, `state`, `pincode`, `coverage_area`, `id_proof_type`, `reg_number`, `id_proof_file`, `license_file`, `available_services`, `operating_hours`, `max_orders_day`, `staff_count`, `vehicles_available`, `billing_name`, `payment_modes`, `bank_account_no`, `ifsc_code`, `created_at`, `status`) VALUES
(1, 'mj smart', 'jega', 'Laundry', '09787689339', 'jaganathaa4@gmail.com', '12345', 'no 2e', 'Tirupattur', 'tamilnadu', '625512', '25km', 'Aadhaar Card', '345678', 'uploads\\WhatsApp Image 2024-08-15 at 08.34.48_348f90e6.jpg', 'uploads\\pan.pdf', 'Wash', '', 5, 5, 'bike', 'nnn', 'Cash', 'nmmma', '6789', '2026-02-09 17:10:03', 'Approved'),
(3, 'Madhan', 'Madhan', '', '998765439', 'madh4@gmail.com', '8765', 'theni', 'Tirupattur', 'tamilnadu', '625512', '25km', 'Aadhaar Card', '345678', '', '', '', '', 5, 5, 'bike', 'nnn', '', 'nmmma', '6789', '2026-03-05 08:07:32', 'Rejected'),
(4, 'anbulaundry', 'anbu', 'Laundry, Packers', '9876787675', 'anbu2@gmail.com', '1111', '2,3rd street', 'dindugul', 'tamilnadu', '625551', '10km', 'PAN Card', '345678', 'uploads\\pan.pdf', 'uploads\\WhatsApp Image 2024-08-15 at 08.34.48_348f90e6.jpg', 'Wash', '9am-9pm', 5, 5, 'yes', 'anbu', 'Cash, UPI, Card', '098765432111111', '6543', '2026-03-17 07:50:55', 'Approved'),
(6, 'laundry', 'kavin', 'Packers', '998765674', 'kavin4@gmail.com', '5432', 'bharathiar', 'coimbatore', 'tamilnadu', '625551', '10km', 'PAN Card', '345678', 'uploads\\WhatsApp Image 2024-08-15 at 08.34.48_348f90e6.jpg', 'uploads\\pan.pdf', 'Wash, Dry Clean', '9am-9pm', 5, 5, 'yes', 'anbu', 'Cash', '2345678', '6543', '2026-03-20 08:57:18', 'Pending');

-- --------------------------------------------------------

--
-- Table structure for table `system_settings`
--

CREATE TABLE `system_settings` (
  `id` int(11) NOT NULL,
  `setting_key` varchar(50) NOT NULL,
  `setting_value` text NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `system_settings`
--

INSERT INTO `system_settings` (`id`, `setting_key`, `setting_value`) VALUES
(1, 'delivery_charge', '50'),
(2, 'admin_commission', '20'),
(3, 'website_name', 'SmartService Pro'),
(4, 'contact_email', 'support@smartservice.com'),
(5, 'service_types', 'Laundry,Shifting');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `bookings`
--
ALTER TABLE `bookings`
  ADD PRIMARY KEY (`id`),
  ADD KEY `customer_id` (`customer_id`);

--
-- Indexes for table `customer_registration`
--
ALTER TABLE `customer_registration`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `delivery_managers`
--
ALTER TABLE `delivery_managers`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `notifications`
--
ALTER TABLE `notifications`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `reviews`
--
ALTER TABLE `reviews`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `service_providers`
--
ALTER TABLE `service_providers`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `mobile` (`mobile`);

--
-- Indexes for table `system_settings`
--
ALTER TABLE `system_settings`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `setting_key` (`setting_key`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `bookings`
--
ALTER TABLE `bookings`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=18;

--
-- AUTO_INCREMENT for table `customer_registration`
--
ALTER TABLE `customer_registration`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT for table `delivery_managers`
--
ALTER TABLE `delivery_managers`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT for table `notifications`
--
ALTER TABLE `notifications`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=29;

--
-- AUTO_INCREMENT for table `reviews`
--
ALTER TABLE `reviews`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT for table `service_providers`
--
ALTER TABLE `service_providers`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT for table `system_settings`
--
ALTER TABLE `system_settings`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `bookings`
--
ALTER TABLE `bookings`
  ADD CONSTRAINT `bookings_ibfk_1` FOREIGN KEY (`customer_id`) REFERENCES `customer_registration` (`id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
