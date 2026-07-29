requireAuth();
renderNav("nav");

async function loadNotifications() {
  const errorEl = document.getElementById("notifications-error");
  errorEl.textContent = "";
  try {
    const me = await apiFetch("/me");
    const data = await apiFetch("/notification?per_page=200");
    const mine = data.items
      .filter((n) => n.user_id === me.user_id)
      .sort((a, b) => (b.created_at || "").localeCompare(a.created_at || ""));

    const rows = mine
      .map(
        (n) => `
        <tr>
          <td>${n.message}</td>
          <td class="muted">${n.created_at ? n.created_at.replace("T", " ") : "-"}</td>
        </tr>`
      )
      .join("");
    document.getElementById("notifications-table-body").innerHTML =
      rows || `<tr><td colspan="2"><div class="empty-state">ยังไม่มีการแจ้งเตือน</div></td></tr>`;
  } catch (err) {
    errorEl.textContent = err.message;
  }
}

loadNotifications();
