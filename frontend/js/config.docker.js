// Mounted over js/config.js inside the Nginx container (see docker-compose.yml).
// Nginx serves this static site and proxies /api/ to the backend on the same
// origin, so the frontend should call a relative path instead of localhost:5000.
window.GAWMS_API_BASE = "/api";
