-- HR Analytics Database Schema

CREATE DATABASE IF NOT EXISTS hr_analytics;
USE hr_analytics;

-- TABLE 1: employee_master
CREATE TABLE IF NOT EXISTS employee_master (
    employee_id VARCHAR(50) PRIMARY KEY,
    gender VARCHAR(20),
    date_of_birth DATE,
    age_band VARCHAR(20),
    education_level VARCHAR(50),
    marital_status VARCHAR(20),
    date_of_joining DATE,
    employment_type VARCHAR(50),
    location VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- TABLE 2: department_dim
CREATE TABLE IF NOT EXISTS department_dim (
    department_id INT AUTO_INCREMENT PRIMARY KEY,
    department_name VARCHAR(100) UNIQUE,
    business_unit VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- TABLE 3: employment_history (MOST IMPORTANT)
CREATE TABLE IF NOT EXISTS employment_history (
    employment_hist_id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id VARCHAR(50),
    department_id INT,
    role_name VARCHAR(100),
    manager_id VARCHAR(50),
    manager_name VARCHAR(100),
    location VARCHAR(100),
    start_date DATE,
    end_date DATE,
    internal_transfer_flag BOOLEAN DEFAULT FALSE,
    manager_change_flag BOOLEAN DEFAULT FALSE,
    promotion_flag BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employee_master(employee_id),
    FOREIGN KEY (department_id) REFERENCES department_dim(department_id)
);

-- TABLE 4: compensation
CREATE TABLE IF NOT EXISTS compensation (
    employee_id VARCHAR(50) PRIMARY KEY,
    salary DECIMAL(12, 2),
    salary_band VARCHAR(50),
    hike_percentage DECIMAL(5, 2),
    last_hike_date DATE,
    compa_ratio DECIMAL(5, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employee_master(employee_id)
);

-- TABLE 5: performance_engagement (Flight Risk Engine)
CREATE TABLE IF NOT EXISTS performance_engagement (
    employee_id VARCHAR(50) PRIMARY KEY,
    performance_rating DECIMAL(3, 2),
    promotion_last_2yrs BOOLEAN DEFAULT FALSE,
    job_satisfaction INT,
    work_life_balance INT,
    manager_relationship INT,
    career_growth_score INT,
    overall_engagement_score DECIMAL(5, 2),
    overtime_flag BOOLEAN DEFAULT FALSE,
    burnout_risk_flag BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employee_master(employee_id)
);

-- TABLE 6: attrition_events (CEO-Level Table)
CREATE TABLE IF NOT EXISTS attrition_events (
    attrition_id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id VARCHAR(50),
    attrition_flag BOOLEAN DEFAULT TRUE,
    resignation_type VARCHAR(50),
    resignation_date DATE,
    last_working_day DATE,
    attrition_reason VARCHAR(200),
    manager_feedback_score INT,
    rehire_eligible BOOLEAN DEFAULT FALSE,
    early_attrition_flag BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employee_master(employee_id)
);

-- Insert default departments
INSERT INTO department_dim (department_name, business_unit) VALUES
('Engineering', 'Technology'),
('Product', 'Technology'),
('Sales', 'Business'),
('Marketing', 'Business'),
('Human Resources', 'Corporate'),
('Finance', 'Corporate'),
('Operations', 'Corporate'),
('Customer Support', 'Business')
ON DUPLICATE KEY UPDATE department_name=department_name;

-- Create indexes for better query performance
CREATE INDEX idx_employee_joining ON employee_master(date_of_joining);
CREATE INDEX idx_employment_dates ON employment_history(start_date, end_date);
CREATE INDEX idx_attrition_date ON attrition_events(resignation_date);
CREATE INDEX idx_performance_rating ON performance_engagement(performance_rating);
