-- Insert department records.
INSERT INTO departments (department_name) VALUES
('Computer Science'),
('Information Technology'),
('Electronics'),
('Mechanical');

-- Insert student records.
INSERT INTO students (full_name, email, department_id, year) VALUES
('Rahul Sharma', 'rahul@example.com', 1, 3),
('Priya Reddy', 'priya@example.com', 1, 4),
('Amit Kumar', 'amit@example.com', 2, 2),
('Sneha Rao', 'sneha@example.com', 3, 3),
('Kiran Patel', 'kiran@example.com', 1, 2);

-- Insert faculty records.
INSERT INTO faculty (full_name, email, department_id) VALUES
('Dr. Anil Mehta', 'anil@example.com', 1),
('Dr. Kavya Nair', 'kavya@example.com', 2),
('Dr. Suresh Iyer', 'suresh@example.com', 3);

-- Insert course records.
INSERT INTO courses (course_name, department_id, faculty_id) VALUES
('Database Management Systems', 1, 1),
('Data Structures', 1, 1),
('Web Development', 2, 2),
('Digital Electronics', 3, 3);

-- Insert enrollment records.
INSERT INTO enrollments (student_id, course_id, enrollment_date) VALUES
(1, 1, '2026-01-10'),
(1, 2, '2026-01-11'),
(2, 1, '2026-01-10'),
(3, 3, '2026-01-12'),
(4, 4, '2026-01-13'),
(5, 1, '2026-01-15');

-- Insert attendance records.
INSERT INTO attendance (student_id, course_id, attendance_percentage) VALUES
(1, 1, 82.50),
(1, 2, 76.00),
(2, 1, 91.00),
(3, 3, 68.50),
(4, 4, 73.00),
(5, 1, 59.50);

-- Insert marks records.
INSERT INTO marks (student_id, course_id, marks_obtained, max_marks) VALUES
(1, 1, 84, 100),
(1, 2, 78, 100),
(2, 1, 92, 100),
(3, 3, 65, 100),
(4, 4, 70, 100),
(5, 1, 55, 100);

-- Insert fee records.
INSERT INTO fees (student_id, total_fee, paid_amount, status) VALUES
(1, 50000, 50000, 'Paid'),
(2, 50000, 30000, 'Partial'),
(3, 45000, 45000, 'Paid'),
(4, 48000, 20000, 'Partial'),
(5, 50000, 0, 'Pending');