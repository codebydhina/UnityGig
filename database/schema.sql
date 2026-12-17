-- UnityGig Cooperative Gig Services Platform
-- MySQL 8.0 Database Schema

CREATE DATABASE IF NOT EXISTS unitygig_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE unitygig_db;

SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS vote_responses;
DROP TABLE IF EXISTS vote_options;
DROP TABLE IF EXISTS cooperative_votes;
DROP TABLE IF EXISTS notifications;
DROP TABLE IF EXISTS complaints;
DROP TABLE IF EXISTS worker_training;
DROP TABLE IF EXISTS training_courses;
DROP TABLE IF EXISTS pool_members;
DROP TABLE IF EXISTS community_pools;
DROP TABLE IF EXISTS worker_earnings;
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS booking_status_history;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS worker_skills;
DROP TABLE IF EXISTS services;
DROP TABLE IF EXISTS workers;
DROP TABLE IF EXISTS platform_settings;
DROP TABLE IF EXISTS users;

SET FOREIGN_KEY_CHECKS = 1;

-- 1. Users
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(160) NOT NULL UNIQUE,
    phone VARCHAR(25) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('customer', 'worker', 'admin') NOT NULL DEFAULT 'customer',
    address VARCHAR(255) DEFAULT NULL,
    city VARCHAR(100) DEFAULT 'Bengaluru',
    latitude DECIMAL(10, 7) DEFAULT 12.9716000,
    longitude DECIMAL(10, 7) DEFAULT 77.5946000,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_users_role (role),
    INDEX idx_users_city (city)
) ENGINE=InnoDB;

-- Platform settings (for configurable commission %, etc.)
CREATE TABLE platform_settings (
    setting_key VARCHAR(80) PRIMARY KEY,
    setting_value VARCHAR(255) NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 2. Workers
CREATE TABLE workers (
    worker_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    bio TEXT,
    experience_years INT NOT NULL DEFAULT 0,
    service_categories VARCHAR(255) NOT NULL,
    service_location VARCHAR(150) NOT NULL,
    availability_status ENUM('available', 'busy', 'offline') NOT NULL DEFAULT 'available',
    verification_status ENUM('pending', 'verified', 'rejected') NOT NULL DEFAULT 'pending',
    profile_photo VARCHAR(255) DEFAULT NULL,
    verification_document VARCHAR(255) DEFAULT NULL,
    hourly_rate DECIMAL(10, 2) NOT NULL DEFAULT 350.00,
    rating_avg DECIMAL(3, 2) NOT NULL DEFAULT 0.00,
    total_reviews INT NOT NULL DEFAULT 0,
    completed_jobs INT NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_workers_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_workers_verification (verification_status),
    INDEX idx_workers_availability (availability_status),
    INDEX idx_workers_location (service_location)
) ENGINE=InnoDB;

-- 3. Services
CREATE TABLE services (
    service_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(140) NOT NULL,
    category ENUM(
        'Plumbing',
        'Electrical Services',
        'Home Cleaning',
        'Gardening',
        'Painting',
        'Carpentry',
        'Appliance Repair',
        'Household Maintenance'
    ) NOT NULL,
    description TEXT NOT NULL,
    base_price DECIMAL(10, 2) NOT NULL,
    estimated_duration_mins INT NOT NULL DEFAULT 60,
    image_url VARCHAR(255) DEFAULT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_services_category (category),
    INDEX idx_services_active (is_active)
) ENGINE=InnoDB;

-- 4. Worker Skills
CREATE TABLE worker_skills (
    skill_id INT AUTO_INCREMENT PRIMARY KEY,
    worker_id INT NOT NULL,
    skill_name VARCHAR(100) NOT NULL,
    proficiency_level ENUM('beginner', 'intermediate', 'expert') NOT NULL DEFAULT 'intermediate',
    years_experience INT NOT NULL DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_skills_worker FOREIGN KEY (worker_id) REFERENCES workers(worker_id) ON DELETE CASCADE,
    UNIQUE KEY uq_worker_skill (worker_id, skill_name),
    INDEX idx_skill_name (skill_name)
) ENGINE=InnoDB;

-- 10. Community Pools (defined before bookings so bookings can reference pool_id)
CREATE TABLE community_pools (
    pool_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(160) NOT NULL,
    service_id INT NOT NULL,
    category VARCHAR(80) NOT NULL,
    locality VARCHAR(150) NOT NULL,
    city VARCHAR(100) NOT NULL DEFAULT 'Bengaluru',
    latitude DECIMAL(10, 7) DEFAULT 12.9716000,
    longitude DECIMAL(10, 7) DEFAULT 77.5946000,
    target_date DATE NOT NULL,
    min_participants INT NOT NULL DEFAULT 3,
    max_participants INT NOT NULL DEFAULT 6,
    current_participants INT NOT NULL DEFAULT 1,
    base_total_cost DECIMAL(10, 2) NOT NULL,
    estimated_shared_cost DECIMAL(10, 2) NOT NULL,
    status ENUM('open', 'finalized', 'in_progress', 'completed', 'cancelled') NOT NULL DEFAULT 'open',
    created_by INT NOT NULL,
    assigned_worker_id INT DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_pools_service FOREIGN KEY (service_id) REFERENCES services(service_id),
    CONSTRAINT fk_pools_creator FOREIGN KEY (created_by) REFERENCES users(user_id),
    CONSTRAINT fk_pools_worker FOREIGN KEY (assigned_worker_id) REFERENCES workers(worker_id) ON DELETE SET NULL,
    INDEX idx_pools_status (status),
    INDEX idx_pools_locality (locality)
) ENGINE=InnoDB;

-- 5. Bookings
CREATE TABLE bookings (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    worker_id INT NOT NULL,
    service_id INT NOT NULL,
    booking_date DATE NOT NULL,
    booking_time TIME NOT NULL,
    service_address VARCHAR(255) NOT NULL,
    latitude DECIMAL(10, 7) DEFAULT 12.9716000,
    longitude DECIMAL(10, 7) DEFAULT 77.5946000,
    requirements TEXT,
    estimated_amount DECIMAL(10, 2) NOT NULL,
    final_amount DECIMAL(10, 2) DEFAULT NULL,
    status ENUM('Pending', 'Accepted', 'Rejected', 'In Progress', 'Completed', 'Cancelled') NOT NULL DEFAULT 'Pending',
    pool_id INT DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_bookings_customer FOREIGN KEY (customer_id) REFERENCES users(user_id),
    CONSTRAINT fk_bookings_worker FOREIGN KEY (worker_id) REFERENCES workers(worker_id),
    CONSTRAINT fk_bookings_service FOREIGN KEY (service_id) REFERENCES services(service_id),
    CONSTRAINT fk_bookings_pool FOREIGN KEY (pool_id) REFERENCES community_pools(pool_id) ON DELETE SET NULL,
    INDEX idx_bookings_customer (customer_id),
    INDEX idx_bookings_worker (worker_id),
    INDEX idx_bookings_status (status),
    INDEX idx_bookings_date (booking_date)
) ENGINE=InnoDB;

-- 6. Booking Status History
CREATE TABLE booking_status_history (
    history_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL,
    old_status VARCHAR(40) DEFAULT NULL,
    new_status VARCHAR(40) NOT NULL,
    changed_by INT NOT NULL,
    notes VARCHAR(255) DEFAULT NULL,
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_history_booking FOREIGN KEY (booking_id) REFERENCES bookings(booking_id) ON DELETE CASCADE,
    CONSTRAINT fk_history_user FOREIGN KEY (changed_by) REFERENCES users(user_id),
    INDEX idx_history_booking (booking_id)
) ENGINE=InnoDB;

-- 7. Reviews
CREATE TABLE reviews (
    review_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL UNIQUE,
    customer_id INT NOT NULL,
    worker_id INT NOT NULL,
    rating TINYINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_reviews_booking FOREIGN KEY (booking_id) REFERENCES bookings(booking_id) ON DELETE CASCADE,
    CONSTRAINT fk_reviews_customer FOREIGN KEY (customer_id) REFERENCES users(user_id),
    CONSTRAINT fk_reviews_worker FOREIGN KEY (worker_id) REFERENCES workers(worker_id),
    INDEX idx_reviews_worker (worker_id)
) ENGINE=InnoDB;

-- 8. Payments
CREATE TABLE payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL UNIQUE,
    customer_id INT NOT NULL,
    worker_id INT NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    platform_fee DECIMAL(10, 2) NOT NULL,
    worker_net_amount DECIMAL(10, 2) NOT NULL,
    commission_rate DECIMAL(5, 2) NOT NULL DEFAULT 5.00,
    payment_method VARCHAR(50) NOT NULL DEFAULT 'UPI Sandbox',
    transaction_ref VARCHAR(100) NOT NULL UNIQUE,
    payment_status ENUM('pending', 'completed', 'failed', 'refunded') NOT NULL DEFAULT 'pending',
    paid_at TIMESTAMP NULL DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_payments_booking FOREIGN KEY (booking_id) REFERENCES bookings(booking_id),
    CONSTRAINT fk_payments_customer FOREIGN KEY (customer_id) REFERENCES users(user_id),
    CONSTRAINT fk_payments_worker FOREIGN KEY (worker_id) REFERENCES workers(worker_id),
    INDEX idx_payments_status (payment_status)
) ENGINE=InnoDB;

-- 9. Worker Earnings
CREATE TABLE worker_earnings (
    earning_id INT AUTO_INCREMENT PRIMARY KEY,
    worker_id INT NOT NULL,
    payment_id INT NOT NULL UNIQUE,
    booking_id INT NOT NULL,
    gross_amount DECIMAL(10, 2) NOT NULL,
    platform_fee DECIMAL(10, 2) NOT NULL,
    net_amount DECIMAL(10, 2) NOT NULL,
    payout_status ENUM('pending', 'processed', 'paid') NOT NULL DEFAULT 'paid',
    earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_earnings_worker FOREIGN KEY (worker_id) REFERENCES workers(worker_id),
    CONSTRAINT fk_earnings_payment FOREIGN KEY (payment_id) REFERENCES payments(payment_id),
    CONSTRAINT fk_earnings_booking FOREIGN KEY (booking_id) REFERENCES bookings(booking_id),
    INDEX idx_earnings_worker (worker_id),
    INDEX idx_earnings_date (earned_at)
) ENGINE=InnoDB;

-- 11. Pool Members
CREATE TABLE pool_members (
    member_id INT AUTO_INCREMENT PRIMARY KEY,
    pool_id INT NOT NULL,
    customer_id INT NOT NULL,
    address VARCHAR(255) NOT NULL,
    notes VARCHAR(255) DEFAULT NULL,
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pool_members_pool FOREIGN KEY (pool_id) REFERENCES community_pools(pool_id) ON DELETE CASCADE,
    CONSTRAINT fk_pool_members_customer FOREIGN KEY (customer_id) REFERENCES users(user_id),
    UNIQUE KEY uq_pool_customer (pool_id, customer_id)
) ENGINE=InnoDB;

-- 12. Training Courses (SkillUp)
CREATE TABLE training_courses (
    course_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(160) NOT NULL,
    category VARCHAR(80) NOT NULL,
    description TEXT NOT NULL,
    duration_hours DECIMAL(4, 1) NOT NULL DEFAULT 2.0,
    level ENUM('Beginner', 'Intermediate', 'Advanced') NOT NULL DEFAULT 'Beginner',
    badge_name VARCHAR(100) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_courses_category (category)
) ENGINE=InnoDB;

-- 13. Worker Training
CREATE TABLE worker_training (
    enrollment_id INT AUTO_INCREMENT PRIMARY KEY,
    worker_id INT NOT NULL,
    course_id INT NOT NULL,
    progress_pct INT NOT NULL DEFAULT 0,
    status ENUM('enrolled', 'in_progress', 'completed') NOT NULL DEFAULT 'enrolled',
    certificate_code VARCHAR(80) DEFAULT NULL,
    enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP NULL DEFAULT NULL,
    CONSTRAINT fk_wt_worker FOREIGN KEY (worker_id) REFERENCES workers(worker_id) ON DELETE CASCADE,
    CONSTRAINT fk_wt_course FOREIGN KEY (course_id) REFERENCES training_courses(course_id) ON DELETE CASCADE,
    UNIQUE KEY uq_worker_course (worker_id, course_id)
) ENGINE=InnoDB;

-- 14. Complaints
CREATE TABLE complaints (
    complaint_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    booking_id INT DEFAULT NULL,
    subject VARCHAR(160) NOT NULL,
    description TEXT NOT NULL,
    status ENUM('open', 'in_review', 'resolved', 'dismissed') NOT NULL DEFAULT 'open',
    admin_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_complaints_user FOREIGN KEY (user_id) REFERENCES users(user_id),
    CONSTRAINT fk_complaints_booking FOREIGN KEY (booking_id) REFERENCES bookings(booking_id) ON DELETE SET NULL,
    INDEX idx_complaints_status (status)
) ENGINE=InnoDB;

-- 15. Notifications
CREATE TABLE notifications (
    notification_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(150) NOT NULL,
    message TEXT NOT NULL,
    type ENUM('booking', 'payment', 'pool', 'verification', 'training', 'system') NOT NULL DEFAULT 'system',
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    related_id INT DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_notifications_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_notifications_user_read (user_id, is_read)
) ENGINE=InnoDB;

-- 16. Cooperative Votes
CREATE TABLE cooperative_votes (
    vote_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(180) NOT NULL,
    description TEXT NOT NULL,
    created_by INT NOT NULL,
    status ENUM('active', 'closed') NOT NULL DEFAULT 'active',
    closes_at DATE DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_votes_creator FOREIGN KEY (created_by) REFERENCES users(user_id)
) ENGINE=InnoDB;

-- 17. Vote Options
CREATE TABLE vote_options (
    option_id INT AUTO_INCREMENT PRIMARY KEY,
    vote_id INT NOT NULL,
    option_text VARCHAR(200) NOT NULL,
    vote_count INT NOT NULL DEFAULT 0,
    CONSTRAINT fk_options_vote FOREIGN KEY (vote_id) REFERENCES cooperative_votes(vote_id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 18. Vote Responses
CREATE TABLE vote_responses (
    response_id INT AUTO_INCREMENT PRIMARY KEY,
    vote_id INT NOT NULL,
    option_id INT NOT NULL,
    user_id INT NOT NULL,
    voted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_responses_vote FOREIGN KEY (vote_id) REFERENCES cooperative_votes(vote_id) ON DELETE CASCADE,
    CONSTRAINT fk_responses_option FOREIGN KEY (option_id) REFERENCES vote_options(option_id) ON DELETE CASCADE,
    CONSTRAINT fk_responses_user FOREIGN KEY (user_id) REFERENCES users(user_id),
    UNIQUE KEY uq_vote_user (vote_id, user_id)
) ENGINE=InnoDB;
