requireAuth();
renderNav("nav");

async function loadDashboard() {
  try {
    const summary = await apiFetch("/dashboard/summary");

    document.getElementById("summary-cards").innerHTML = `
      <div class="stat-card">
        <div class="label">Upcoming Meetings</div>
        <div class="value">${summary.upcoming_meetings}</div>
      </div>
      <div class="stat-card">
        <div class="label">Pending Approvals</div>
        <div class="value">${summary.pending_approvals}</div>
      </div>
      <div class="stat-card">
        <div class="label">Thesis Statuses</div>
        <div class="value">${Object.keys(summary.thesis_by_status).length}</div>
      </div>
    `;

    const rows = Object.entries(summary.thesis_by_status)
      .map(([status, count]) => `<tr><td>${statusBadge(status)}</td><td>${count}</td></tr>`)
      .join("");
    document.getElementById("status-table-body").innerHTML =
      rows || `<tr><td colspan="2"><div class="empty-state">ยังไม่มีข้อมูลวิทยานิพนธ์</div></td></tr>`;

    await loadRolePanel();
  } catch (err) {
    document.getElementById("dashboard-error").textContent = err.message;
  }
}

function statCard(label, value) {
  return `<div class="stat-card"><div class="label">${label}</div><div class="value">${value ?? "-"}</div></div>`;
}

async function loadRolePanel() {
  const role = getRole();
  const panel = document.getElementById("role-panel");

  if (role === "graduate_office") {
    const d = await apiFetch("/dashboard/officer");
    panel.innerHTML = `
      <h3>มุมมองเจ้าหน้าที่</h3>
      <div class="card-grid">
        ${statCard("คำร้องรอตรวจ", d.pending_proposals)}
        ${statCard("รอแก้ไข proposal", d.pending_revisions)}
        ${statCard("สอบใน 14 วัน", d.upcoming_meetings_14d)}
        ${statCard("ยังไม่มีกรรมการ", d.theses_without_committee)}
        ${statCard("รอบันทึกผลสอบ", d.exams_missing_results)}
        ${statCard("ใกล้พ้นสภาพ", d.students_near_study_expiry)}
      </div>`;
  } else if (role === "chairperson") {
    const d = await apiFetch("/dashboard/chairperson");
    panel.innerHTML = `
      <h3>มุมมองประธานหลักสูตร</h3>
      <div class="card-grid">
        ${statCard("จำนวน status ที่พบ", Object.keys(d.thesis_by_status).length)}
        ${statCard("อาจารย์ที่มีภาระงาน", Object.keys(d.advisor_workload).length)}
        ${statCard("กรรมการที่มีภาระงาน", Object.keys(d.committee_workload).length)}
      </div>`;
  } else if (role === "executive" || role === "admin") {
    const d = await apiFetch("/dashboard/executive");
    panel.innerHTML = `
      <h3>มุมมองผู้บริหาร</h3>
      <div class="card-grid">
        ${statCard("นักศึกษาทั้งหมด", d.total_students)}
        ${statCard("หัวข้อที่อนุมัติ", d.approved_topics)}
        ${statCard("สอบหัวข้อ", d.proposal_exam_count)}
        ${statCard("สอบจบ", d.final_exam_count)}
        ${statCard("อัตราสอบผ่าน (%)", d.pass_rate_percent)}
        ${statCard("อัตราสำเร็จการศึกษา (%)", d.graduation_rate_percent)}
        ${statCard("ผลงานตีพิมพ์", d.publication_count)}
      </div>`;
  } else if (role === "student") {
    const students = await apiFetch("/students?per_page=200");
    const me = await apiFetch("/me");
    const mine = students.items.find((s) => s.user_id === me.user_id);
    if (!mine) return;
    const d = await apiFetch(`/dashboard/student/${mine.student_id}`);
    panel.innerHTML = `
      <h3>มุมมองนักศึกษา</h3>
      <div class="card-grid">
        ${statCard("สถานะวิทยานิพนธ์ล่าสุด", d.current_thesis_status)}
        ${statCard("จำนวนวิทยานิพนธ์", d.thesis_count)}
        ${statCard("วันที่เหลือก่อนพ้นสภาพ", d.study_days_left)}
        ${statCard("ตารางสอบที่จะถึง", d.upcoming_exams.length)}
      </div>`;
  }
}

loadDashboard();
