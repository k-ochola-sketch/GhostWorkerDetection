-- Database Schema for Ghost Worker Detection System
-- Using PostgreSQL

-- Create database
CREATE DATABASE ghost_workers;

-- Use the database
\c ghost_workers;

-- Employees table
CREATE TABLE employees (
    id SERIAL PRIMARY KEY,
    national_id VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    date_of_birth DATE,
    department VARCHAR(50),
    position VARCHAR(50),
    hire_date DATE,
    status VARCHAR(20) DEFAULT 'active', -- active, inactive, retired, deceased
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Payroll table
CREATE TABLE payroll (
    id SERIAL PRIMARY KEY,
    employee_id INTEGER REFERENCES employees(id),
    salary DECIMAL(10,2),
    payment_date DATE,
    payment_method VARCHAR(20), -- bank, cash, etc.
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Attendance table
CREATE TABLE attendance (
    id SERIAL PRIMARY KEY,
    employee_id INTEGER REFERENCES employees(id),
    check_in TIMESTAMP,
    check_out TIMESTAMP,
    date DATE,
    status VARCHAR(20) DEFAULT 'present', -- present, absent, leave
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Bank accounts table
CREATE TABLE bank_accounts (
    id SERIAL PRIMARY KEY,
    employee_id INTEGER REFERENCES employees(id),
    account_number VARCHAR(20) UNIQUE NOT NULL,
    bank_name VARCHAR(50),
    account_type VARCHAR(20), -- savings, checking
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Suspected ghost workers table
CREATE TABLE ghost_workers (
    id SERIAL PRIMARY KEY,
    employee_id INTEGER REFERENCES employees(id),
    detection_type VARCHAR(50), -- duplicate, inactive, shared_account
    risk_score DECIMAL(3,2), -- 0.00 to 1.00
    detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'pending', -- pending, confirmed, dismissed
    notes TEXT
);

-- Indexes for performance
CREATE INDEX idx_employees_national_id ON employees(national_id);
CREATE INDEX idx_payroll_employee_id ON payroll(employee_id);
CREATE INDEX idx_attendance_employee_id ON attendance(employee_id);
CREATE INDEX idx_bank_accounts_employee_id ON bank_accounts(employee_id);
CREATE INDEX idx_bank_accounts_account_number ON bank_accounts(account_number);