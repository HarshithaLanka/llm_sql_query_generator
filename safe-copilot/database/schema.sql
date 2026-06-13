-- Drop the departments table if it already exists.
-- CASCADE removes dependent tables also if needed.
DROP TABLE IF EXISTS departments CASCADE;

-- Drop the students table if it already exists.
DROP TABLE IF EXISTS students CASCADE;

-- Drop the faculty table if it already exists.
DROP TABLE IF EXISTS faculty CASCADE;

-- Drop the courses table if it already exists.
DROP TABLE IF EXISTS courses CASCADE;

-- Drop the enrollments table if it already exists.
DROP TABLE IF EXISTS enrollments CASCADE;

-- Drop the attendance table if it already exists.
DROP TABLE IF EXISTS attendance CASCADE;

-- Drop the marks table if it already exists.
DROP TABLE IF EXISTS marks CASCADE;

-- Drop the fees table if it already exists.
DROP TABLE IF EXISTS fees CASCADE;

-- Create a departments table to store department information.
CREATE TABLE departments (
    -- department_id uniquely identifies each department.
    department_id SERIAL PRIMARY KEY,

    -- department_name stores names like Computer Science or Mechanical.
    department_name VARCHAR(100) NOT NULL
);

-- Create a students table to store student information.
CREATE TABLE students (
    -- student_id uniquely identifies each student.
    student_id SERIAL PRIMARY KEY,

    -- full_name stores the student's full name.
    full_name VARCHAR(100) NOT NULL,

    -- email stores the student's email address.
    email VARCHAR(150) UNIQUE NOT NULL,

    -- department_id connects each student to one department.
    department_id INTEGER REFERENCES departments(department_id),

    -- year stores academic year like 1, 2, 3, or 4.
    year INTEGER NOT NULL
);

-- Create a faculty table to store faculty information.
CREATE TABLE faculty (
    -- faculty_id uniquely identifies each faculty member.
    faculty_id SERIAL PRIMARY KEY,

    -- full_name stores the faculty member's full name.
    full_name VARCHAR(100) NOT NULL,

    -- email stores the faculty member's email address.
    email VARCHAR(150) UNIQUE NOT NULL,

    -- department_id connects each faculty member to one department.
    department_id INTEGER REFERENCES departments(department_id)
);

-- Create a courses table to store course information.
CREATE TABLE courses (
    -- course_id uniquely identifies each course.
    course_id SERIAL PRIMARY KEY,

    -- course_name stores the course title.
    course_name VARCHAR(150) NOT NULL,

    -- department_id connects each course to one department.
    department_id INTEGER REFERENCES departments(department_id),

    -- faculty_id connects each course to the faculty member teaching it.
    faculty_id INTEGER REFERENCES faculty(faculty_id)
);

-- Create an enrollments table to connect students and courses.
CREATE TABLE enrollments (
    -- enrollment_id uniquely identifies each enrollment record.
    enrollment_id SERIAL PRIMARY KEY,

    -- student_id connects enrollment to a student.
    student_id INTEGER REFERENCES students(student_id),

    -- course_id connects enrollment to a course.
    course_id INTEGER REFERENCES courses(course_id),

    -- enrollment_date stores when the student enrolled.
    enrollment_date DATE NOT NULL
);

-- Create an attendance table to store attendance percentage.
CREATE TABLE attendance (
    -- attendance_id uniquely identifies each attendance record.
    attendance_id SERIAL PRIMARY KEY,

    -- student_id connects attendance to a student.
    student_id INTEGER REFERENCES students(student_id),

    -- course_id connects attendance to a course.
    course_id INTEGER REFERENCES courses(course_id),

    -- attendance_percentage stores attendance value like 85.50.
    attendance_percentage NUMERIC(5,2) NOT NULL
);

-- Create a marks table to store student marks.
CREATE TABLE marks (
    -- mark_id uniquely identifies each marks record.
    mark_id SERIAL PRIMARY KEY,

    -- student_id connects marks to a student.
    student_id INTEGER REFERENCES students(student_id),

    -- course_id connects marks to a course.
    course_id INTEGER REFERENCES courses(course_id),

    -- marks_obtained stores marks scored by student.
    marks_obtained NUMERIC(5,2) NOT NULL,

    -- max_marks stores total possible marks.
    max_marks NUMERIC(5,2) NOT NULL
);

-- Create a fees table to store fee payment status.
CREATE TABLE fees (
    -- fee_id uniquely identifies each fee record.
    fee_id SERIAL PRIMARY KEY,

    -- student_id connects fee record to a student.
    student_id INTEGER REFERENCES students(student_id),

    -- total_fee stores total fee amount.
    total_fee NUMERIC(10,2) NOT NULL,

    -- paid_amount stores amount already paid.
    paid_amount NUMERIC(10,2) NOT NULL,

    -- status stores values like Paid, Pending, or Partial.
    status VARCHAR(50) NOT NULL
);