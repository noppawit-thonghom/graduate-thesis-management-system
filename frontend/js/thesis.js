requireAuth();
renderNav("nav");

async function loadThesis() {
  const errorEl = document.getElementById("thesis-list-error");
  errorEl.textContent = "";
  try {
    const data = await apiFetch("/thesis?per_page=100");
    const rows = data.items
      .map(
        (t) => `
        <tr>
          <td>${t.thesis_id}</td>
          <td>${t.student_id}</td>
          <td>${t.title_th || t.title_en || "-"}</td>
          <td class="faint">${t.keywords || "-"}</td>
          <td>${statusBadge(t.status)}</td>
        </tr>`
      )
      .join("");
    document.getElementById("thesis-table-body").innerHTML =
      rows || `<tr><td colspan="5"><div class="empty-state">ยังไม่มีวิทยานิพนธ์ — เสนอหัวข้อแรกด้วยฟอร์มด้านบน</div></td></tr>`;
  } catch (err) {
    errorEl.textContent = err.message;
  }
}

function valueOrNull(id) {
  const v = document.getElementById(id).value.trim();
  return v === "" ? null : v;
}

document.getElementById("thesis-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const errorEl = document.getElementById("thesis-form-error");
  const successEl = document.getElementById("thesis-form-success");
  errorEl.textContent = "";
  successEl.textContent = "";

  const payload = {
    student_id: document.getElementById("student_id").value.trim(),
    title_th: document.getElementById("title_th").value.trim(),
    title_en: valueOrNull("title_en"),
    keywords: valueOrNull("keywords"),
    background: valueOrNull("background"),
    objectives: valueOrNull("objectives"),
    research_questions: valueOrNull("research_questions"),
    scope: valueOrNull("scope"),
    conceptual_framework: valueOrNull("conceptual_framework"),
    methodology: valueOrNull("methodology"),
    expected_benefits: valueOrNull("expected_benefits"),
    status: "draft",
  };

  try {
    await apiFetch("/thesis", { method: "POST", body: JSON.stringify(payload) });
    successEl.textContent = "เสนอหัวข้อสำเร็จ";
    e.target.reset();
    loadThesis();
  } catch (err) {
    errorEl.textContent = err.message;
  }
});

loadThesis();
