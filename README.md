# Cold Call Logger

Internal tool for Adrian and Alejandro to log blocks of 20–25 cold calls,
and for supervisors to spot patterns (lead quality, objections, pitch, follow-up).

## Stack
- Streamlit (UI + routing)
- Pandas (data handling)
- Plotly (dashboard charts)
- SQLite locally / Google Sheets in production

## Deploy
1. Push to GitHub.
2. On share.streamlit.io, connect this repo, main file = `app.py`.
3. Add secrets in the app settings (see Step 3 for the Google Sheet config).

## Roadmap
- [x] Step 0 — scaffold + deployable shell
- [ ] Step 1 — Logger form (caller input)
- [ ] Step 2 — Dashboard (supervisor KPIs + charts)
- [ ] Step 3 — Google Sheets persistence
- [ ] Step 4 — Auth (caller / supervisor roles)
- [ ] Step 5 — Migrate Airtable records
