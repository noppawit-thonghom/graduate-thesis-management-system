# GAWMS Frontend

Plain HTML/CSS/JS (no build step, no framework) that talks to the Flask
backend over `fetch`. Verified end-to-end in real headless Chrome sessions
across two rounds of testing: login, dashboards (role-specific panels),
student/thesis/committee CRUD, eligibility checks, document generation +
download, report export (CSV/XLSX/PDF), notifications (verified with real
linked users), and RBAC (403 for a student-role token hitting `/api/users`)
all work.

## Pages

- `index.html` — login (JWT stored in `localStorage`)
- `dashboard.html` — summary cards + thesis-by-status table + a role-specific
  panel (student / officer / chairperson / executive) from the new dashboard endpoints
- `students.html` — list/create students
- `thesis.html` — list/propose thesis topics
- `committee.html` — appoint exam committee (calls `/api/committee/appoint`)
- `eligibility.html` — run the rule-engine eligibility check, shows specific reasons
- `documents.html` — generate advisor/committee order PDFs, list + download them
- `reports.html` — download students-by-status / lecturer-workload / graduates reports
- `notifications.html` — the logged-in user's own in-app notifications

Nav links are filtered by role in `js/nav.js`. Protected downloads (documents,
reports) go through `apiDownload()` in `js/api.js`, which fetches as a Blob
with the `Authorization` header instead of a plain `<a href>` (which can't
carry auth headers).

## Run locally

```bash
# terminal 1
cd ../backend && source .venv/bin/activate && python run.py

# terminal 2
cd frontend && python3 -m http.server 8080
```

Open http://127.0.0.1:8080 — login with `admin` / `admin1234` (from
`backend/seed.py`). CORS is open on the Flask side (`flask-cors`) so the
different-port setup works in local dev.

## Known limitations

- Thesis/committee lists show *all* records, not scoped to the logged-in
  student — the backend's generic CRUD has no per-user filtering yet.
- `notifications.html` fetches all notifications and filters by `user_id`
  client-side (no server-side filter query param yet) — fine for a demo,
  won't scale with real data volume.

(see `docs/21_Future_Work.md` for the full list)
