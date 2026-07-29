-- =====================================================================
-- GAWMS Sample Data
-- ข้อมูลตัวอย่างสำหรับทดสอบระบบ (ใช้ร่วมกับ schema.sql)
-- =====================================================================

INSERT INTO roles (role_id, role_name, description) VALUES
    (1, 'student', 'นักศึกษา'),
    (2, 'advisor', 'อาจารย์ที่ปรึกษา'),
    (3, 'chairperson', 'ประธานหลักสูตร'),
    (4, 'committee', 'กรรมการสอบ'),
    (5, 'graduate_office', 'เจ้าหน้าที่งานบัณฑิตศึกษา'),
    (6, 'executive', 'ผู้บริหาร'),
    (7, 'admin', 'ผู้ดูแลระบบ');

INSERT INTO programs (program_id, program_name, degree_level) VALUES
    (1, 'วิทยาการคอมพิวเตอร์', 'Master'),
    (2, 'วิศวกรรมซอฟต์แวร์', 'Doctoral');

INSERT INTO semester (semester_id, academic_year, term, start_date, end_date) VALUES
    (1, 2568, 1, '2025-08-01', '2025-12-15'),
    (2, 2568, 2, '2026-01-05', '2026-05-15');

-- TODO: เพิ่ม sample data ให้ครบทุกตารางใน schema.sql
-- (users, students, lecturers, thesis, proposal, advisor, committee,
--  meeting, exam, exam_result, document, notification, approval, ...)
