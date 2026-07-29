requireAuth();
renderNav("nav");

document.querySelectorAll("button[data-report]").forEach((btn) => {
  btn.addEventListener("click", async () => {
    const errorEl = document.getElementById("reports-error");
    const successEl = document.getElementById("reports-success");
    errorEl.textContent = "";
    successEl.textContent = "";
    const { report, format } = btn.dataset;
    try {
      await apiDownload(`/reports/${report}?format=${format}`, `${report}.${format}`);
      successEl.textContent = `ดาวน์โหลด ${report}.${format} สำเร็จ`;
    } catch (err) {
      errorEl.textContent = err.message;
    }
  });
});
