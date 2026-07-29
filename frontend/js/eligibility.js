requireAuth();
renderNav("nav");

document.getElementById("eligibility-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const errorEl = document.getElementById("eligibility-error");
  errorEl.textContent = "";

  const payload = {
    student_id: document.getElementById("student_id").value.trim(),
    check_type: document.getElementById("check_type").value,
  };
  const thesisId = document.getElementById("thesis_id").value.trim();
  if (thesisId) payload.thesis_id = Number(thesisId);

  try {
    const result = await apiFetch("/eligibility/check", {
      method: "POST",
      body: JSON.stringify(payload),
    });

    document.getElementById("result-section").style.display = "block";
    const variant = result.is_eligible ? "success" : "danger";
    document.getElementById("result-badge").innerHTML =
      `<span class="badge badge-${variant}"><span class="badge-dot"></span>${result.is_eligible ? "ผ่าน" : "ไม่ผ่าน"}</span>`;

    document.getElementById("result-rules-count").textContent =
      ` ตรวจสอบทั้งหมด ${result.checked_rules} กฎ`;

    const list = document.getElementById("result-reasons");
    list.innerHTML =
      result.reasons.length === 0
        ? "<li class='muted'>ผ่านทุกเงื่อนไข</li>"
        : result.reasons.map((r) => `<li>${r}</li>`).join("");
  } catch (err) {
    errorEl.textContent = err.message;
  }
});
