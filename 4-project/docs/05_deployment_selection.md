# Deployment Selection — Prepared Groundwork (2026-12-01)

Status: **nothing is deployed.** The author finalizes the demo first; deployment is selected after. This note prepares that selection so it becomes one decision, with every option verified free and card-free.

## What would be deployed

Two different artifacts exist, and they deploy differently:

| Artifact | What it is | Where it can run |
|---|---|---|
| Dynamic demo (`demo/index.html`, 54,534 bytes, v4: circular nodes, build-from-input graph, query → prediction) | Self-contained HTML/JS, same rules as the Python engine, Node-tested (reasoning + CRUD). Course/prerequisite CRUD runs in the browser session; CSV export persists edits | Any static host |
| Full Python app (`frontend/app.py`) | Streamlit UI over the Python inference engine, RDF graph, and Prolog bridge | A Python host (Streamlit Community Cloud) |

## Options compared (free tiers checked 2026-12-01)

| | GitHub Pages | Vercel Hobby | Streamlit Community Cloud |
|---|---|---|---|
| Runs | Static demo only | Static demo only | Full Python/Streamlit app |
| Cost | Free | Free | Free |
| Needs | Public GitHub repo (Free plan) | Vercel account (CLI works without GitHub) | GitHub repo with admin rights |
| Sleep / cold start | None — always instant | None — always instant | Sleeps after 12 h idle; 30–60 s wake |
| Limits that matter here | 1 GB site, ~100 GB/month soft bandwidth | 100 GB transfer/month; non-commercial use only | ~690 MB–2.7 GB RAM per app; US-hosted; `streamlit.app` subdomain |
| Fit for this project | Demo is 54.5 KB — trivial fit; link lives beside the code | Same fit; fastest CLI route, already used before | App is lightweight (27-course KB); fits easily. `packages.txt` can install SWI-Prolog so the live app runs the real Prolog cross-check |
| Risk at viva time | None | None | Cold start if idle >12 h — open the link once before the viva to wake it |

Sources: provider free-tier documentation as compared in Nov–Dec 2026 roundups (Stork.AI free-host guide checked 2026-11-01; Fastero Streamlit deployment guide 2026-11-06; SnapDeploy free-hosting verification 2026-09-28). Free tiers change; re-check before committing.

## Recommendation

**GitHub repo (public) + GitHub Pages demo link as the primary public face, Streamlit Community Cloud as the second link for the full Python app.**

Why: the repo is the portfolio artifact either way; Pages gives a permanent, never-sleeping demo URL tied to that repo; Streamlit Cloud proves the real Python engine (and, with `packages.txt`, real SWI-Prolog) runs live, which is the strongest viva evidence. Vercel remains the fastest fallback if a demo link is needed before the repo exists.

If only one link is wanted: **GitHub Pages** (no cold start, no extra account).

## Readiness checklist (prepared 2026-12-01)

- [x] `requirements.txt` pinned to the tested versions (`streamlit==1.67.0`, `rdflib==7.6.0`) so cloud builds reproduce the verified environment
- [x] `packages.txt` added (`swi-prolog-nox`) so Streamlit Community Cloud installs SWI-Prolog and the Prolog bridge works live instead of reporting absence
- [x] Demo is a single self-contained file (no external requests) — deploys to Pages/Vercel as-is
- [x] README carries setup, CLI, Prolog, and test instructions; no LICENSE text; sole author Muhammad Adnan
- [x] Readiness audit 2026-12-01 (evening): GitHub CLI logged in as AdnanCodex; repo name `smart-university-course-advisor` is free; secret scan over sources clean (no keys/tokens/passwords); project 1.1 MB excluding `.venv`; `.gitignore` covers `.venv/`, caches, and Streamlit secrets
- [x] v4 demo Space verified byte-identical to `demo/index.html` (sha256 424d412e)
- [ ] Author finalizes the dynamic demo (design verdict)
- [ ] Author selects deployment (this note)
- [ ] Create GitHub repo and push (only on the author's go-ahead)
- [ ] Enable Pages / connect Streamlit Cloud; verify live URL (HTTP 200 + scenario numbers) before reporting

## Exact steps per option (for the day of selection)

**GitHub Pages:** create public repo `smart-university-course-advisor` → push project → Settings → Pages → deploy from `main` branch, root or `/demo` folder → verify `https://adnancodex.github.io/smart-university-course-advisor/` (or `/demo/`) returns 200 and shows Eligible 6 / Blocked 12 for Ali Raza.

**Streamlit Community Cloud:** sign in at share.streamlit.io with GitHub → Create app → repo `AdnanCodex/smart-university-course-advisor`, branch `main`, entry `frontend/app.py`, Python 3.12 → deploy → verify the app loads, scenario 2 metrics match, and the Prolog check reports SWI-Prolog present (via `packages.txt`).

**Vercel (fallback):** `vercel deploy --prod` from a folder containing `demo/index.html` → verify 200 + byte-identical hash, as done previously.
