requireAuth();
renderNav("nav");

async function loadDocuments() {
  const errorEl = document.getElementById("documents-list-error");
  errorEl.textContent = "";
  try {
    const data = await apiFetch("/document?per_page=100");
    const rows = data.items
      .map(
        (d) => `
        <tr>
          <td>${d.document_no || "-"}</td>
          <td>${d.thesis_id ?? "-"}</td>
          <td>${d.issued_at ? d.issued_at.replace("T", " ") : "-"}</td>
          <td>${d.is_signed
            ? '<span class="badge badge-success"><span class="badge-dot"></span>ลงนามแล้ว</span>'
            : '<span class="badge badge-warning"><span class="badge-dot"></span>ยังไม่ลงนาม</span>'}</td>
          <td><button class="secondary" data-id="${d.document_id}" data-no="${d.document_no}">ดาวน์โหลด</button></td>
        </tr>`
      )
      .join("");
    document.getElementById("documents-table-body").innerHTML =
      rows || `<tr><td colspan="5"><div class="empty-state">ยังไม่มีเอกสารที่ออก — ลองออกเอกสารด้วยฟอร์มด้านบน</div></td></tr>`;

    document.querySelectorAll("#documents-table-body button[data-id]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          await apiDownload(
            `/documents/${btn.dataset.id}/download`,
            `${btn.dataset.no || btn.dataset.id}.pdf`
          );
        } catch (err) {
          errorEl.textContent = err.message;
        }
      });
    });
  } catch (err) {
    errorEl.textContent = err.message;
  }
}

document.getElementById("document-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const errorEl = document.getElementById("document-form-error");
  const successEl = document.getElementById("document-form-success");
  errorEl.textContent = "";
  successEl.textContent = "";

  const thesisId = Number(document.getElementById("thesis_id").value);
  const orderType = document.getElementById("order_type").value;

  try {
    await apiFetch(`/documents/generate/${orderType}`, {
      method: "POST",
      body: JSON.stringify({ thesis_id: thesisId }),
    });
    successEl.textContent = "ออกเอกสารสำเร็จ";
    e.target.reset();
    loadDocuments();
  } catch (err) {
    errorEl.textContent = err.message;
  }
});

loadDocuments();
