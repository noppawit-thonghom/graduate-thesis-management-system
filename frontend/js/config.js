// Default (local dev, e.g. `python3 -m http.server`): api.js falls back to
// http://127.0.0.1:5000/api when GAWMS_API_BASE is unset.
//
// In the Docker/Nginx deployment (docker-compose.yml), this file is
// overridden by js/config.docker.js which sets a same-origin relative path
// instead, since Nginx proxies /api to the backend on the same host.
