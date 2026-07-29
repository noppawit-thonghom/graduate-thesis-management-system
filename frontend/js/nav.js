const ICONS = {
  dashboard:
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/></svg>',
  thesis:
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M9 13h6M9 17h6M9 9h1"/></svg>',
  students:
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
  committee:
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="8.5" cy="7" r="4"/><path d="M20 8l2 2 4-4" transform="translate(-3 0)"/></svg>',
  eligibility:
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="m9 12 2 2 4-4"/></svg>',
  documents:
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><rect x="8.5" y="12.5" width="4" height="4" rx="0.5"/></svg>',
  reports:
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>',
  notifications:
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>',
  logout:
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>',
};

const NAV_LINKS = [
  { href: "dashboard.html", label: "Dashboard", icon: "dashboard", roles: null },
  { href: "thesis.html", label: "Thesis", icon: "thesis", roles: null },
  {
    href: "students.html",
    label: "Students",
    icon: "students",
    roles: ["graduate_office", "chairperson", "admin"],
  },
  {
    href: "committee.html",
    label: "Committee",
    icon: "committee",
    roles: ["graduate_office", "chairperson", "admin"],
  },
  {
    href: "eligibility.html",
    label: "Eligibility",
    icon: "eligibility",
    roles: ["graduate_office", "chairperson", "admin"],
  },
  {
    href: "documents.html",
    label: "Documents",
    icon: "documents",
    roles: ["graduate_office", "chairperson", "admin"],
  },
  {
    href: "reports.html",
    label: "Reports",
    icon: "reports",
    roles: ["graduate_office", "chairperson", "executive", "admin"],
  },
  { href: "notifications.html", label: "Notifications", icon: "notifications", roles: null },
];

function renderNav(mountId) {
  const role = getRole();
  const current = window.location.pathname.split("/").pop();
  const mount = document.getElementById(mountId);
  if (!mount) return;

  mount.classList.add("sidebar");

  const links = NAV_LINKS.filter((l) => !l.roles || l.roles.includes(role))
    .map(
      (l) =>
        `<a href="${l.href}" class="${l.href === current ? "active" : ""}">${ICONS[l.icon] || ""}<span>${l.label}</span></a>`
    )
    .join("");

  const initial = (role || "?").charAt(0);

  mount.innerHTML = `
    <div class="sidebar-brand">
      <span class="mark">G</span>
      <span>GAWMS</span>
    </div>
    <nav class="sidebar-nav">${links}</nav>
    <div class="sidebar-footer">
      <div class="avatar">${initial}</div>
      <div class="who">
        <div class="role">${role || "guest"}</div>
        <div class="env">signed in</div>
      </div>
      <button class="secondary" id="logout-btn" title="Logout">${ICONS.logout}</button>
    </div>
  `;

  document.getElementById("logout-btn").addEventListener("click", logout);
}

const STATUS_BADGE_MAP = {
  draft: "neutral",
  submitted: "info",
  pending: "warning",
  approved: "success",
  active: "success",
  passed: "success",
  sent: "success",
  completed: "success",
  graduated: "success",
  rejected: "danger",
  failed: "danger",
  withdrawn: "danger",
  revision: "warning",
  defense: "info",
  scheduled: "info",
};

function statusBadge(status) {
  const key = (status || "").toLowerCase();
  const variant = STATUS_BADGE_MAP[key] || "neutral";
  return `<span class="badge badge-${variant}"><span class="badge-dot"></span>${status || "-"}</span>`;
}
