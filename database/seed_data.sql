-- Complaint & Feedback Management System Test Seed Data
-- Run this script to seed standard data for local manual testing.
-- All passwords below are pre-hashed to the string: "password"

USE `complaint_db`;

-- Seed `users`
-- Passwords are encrypted standard bcrypt for: "password"
INSERT INTO `users` (`id`, `name`, `email`, `password_hash`, `role`, `is_active`, `created_at`) VALUES
(1, 'System Admin', 'admin@example.com', '$2b$12$9q6zIymmX97H9c.d5W70beB8fJp/t39PDrXUq1vYV/CjYd0/K1u/G', 'admin', 1, NOW()),
(2, 'Officer Jane', 'staff@example.com', '$2b$12$9q6zIymmX97H9c.d5W70beB8fJp/t39PDrXUq1vYV/CjYd0/K1u/G', 'staff', 1, NOW()),
(3, 'Officer John', 'officer@example.com', '$2b$12$9q6zIymmX97H9c.d5W70beB8fJp/t39PDrXUq1vYV/CjYd0/K1u/G', 'staff', 1, NOW()),
(4, 'Alice Citizen', 'citizen@example.com', '$2b$12$9q6zIymmX97H9c.d5W70beB8fJp/t39PDrXUq1vYV/CjYd0/K1u/G', 'citizen', 1, NOW()),
(5, 'Bob Citizen', 'bob@example.com', '$2b$12$9q6zIymmX97H9c.d5W70beB8fJp/t39PDrXUq1vYV/CjYd0/K1u/G', 'citizen', 1, NOW());

-- Seed `categories`
INSERT INTO `categories` (`id`, `name`, `description`, `created_at`) VALUES
(1, 'Sanitation & Sewage', 'Garbage collection, drainage issues, waste accumulation', NOW()),
(2, 'Water Services', 'Water supply cuts, pipeline leaks, dirty drinking water', NOW()),
(3, 'Roads & Traffic', 'Potholes, broken street lights, signal failures, heavy congestion', NOW()),
(4, 'Electrical Supply', 'Power outages, low voltage fluctuations, dangerous hanging wires', NOW()),
(5, 'Security & Nuisance', 'Noise pollution, illegal trespassing, public safety hazards', NOW()),
(6, 'General Feedback', 'General comments, praise, suggestions, or miscellaneous inquiries', NOW());

-- Seed `complaints`
INSERT INTO `complaints` (`id`, `title`, `description`, `category_id`, `status`, `citizen_id`, `assigned_to`, `created_at`, `updated_at`) VALUES
(1, 'Broken Water Pipeline on Main Boulevard', 'A high-pressure water pipe ruptured near Gate 4, wasting thousands of gallons of clean drinking water and flooding the road.', 2, 'assigned', 4, 2, DATE_SUB(NOW(), INTERVAL 3 DAY), DATE_SUB(NOW(), INTERVAL 2 DAY)),
(2, 'Streetlights Inoperative on Lane 3', 'The entire block of Lane 3 has been in complete darkness for over a week, posing a significant security risk for pedestrians.', 3, 'submitted', 4, NULL, DATE_SUB(NOW(), INTERVAL 1 DAY), DATE_SUB(NOW(), INTERVAL 1 DAY)),
(3, 'Illegal Garbage Dump Behind Sector B Market', 'A private contractor is dumping commercial toxic waste behind the public park. The smell is unbearable and attracting rodents.', 1, 'in_progress', 5, 3, DATE_SUB(NOW(), INTERVAL 4 DAY), DATE_SUB(NOW(), INTERVAL 1 DAY)),
(4, 'Constant Power Outages During Evening Hours', 'Every day between 7:00 PM and 9:00 PM, our sector faces unscheduled load-shedding, interrupting study and remote work.', 4, 'resolved', 5, 2, DATE_SUB(NOW(), INTERVAL 5 DAY), DATE_SUB(NOW(), INTERVAL 1 DAY));

-- Seed `status_logs`
INSERT INTO `status_logs` (`complaint_id`, `old_status`, `new_status`, `changed_by`, `changed_at`) VALUES
-- Complaint 1 log
(1, NULL, 'submitted', 4, DATE_SUB(NOW(), INTERVAL 3 DAY)),
(1, 'submitted', 'assigned', 1, DATE_SUB(NOW(), INTERVAL 2 DAY)),
-- Complaint 2 log
(2, NULL, 'submitted', 4, DATE_SUB(NOW(), INTERVAL 1 DAY)),
-- Complaint 3 log
(3, NULL, 'submitted', 5, DATE_SUB(NOW(), INTERVAL 4 DAY)),
(3, 'submitted', 'assigned', 1, DATE_SUB(NOW(), INTERVAL 3 DAY)),
(3, 'assigned', 'in_progress', 3, DATE_SUB(NOW(), INTERVAL 1 DAY)),
-- Complaint 4 log
(4, NULL, 'submitted', 5, DATE_SUB(NOW(), INTERVAL 5 DAY)),
(4, 'submitted', 'assigned', 1, DATE_SUB(NOW(), INTERVAL 4 DAY)),
(4, 'assigned', 'in_progress', 2, DATE_SUB(NOW(), INTERVAL 3 DAY)),
(4, 'in_progress', 'resolved', 2, DATE_SUB(NOW(), INTERVAL 1 DAY));

-- Seed `comments`
INSERT INTO `comments` (`complaint_id`, `user_id`, `message`, `created_at`) VALUES
(1, 4, 'Please resolve this urgently! The flooding is entering front driveways.', DATE_SUB(NOW(), INTERVAL 3 DAY)),
(1, 1, 'Assigned to Jane from public works. They are on their way to shut the main valve.', DATE_SUB(NOW(), INTERVAL 2 DAY)),
(3, 3, 'Dispatched a field inspector to take photos of the dumping truck license plates.', DATE_SUB(NOW(), INTERVAL 1 DAY)),
(4, 2, 'Main transformer fuse has been replaced. Load issues are successfully resolved.', DATE_SUB(NOW(), INTERVAL 1 DAY));
