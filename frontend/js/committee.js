requireAuth();
renderNav("nav");

async function loadCommittee() {
  const errorEl = document.getElementById("committee-list-error");
  errorEl.textContent = "";
  try {
    const data = await apiFetch("/committee?per_page=100");
    const rows = data.items
      .map(
        (c) => `
        <tr>
          <td>${c.committee_id}</td>
          <td>${c.thesis_id}</td>
          <td>${c.lecturer_id}</td>
          <td>${statusBadge(c.committee_role)}</td>
        </tr>`
      )
      .join("");
    document.getElementById("committee-table-body").innerHTML =
      rows || `<tr><td colspan="4"><div class="empty-state">ยังไม่มีการแต่งตั้งกรรมการ</div></td></tr>`;
  } catch (err) {
    errorEl.textContent = err.message;
  }
}

document.getElementById("committee-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const errorEl = document.getElementById("committee-form-error");
  const successEl = document.getElementById("committee-form-success");
  errorEl.textContent = "";
  successEl.textContent = "";

  const payload = {
    thesis_id: Number(document.getElementById("thesis_id").value),
    lecturer_id: Number(document.getElementById("lecturer_id").value),
    committee_role: document.getElementById("committee_role").value,
  };

  try {
    await apiFetch("/committee/appoint", { method: "POST", body: JSON.stringify(payload) });
    successEl.textContent = "แต่งตั้งสำเร็จ";
    e.target.reset();
    loadCommittee();
  } catch (err) {
    errorEl.textContent = err.message;
  }
});

loadCommittee();
