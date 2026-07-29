const API_BASE = window.GAWMS_API_BASE || "http://127.0.0.1:5000/api";

function getToken() {
  return localStorage.getItem("gawms_token");
}

function getRole() {
  return localStorage.getItem("gawms_role");
}

function setSession(token, role) {
  localStorage.setItem("gawms_token", token);
  localStorage.setItem("gawms_role", role);
}

function clearSession() {
  localStorage.removeItem("gawms_token");
  localStorage.removeItem("gawms_role");
}

function logout() {
  clearSession();
  window.location.href = "index.html";
}

function requireAuth() {
  if (!getToken()) {
    window.location.href = "index.html";
  }
}

async function apiFetch(path, options = {}) {
  const headers = Object.assign(
    { "Content-Type": "application/json" },
    options.headers || {}
  );
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });

  if (res.status === 401) {
    clearSession();
    window.location.href = "index.html";
    throw new Error("Unauthorized");
  }

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.error || `Request failed (${res.status})`);
  }

  if (res.status === 204) return null;
  return res.json();
}

// Streams a binary response (PDF/XLSX/etc.) and triggers a browser download.
// Plain <a href> can't send the Authorization header, so downloads for
// protected endpoints have to go through fetch() + a Blob instead.
async function apiDownload(path, filename) {
  const headers = {};
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${API_BASE}${path}`, { headers });
  if (res.status === 401) {
    clearSession();
    window.location.href = "index.html";
    throw new Error("Unauthorized");
  }
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.error || `Request failed (${res.status})`);
  }

  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}
