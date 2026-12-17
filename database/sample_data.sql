-- UnityGig Sample Development & Testing Data
-- Demo password for all seeded accounts: UnityGig@2026
USE unitygig_db;

INSERT INTO platform_settings (setting_key, setting_value) VALUES
('commission_rate', '5.00'),
('platform_name', 'UnityGig'),
('support_email', 'support@unitygig.org');

-- Users (1 Admin, 4 Customers, 6 Workers)
INSERT INTO users (user_id, full_name, email, phone, password_hash, role, address, city, latitude, longitude) VALUES
(1, 'Ananya Rao', 'admin@unitygig.org', '+91 98450 10001', '$2b$12$06L2j3ZnvqATFmZxFqb.IunYYy7KNVRxhH.XI/mPHzinLTX1oHZLi', 'admin', '12th Main, Indiranagar', 'Bengaluru', 12.9784000, 77.6408000),
(2, 'Meera Krishnan', 'meera.customer@unitygig.org', '+91 98450 20001', '$2b$12$06L2j3ZnvqATFmZxFqb.IunYYy7KNVRxhH.XI/mPHzinLTX1oHZLi', 'customer', '42, 100 Feet Road, Indiranagar', 'Bengaluru', 12.9719000, 77.6412000),
(3, 'Arjun Nair', 'arjun.customer@unitygig.org', '+91 98450 20002', '$2b$12$06L2j3ZnvqATFmZxFqb.IunYYy7KNVRxhH.XI/mPHzinLTX1oHZLi', 'customer', '18, 4th Block, Koramangala', 'Bengaluru', 12.9352000, 77.6245000),
(4, 'Priya Deshmukh', 'priya.customer@unitygig.org', '+91 98450 20003', '$2b$12$06L2j3ZnvqATFmZxFqb.IunYYy7KNVRxhH.XI/mPHzinLTX1oHZLi', 'customer', '77, 3rd Block, Jayanagar', 'Bengaluru', 12.9299000, 77.5824000),
(5, 'Vikram Joshi', 'vikram.customer@unitygig.org', '+91 98450 20004', '$2b$12$06L2j3ZnvqATFmZxFqb.IunYYy7KNVRxhH.XI/mPHzinLTX1oHZLi', 'customer', '104, Whitefield Main Rd', 'Bengaluru', 12.9698000, 77.7500000),
(6, 'Ramesh Kumar', 'ramesh.worker@unitygig.org', '+91 98450 30001', '$2b$12$06L2j3ZnvqATFmZxFqb.IunYYy7KNVRxhH.XI/mPHzinLTX1oHZLi', 'worker', '8th Cross, Indiranagar', 'Bengaluru', 12.9755000, 77.6389000),
(7, 'Lakshmi Devi', 'lakshmi.worker@unitygig.org', '+91 98450 30002', '$2b$12$06L2j3ZnvqATFmZxFqb.IunYYy7KNVRxhH.XI/mPHzinLTX1oHZLi', 'worker', '2nd Stage, Indiranagar', 'Bengaluru', 12.9682000, 77.6365000),
(8, 'Suresh Babu', 'suresh.worker@unitygig.org', '+91 98450 30003', '$2b$12$06L2j3ZnvqATFmZxFqb.IunYYy7KNVRxhH.XI/mPHzinLTX1oHZLi', 'worker', '6th Block, Koramangala', 'Bengaluru', 12.9380000, 77.6210000),
(9, 'Kavitha Murthy', 'kavitha.worker@unitygig.org', '+91 98450 30004', '$2b$12$06L2j3ZnvqATFmZxFqb.IunYYy7KNVRxhH.XI/mPHzinLTX1oHZLi', 'worker', '4th Block, Jayanagar', 'Bengaluru', 12.9250000, 77.5840000),
(10, 'Imran Sheikh', 'imran.worker@unitygig.org', '+91 98450 30005', '$2b$12$06L2j3ZnvqATFmZxFqb.IunYYy7KNVRxhH.XI/mPHzinLTX1oHZLi', 'worker', 'HAL 2nd Stage, Indiranagar', 'Bengaluru', 12.9650000, 77.6450000),
(11, 'Deepak Verma', 'deepak.worker@unitygig.org', '+91 98450 30006', '$2b$12$06L2j3ZnvqATFmZxFqb.IunYYy7KNVRxhH.XI/mPHzinLTX1oHZLi', 'worker', 'HSR Layout Sector 2', 'Bengaluru', 12.9121000, 77.6446000);

-- Workers
INSERT INTO workers (worker_id, user_id, bio, experience_years, service_categories, service_location, availability_status, verification_status, profile_photo, verification_document, hourly_rate, rating_avg, total_reviews, completed_jobs) VALUES
(1, 6, 'Master plumber with 9 years of residential pipe fitting, leak detection, and bathroom renovation experience.', 9, 'Plumbing, Household Maintenance', 'Indiranagar, Bengaluru', 'available', 'verified', 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=400&q=80', 'aadhaar_ramesh_verified.pdf', 450.00, 4.90, 2, 48),
(2, 7, 'Eco-friendly home deep cleaning specialist trained in non-toxic sanitization and kitchen detailing.', 6, 'Home Cleaning, Household Maintenance', 'Indiranagar, Bengaluru', 'available', 'verified', 'https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=400&q=80', 'id_lakshmi_verified.pdf', 380.00, 4.85, 1, 62),
(3, 8, 'Licensed residential electrician specializing in circuit diagnostics, inverter setup, and smart lighting.', 8, 'Electrical Services, Appliance Repair', 'Koramangala, Bengaluru', 'available', 'verified', 'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=400&q=80', 'license_suresh_verified.pdf', 500.00, 4.80, 1, 54),
(4, 9, 'Urban terrace gardening and landscape care specialist with expertise in organic composting and pruning.', 5, 'Gardening, Painting', 'Jayanagar, Bengaluru', 'available', 'verified', 'https://images.unsplash.com/photo-1580489944761-15a19d654956?w=400&q=80', 'id_kavitha_verified.pdf', 400.00, 4.75, 1, 31),
(5, 10, 'Precision carpenter and interior painter focused on modular furniture repair, door alignment, and texture walls.', 7, 'Carpentry, Painting', 'Indiranagar, Bengaluru', 'available', 'verified', 'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=400&q=80', 'id_imran_verified.pdf', 480.00, 4.95, 1, 39),
(6, 11, 'Appliance repair technician experienced with washing machines, refrigerators, and RO water purifiers.', 4, 'Appliance Repair, Electrical Services', 'HSR Layout, Bengaluru', 'available', 'pending', 'https://images.unsplash.com/photo-1519085360753-af0119f7cbe7?w=400&q=80', 'id_deepak_pending.pdf', 420.00, 0.00, 0, 0);

-- Worker Skills
INSERT INTO worker_skills (worker_id, skill_name, proficiency_level, years_experience) VALUES
(1, 'Pipe Leak Repair', 'expert', 9),
(1, 'Bathroom Fitting', 'expert', 8),
(1, 'Water Tank Cleaning', 'intermediate', 5),
(2, 'Deep Home Sanitization', 'expert', 6),
(2, 'Kitchen Degreasing', 'expert', 6),
(3, 'Circuit Breaker Repair', 'expert', 8),
(3, 'Inverter & UPS Installation', 'expert', 7),
(3, 'Ceiling Fan & Lighting', 'expert', 8),
(4, 'Terrace Garden Setup', 'expert', 5),
(4, 'Organic Soil & Pruning', 'expert', 5),
(5, 'Custom Woodwork & Hinges', 'expert', 7),
(5, 'Interior Wall Painting', 'intermediate', 4),
(6, 'Washing Machine Repair', 'expert', 4),
(6, 'RO Purifier Servicing', 'intermediate', 3);

-- Services (all 8 categories)
INSERT INTO services (service_id, title, category, description, base_price, estimated_duration_mins, image_url) VALUES
(1, 'Emergency Pipe & Leak Repair', 'Plumbing', 'Complete inspection and repair of leaking taps, concealed pipes, and bathroom drainage.', 500.00, 60, 'https://images.unsplash.com/photo-1585704032915-c3400ca199e7?w=600&q=80'),
(2, 'Full Bathroom Plumbing Tune-Up', 'Plumbing', 'Flush valve servicing, faucet replacement, sealant renewal, and water pressure check.', 850.00, 90, 'https://images.unsplash.com/photo-1584622650111-993a426fbf0a?w=600&q=80'),
(3, 'Electrical Safety & Wiring Audit', 'Electrical Services', 'Comprehensive MCB check, earthing test, socket replacement, and load balancing.', 650.00, 75, 'https://images.unsplash.com/photo-1621905251189-08b45d6a269e?w=600&q=80'),
(4, 'Smart Fan & Lighting Installation', 'Electrical Services', 'Safe mounting and wiring for ceiling fans, chandeliers, and smart LED fixtures.', 450.00, 60, 'https://images.unsplash.com/photo-1513694203232-719a280e022f?w=600&q=80'),
(5, 'Eco-Friendly 2BHK Deep Cleaning', 'Home Cleaning', 'Thorough floor scrubbing, bathroom descaling, kitchen degreasing, and dusting using green products.', 1400.00, 180, 'https://images.unsplash.com/photo-1581578731548-c64646cc6952?w=600&q=80'),
(6, 'Kitchen & Chimney Deep Clean', 'Home Cleaning', 'Intensive grease removal for stove, exhaust chimney, tiles, and cabinet exteriors.', 900.00, 120, 'https://images.unsplash.com/photo-1556911220-bff31c812dba?w=600&q=80'),
(7, 'Balcony & Terrace Garden Care', 'Gardening', 'Seasonal pruning, repotting, organic fertilizing, and pest-safe plant care.', 700.00, 90, 'https://images.unsplash.com/photo-1416879595882-3373a0480b5b?w=600&q=80'),
(8, 'Living Room Accent Wall Painting', 'Painting', 'Low-VOC primer and two coats of matte finish paint for one standard accent wall.', 1800.00, 240, 'https://images.unsplash.com/photo-1589939705384-5185137a7f0f?w=600&q=80'),
(9, 'Door Alignment & Cabinet Carpentry', 'Carpentry', 'Hinge replacement, sliding channel repair, lock fitting, and wooden shelf mounting.', 600.00, 75, 'https://images.unsplash.com/photo-1504148455328-c376907d081c?w=600&q=80'),
(10, 'Washing Machine & Fridge Diagnostics', 'Appliance Repair', 'Full mechanical and electrical fault diagnosis with transparent spare part quotes.', 550.00, 60, 'https://images.unsplash.com/photo-1626806787461-102c1bfaaea1?w=600&q=80'),
(11, 'Seasonal Household Maintenance Check', 'Household Maintenance', 'All-in-one preventive check for hinges, taps, caulking, and minor electrical fixtures.', 1000.00, 120, 'https://images.unsplash.com/photo-1503387762-592deb58ef4e?w=600&q=80');

-- Community Pools
INSERT INTO community_pools (pool_id, title, service_id, category, locality, city, latitude, longitude, target_date, min_participants, max_participants, current_participants, base_total_cost, estimated_shared_cost, status, created_by, assigned_worker_id) VALUES
(1, 'Indiranagar 100ft Rd Plumbing Maintenance Pool', 1, 'Plumbing', 'Indiranagar', 'Bengaluru', 12.9719000, 77.6412000, DATE_ADD(CURDATE(), INTERVAL 3 DAY), 3, 5, 3, 2100.00, 700.00, 'open', 2, 1),
(2, 'Koramangala Block 4 Terrace Garden Pool', 7, 'Gardening', 'Koramangala', 'Bengaluru', 12.9352000, 77.6245000, DATE_ADD(CURDATE(), INTERVAL 5 DAY), 3, 6, 2, 2400.00, 1200.00, 'open', 3, 4),
(3, 'Jayanagar 3rd Block Eco Cleaning Pool', 5, 'Home Cleaning', 'Jayanagar', 'Bengaluru', 12.9299000, 77.5824000, DATE_ADD(CURDATE(), INTERVAL 7 DAY), 4, 6, 4, 4800.00, 1200.00, 'finalized', 4, 2);

-- Pool Members
INSERT INTO pool_members (pool_id, customer_id, address, notes) VALUES
(1, 2, '42, 100 Feet Road, Indiranagar', 'Kitchen sink trap check'),
(1, 3, '48, 100 Feet Road, Indiranagar', 'Bathroom tap washer'),
(1, 5, '55, 12th Main, Indiranagar', 'Balcony drain unclog'),
(2, 3, '18, 4th Block, Koramangala', 'Terrace planter pruning'),
(2, 4, '24, 4th Block, Koramangala', 'Compost & soil aeration'),
(3, 4, '77, 3rd Block, Jayanagar', '2BHK deep clean'),
(3, 2, '80, 3rd Block, Jayanagar', 'Balcony & windows'),
(3, 3, '82, 3rd Block, Jayanagar', 'Kitchen deep clean'),
(3, 5, '88, 3rd Block, Jayanagar', 'Full floor sanitization');

-- Bookings
INSERT INTO bookings (booking_id, customer_id, worker_id, service_id, booking_date, booking_time, service_address, latitude, longitude, requirements, estimated_amount, final_amount, status) VALUES
(1, 2, 1, 1, DATE_SUB(CURDATE(), INTERVAL 6 DAY), '10:00:00', '42, 100 Feet Road, Indiranagar, Bengaluru', 12.9719000, 77.6412000, 'Kitchen sink pipe leaking under counter.', 1000.00, 1000.00, 'Completed'),
(2, 3, 3, 3, DATE_SUB(CURDATE(), INTERVAL 4 DAY), '14:30:00', '18, 4th Block, Koramangala, Bengaluru', 12.9352000, 77.6245000, 'MCB tripping when AC and geyser run together.', 800.00, 800.00, 'Completed'),
(3, 4, 2, 5, DATE_SUB(CURDATE(), INTERVAL 2 DAY), '09:30:00', '77, 3rd Block, Jayanagar, Bengaluru', 12.9299000, 77.5824000, 'Eco-friendly deep cleaning before guests arrive.', 1400.00, 1400.00, 'Completed'),
(4, 2, 5, 9, DATE_ADD(CURDATE(), INTERVAL 1 DAY), '11:00:00', '42, 100 Feet Road, Indiranagar, Bengaluru', 12.9719000, 77.6412000, 'Wardrobe sliding door alignment.', 600.00, NULL, 'Accepted'),
(5, 5, 1, 2, DATE_ADD(CURDATE(), INTERVAL 2 DAY), '16:00:00', '104, Whitefield Main Rd, Bengaluru', 12.9698000, 77.7500000, 'Master bathroom flush valve replacement.', 850.00, NULL, 'Pending');

-- Booking Status History
INSERT INTO booking_status_history (booking_id, old_status, new_status, changed_by, notes) VALUES
(1, NULL, 'Pending', 2, 'Booking submitted'),
(1, 'Pending', 'Accepted', 6, 'Worker accepted job'),
(1, 'Accepted', 'Completed', 6, 'Leak fixed and tested'),
(2, NULL, 'Pending', 3, 'Booking submitted'),
(2, 'Pending', 'Completed', 8, 'Replaced faulty 32A MCB'),
(3, NULL, 'Pending', 4, 'Booking submitted'),
(3, 'Pending', 'Completed', 7, 'Deep cleaning completed'),
(4, NULL, 'Pending', 2, 'Booking submitted'),
(4, 'Pending', 'Accepted', 10, 'Scheduled for tomorrow morning'),
(5, NULL, 'Pending', 5, 'Awaiting worker confirmation');

-- Reviews
INSERT INTO reviews (booking_id, customer_id, worker_id, rating, comment) VALUES
(1, 2, 1, 5, 'Ramesh arrived on time, fixed the concealed leak cleanly, and explained FairPay pricing clearly.'),
(2, 3, 3, 5, 'Suresh diagnosed the MCB issue in 15 minutes. Very transparent and professional.'),
(3, 4, 2, 5, 'Lakshmi did a spotless job with natural cleaning agents. Highly recommended!');

-- Payments (FairPay 5% commission)
INSERT INTO payments (payment_id, booking_id, customer_id, worker_id, amount, platform_fee, worker_net_amount, commission_rate, payment_method, transaction_ref, payment_status, paid_at) VALUES
(1, 1, 2, 1, 1000.00, 50.00, 950.00, 5.00, 'UPI Sandbox', 'UG-TXN-2026-0001', 'completed', DATE_SUB(NOW(), INTERVAL 6 DAY)),
(2, 2, 3, 3, 800.00, 40.00, 760.00, 5.00, 'UPI Sandbox', 'UG-TXN-2026-0002', 'completed', DATE_SUB(NOW(), INTERVAL 4 DAY)),
(3, 3, 4, 2, 1400.00, 70.00, 1330.00, 5.00, 'Card Sandbox', 'UG-TXN-2026-0003', 'completed', DATE_SUB(NOW(), INTERVAL 2 DAY));

-- Worker Earnings
INSERT INTO worker_earnings (worker_id, payment_id, booking_id, gross_amount, platform_fee, net_amount, payout_status, earned_at) VALUES
(1, 1, 1, 1000.00, 50.00, 950.00, 'paid', DATE_SUB(NOW(), INTERVAL 6 DAY)),
(3, 2, 2, 800.00, 40.00, 760.00, 'paid', DATE_SUB(NOW(), INTERVAL 4 DAY)),
(2, 3, 3, 1400.00, 70.00, 1330.00, 'paid', DATE_SUB(NOW(), INTERVAL 2 DAY));

-- Training Courses (SkillUp)
INSERT INTO training_courses (course_id, title, category, description, duration_hours, level, badge_name) VALUES
(1, 'Modern Eco-Plumbing & Water Conservation', 'Plumbing', 'Learn water-saving aerator installation, greywater piping basics, and non-invasive leak detection.', 4.5, 'Intermediate', 'Eco-Plumber Pro'),
(2, 'Home Electrical Safety & Smart Switches', 'Electrical Services', 'Hands-on standards for earthing, RCCB protection, and smart home relay installation.', 5.0, 'Intermediate', 'Smart Grid Certified'),
(3, 'Green Home Sanitization Standards', 'Home Cleaning', 'Safe use of plant-based disinfectants, microfiber zoning, and allergen-free cleaning.', 3.0, 'Beginner', 'Green Clean Specialist'),
(4, 'Cooperative Customer Care & FairPay', 'Household Maintenance', 'Transparent quoting, digital invoicing, and cooperative governance fundamentals.', 2.0, 'Beginner', 'UnityGig Co-op Member');

-- Worker Training
INSERT INTO worker_training (worker_id, course_id, progress_pct, status, certificate_code, completed_at) VALUES
(1, 1, 100, 'completed', 'UG-CERT-PLM-101', DATE_SUB(NOW(), INTERVAL 15 DAY)),
(1, 4, 60, 'in_progress', NULL, NULL),
(2, 3, 100, 'completed', 'UG-CERT-CLN-204', DATE_SUB(NOW(), INTERVAL 10 DAY)),
(3, 2, 100, 'completed', 'UG-CERT-ELC-309', DATE_SUB(NOW(), INTERVAL 12 DAY));

-- Complaints
INSERT INTO complaints (user_id, booking_id, subject, description, status, admin_notes) VALUES
(5, NULL, 'Request for more weekend slots in Whitefield', 'Would love more verified plumbers available on Sunday mornings in Whitefield.', 'in_review', 'Onboarding two new verified plumbers in Whitefield zone.');

-- Notifications
INSERT INTO notifications (user_id, title, message, type, is_read, related_id) VALUES
(2, 'Booking Confirmed', 'Imran Sheikh accepted your Wardrobe sliding door alignment booking.', 'booking', FALSE, 4),
(6, 'New Job Request', 'Vikram Joshi requested Full Bathroom Plumbing Tune-Up.', 'booking', FALSE, 5),
(6, 'FairPay Payout Credited', '₹950.00 net earnings credited for Booking #1 (₹50.00 platform fee).', 'payment', TRUE, 1),
(1, 'Worker Verification Pending', 'Deepak Verma submitted verification documents for review.', 'verification', FALSE, 6);

-- Cooperative Votes
INSERT INTO cooperative_votes (vote_id, title, description, created_by, status, closes_at) VALUES
(1, 'Q4 Cooperative Surplus Allocation', 'How should UnityGig allocate 20% of quarterly cooperative surplus?', 1, 'active', DATE_ADD(CURDATE(), INTERVAL 14 DAY)),
(2, 'Minimum Community Pool Discount Tier', 'Select the standard minimum discount for 4+ household pools.', 1, 'active', DATE_ADD(CURDATE(), INTERVAL 10 DAY));

INSERT INTO vote_options (option_id, vote_id, option_text, vote_count) VALUES
(1, 1, 'Expand free SkillUp certification grants for workers', 14),
(2, 1, 'Worker health & tool insurance micro-fund', 19),
(3, 1, 'Community neighborhood clean-up sponsorships', 8),
(4, 2, '15% shared travel & setup savings', 12),
(5, 2, '20% shared travel & setup savings', 21);

INSERT INTO vote_responses (vote_id, option_id, user_id) VALUES
(1, 2, 6),
(1, 1, 7),
(2, 5, 2);
