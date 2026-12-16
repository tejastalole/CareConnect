USE careconnect;
SHOW TABLES;
DESCRIBE users;
DESCRIBE appointments;
DESCRIBE medical_records;
SELECT id, full_name, email, role, is_active FROM users ORDER BY id DESC;
SELECT id, patient_id, doctor_id, scheduled_at, status FROM appointments ORDER BY id DESC;
SELECT id, patient_id, doctor_id, diagnosis, created_at FROM medical_records ORDER BY id DESC;
SELECT status, COUNT(*) AS total FROM appointments GROUP BY status;
SELECT a.id, p.full_name AS patient, d.full_name AS doctor, a.scheduled_at, a.status
FROM appointments a JOIN users p ON p.id=a.patient_id JOIN users d ON d.id=a.doctor_id;
