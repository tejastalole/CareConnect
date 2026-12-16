CREATE DATABASE IF NOT EXISTS careconnect
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE careconnect;

-- SQLAlchemy creates these tables on first app start in this learning build.
-- This DDL documents the relational design; use migrations for production.
CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(255) NOT NULL UNIQUE,
  phone VARCHAR(20),
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('patient','doctor','admin') NOT NULL DEFAULT 'patient',
  specialization VARCHAR(120),
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_users_role (role)
);

CREATE TABLE appointments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  patient_id INT NOT NULL,
  doctor_id INT NOT NULL,
  scheduled_at DATETIME NOT NULL,
  reason VARCHAR(500) NOT NULL,
  status ENUM('booked','confirmed','completed','cancelled') NOT NULL DEFAULT 'booked',
  notes TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_appointment_patient FOREIGN KEY (patient_id) REFERENCES users(id),
  CONSTRAINT fk_appointment_doctor FOREIGN KEY (doctor_id) REFERENCES users(id),
  INDEX idx_appointments_patient (patient_id),
  INDEX idx_appointments_doctor_time (doctor_id, scheduled_at)
);

CREATE TABLE medical_records (
  id INT AUTO_INCREMENT PRIMARY KEY,
  patient_id INT NOT NULL,
  doctor_id INT NOT NULL,
  appointment_id INT NULL,
  diagnosis VARCHAR(500) NOT NULL,
  prescription TEXT,
  clinical_notes TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_record_patient FOREIGN KEY (patient_id) REFERENCES users(id),
  CONSTRAINT fk_record_doctor FOREIGN KEY (doctor_id) REFERENCES users(id),
  CONSTRAINT fk_record_appointment FOREIGN KEY (appointment_id) REFERENCES appointments(id),
  INDEX idx_records_patient (patient_id)
);
