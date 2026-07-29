requireAuth();
renderNav("nav");

async function loadStudents() {
  const errorEl = document.getElementById("students-list-error");
  errorEl.textContent = "";
  try {
    const data = await apiFetch("/students?per_page=100");
    const rows = data.items
      .map(
        (s) => `
        <tr>
          <td>${s.student_id}</td>
          <td>${s.first_name} ${s.last_name}</td>
          <td>${s.email}</td>
          <td>${s.english_test_type ? `${s.english_test_type} ${s.english_test_score || ""}` : '<span class="faint">-</span>'}</td>
          <td>${statusBadge(s.qualifying_exam_status)}</td>
          <td>${statusBadge(s.status)}</td>
        </tr>`
      )
      .join("");
    document.getElementById("students-table-body").innerHTML =
      rows || `<tr><td colspan="6"><div class="empty-state">ยังไม่มีข้อมูลนักศึกษา — เพิ่มคนแรกด้วยฟอร์มด้านบน</div></td></tr>`;
  } catch (err) {
    errorEl.textContent = err.message;
  }
}

function valueOrNull(id) {
  const v = document.getElementById(id).value.trim();
  return v === "" ? null : v;
}

document.getElementById("student-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const errorEl = document.getElementById("student-form-error");
  const successEl = document.getElementById("student-form-success");
  errorEl.textContent = "";
  successEl.textContent = "";

  const payload = {
    student_id: document.getElementById("student_id").value.trim(),
    first_name: document.getElementById("first_name").value.trim(),
    last_name: document.getElementById("last_name").value.trim(),
    email: document.getElementById("email").value.trim(),
    phone: valueOrNull("phone"),
    program_id: Number(document.getElementById("program_id").value),
    curriculum_id: valueOrNull("curriculum_id") ? Number(valueOrNull("curriculum_id")) : null,
    admission_year: valueOrNull("admission_year") ? Number(valueOrNull("admission_year")) : null,
    study_expire_date: valueOrNull("study_expire_date"),
    status: document.getElementById("status").value,
    english_test_type: valueOrNull("english_test_type"),
    english_test_score: valueOrNull("english_test_score"),
    english_test_date: valueOrNull("english_test_date"),
    qualifying_exam_status: document.getElementById("qualifying_exam_status").value,
  };

  try {
    await apiFetch("/students", { method: "POST", body: JSON.stringify(payload) });
    successEl.textContent = "บันทึกนักศึกษาสำเร็จ";
    e.target.reset();
    loadStudents();
  } catch (err) {
    errorEl.textContent = err.message;
  }
});

loadStudents();
