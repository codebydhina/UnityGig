CREATE DATABASE IF NOT EXISTS unitygig CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE unitygig;

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  email VARCHAR(160) NOT NULL UNIQUE,
  phone VARCHAR(25),
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('customer','worker','admin') NOT NULL DEFAULT 'customer',
  skills VARCHAR(500),
  completed_jobs INT NOT NULL DEFAULT 0,
  is_available TINYINT(1) NOT NULL DEFAULT 1,
  active TINYINT(1) NOT NULL DEFAULT 1,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_users_worker_fairness(role, active, is_available, completed_jobs)
);

CREATE TABLE IF NOT EXISTS services (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  description VARCHAR(500),
  price DECIMAL(10,2) NOT NULL DEFAULT 0,
  active TINYINT(1) NOT NULL DEFAULT 1,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_service_name(name)
);

CREATE TABLE IF NOT EXISTS bookings (
  id INT AUTO_INCREMENT PRIMARY KEY,
  customer_id INT NOT NULL,
  service_id INT NOT NULL,
  worker_id INT NULL,
  service_date DATE NOT NULL,
  time_slot VARCHAR(60) NOT NULL,
  address VARCHAR(500) NOT NULL,
  notes TEXT,
  price DECIMAL(10,2) NOT NULL,
  status ENUM('Pending','Accepted','Completed','Cancelled') NOT NULL DEFAULT 'Pending',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_booking_customer FOREIGN KEY(customer_id) REFERENCES users(id),
  CONSTRAINT fk_booking_service FOREIGN KEY(service_id) REFERENCES services(id),
  CONSTRAINT fk_booking_worker FOREIGN KEY(worker_id) REFERENCES users(id),
  INDEX idx_booking_worker_status(worker_id,status),
  INDEX idx_booking_status(status)
);

CREATE TABLE IF NOT EXISTS allocations (
  id INT AUTO_INCREMENT PRIMARY KEY,
  booking_id INT NOT NULL UNIQUE,
  worker_id INT NOT NULL,
  allocated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_allocation_booking FOREIGN KEY(booking_id) REFERENCES bookings(id),
  CONSTRAINT fk_allocation_worker FOREIGN KEY(worker_id) REFERENCES users(id)
);

INSERT INTO services(name,description,price) VALUES
('Home Cleaning','Reliable cleaning for your home',499.00),
('Plumbing','Tap, pipe and basic plumbing support',299.00),
('Electrical Work','Basic electrical assistance',399.00),
('Gardening','Garden care and maintenance',349.00),
('Painting','Small painting and touch-up jobs',799.00),
('Household Help','Everyday household assistance',399.00)
ON DUPLICATE KEY UPDATE name=VALUES(name);
