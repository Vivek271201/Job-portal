-- Job Portal database schema
-- Works on MySQL (XAMPP, local dev) and TiDB Cloud (MySQL-compatible, production)

CREATE DATABASE IF NOT EXISTS job_portal;
USE job_portal;

-- Employer accounts (login credentials only)
CREATE TABLE IF NOT EXISTS employers (
    employer_id   INT AUTO_INCREMENT PRIMARY KEY,
    email         VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- One company profile per employer, completed after first login
CREATE TABLE IF NOT EXISTS companies (
    company_id   INT AUTO_INCREMENT PRIMARY KEY,
    employer_id  INT NOT NULL UNIQUE,
    company_name VARCHAR(150) NOT NULL,
    phone        VARCHAR(20),
    website      VARCHAR(255),
    location     VARCHAR(150),
    industry     VARCHAR(100),
    description  TEXT,
    FOREIGN KEY (employer_id) REFERENCES employers(employer_id) ON DELETE CASCADE
);

-- Job seeker accounts + profile (kept in one table for simplicity)
CREATE TABLE IF NOT EXISTS job_seekers (
    seeker_id     INT AUTO_INCREMENT PRIMARY KEY,
    email         VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name     VARCHAR(150),
    phone         VARCHAR(20),
    education     TEXT,
    skills        TEXT,
    experience    TEXT,
    address       TEXT,
    resume_path   VARCHAR(255),
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Job postings, always tied to the employer that owns them
CREATE TABLE IF NOT EXISTS jobs (
    job_id      INT AUTO_INCREMENT PRIMARY KEY,
    employer_id INT NOT NULL,
    company_id  INT NOT NULL,
    title       VARCHAR(150) NOT NULL,
    description TEXT,
    salary      VARCHAR(50),
    location    VARCHAR(150),
    experience  VARCHAR(100),
    job_type    VARCHAR(50),
    skills      TEXT,
    deadline    DATE,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employer_id) REFERENCES employers(employer_id) ON DELETE CASCADE,
    FOREIGN KEY (company_id) REFERENCES companies(company_id) ON DELETE CASCADE
);

-- Applications link a seeker to a job. UNIQUE constraint is the second
-- layer of duplicate-application protection described in the workflow doc.
CREATE TABLE IF NOT EXISTS applications (
    application_id INT AUTO_INCREMENT PRIMARY KEY,
    job_id         INT NOT NULL,
    seeker_id      INT NOT NULL,
    resume_path    VARCHAR(255),
    status         VARCHAR(50) DEFAULT 'Pending',
    applied_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (job_id, seeker_id),
    FOREIGN KEY (job_id) REFERENCES jobs(job_id) ON DELETE CASCADE,
    FOREIGN KEY (seeker_id) REFERENCES job_seekers(seeker_id) ON DELETE CASCADE
);
