# Ninh Quang Thanh — Portfolio

A personal portfolio site for **Ninh Quang Thanh** — Business Analyst & Product Manager (Fintech), Hanoi, Vietnam. Single-file, self-contained, served from **Google Apps Script** with zero external dependencies.

**Live site (fixed link):** <https://script.google.com/macros/s/AKfycby09CBmRWOn-OIgTIdUFedUXsnP60k5RK0LgKvJQ-P6q36VoemSj7xv4se_iUKCptY/exec>

---

## Contents

| Path | Purpose |
| --- | --- |
| `portfolio/warm-editorial/` | Source of truth for the deployed "Warm Editorial" edition (`src.html` + build script) |
| `portfolio/warm-editorial/assets/` | Compressed build assets (webp images, favicon PNGs, inlined fonts CSS, logo SVG) — committed so any clone builds without preprocessing |
| `portfolio/v2/` | v2 design line (source of truth for the UI/content rules the live edition complies with) |
| `gas/` | Google Apps Script deployment package: `Code.gs` server, `appsscript.json` manifest, build + deploy scripts |
| `infrastructure/` | Deployment state bookkeeping (`gas-deployment.json`), go-live checklist, one-shot smoke test |
| `.claude/skills/design-critique/` | Agent skill: measure-first UI/UX critique pass run after visual edits and before every go-live |
| `docs/UI-UX-ASSESSMENT.md` | UI/UX assessment notes |

## Architecture

```
portfolio/warm-editorial/src.html          (page source: layout, content, router)
        │  python build.py                 (assets/ → inlined as data URIs)
        ▼
portfolio/warm-editorial/Index.html        (generated, local preview)
        │  python gas/build.py             (copy → gas/index.html, sanity asserts)
        ▼
gas/index.html                             (deployment artifact, ~2.7 MB all-in-one)
        │  npx @google/clasp push + deploy -i <public-deployment-id>
        ▼
Apps Script web app  ── doGet() ──►  fixes data-initial-route from ?page=/?case= and serves
```

Everything the browser needs (images, fonts, favicon) is committed in `portfolio/warm-editorial/assets/` and inlined in `gas/index.html`; the server's only job is resolving the initial view from URL parameters. No preprocessing step is needed on a fresh clone — `python build.py` runs as-is.

## URL routes

| Page | URL |
| --- | --- |
| Profile | `/exec` |
| Experience | `/exec?page=experience` |
| Projects | `/exec?page=projects` |
| Case studies | `/exec?case=ibm-bpm · fund-product · larklink · minipos · nftify · future-engine` |

In-app navigation is fully client-side (hash routes with deep-link support on refresh).

## Build & deploy

```powershell
# 1. Build + refresh the gas artifact (no cloud calls — safe anytime)
powershell gas\deploy-gas.ps1          # local-only by default

# 2. Go live: push + redeploy onto the fixed public deployment (URL never changes)
powershell gas\deploy-gas.ps1 -Golive

# 3. Smoke test the live site (11 routes, logo, favicon, access)
python infrastructure\verify-gas.py
```

**Deployment rules:**
- **CI is check-only** — every push gets built from committed assets: page-integrity asserts pass and `gas/index.html` must match a fresh build (drift → red CI with instructions). Deploying never happens from CI.
- The public URL is permanent — releases create a new version on the **same** Apps Script deployment (`clasp deploy -i $id`); never create a new deployment.
- `gas/appsscript.json` manifest is the durable source of truth for web-app access: `ANYONE_ANONYMOUS` (public). A redeploy rebuilds deployment config from this manifest.
- Changes are verified locally before go-live; the online build is replaced only on an explicit go-live decision.

## UI/UX conventions

The site complies with a strict in-repo style guide (see `CLAUDE.md` in the private workspace, summarised below):

- **Design tokens follow a `light-dark()` single-token grammar** — one semantic token serves both themes; component CSS never hardcodes hex values.
- **View architecture** — all views are direct children of `<main>`; the router toggles the `hidden` attribute (nested views are forbidden so ancestor `display:none` can never swallow them).
- **Images** — inlined as data URIs with `decoding="async"` and exact `width`/`height` ratios; `loading="lazy"` is forbidden (pointless for inlined images and causes blank tiles).
- **Spacing** — rem scale on a 0.25rem step or `clamp()` derived from that scale.
- **Accessibility** — contrast invariants (≥4.5:1 text, ≥3:1 icons/borders), `prefers-reduced-motion` pairs for every animation, icon sprite with `aria-hidden` decorations.

## Author

### Product Manager & AI Developer
*Building & Deploying LLMs | Training & Implementing AI Models | Automation with Python*

- 🛠️ **Tech stack:** Python-based automation and full-lifecycle AI development; fintech & digital banking (payments, securities, digital transformation).
- **Languages:** Python (Advanced), SQL, TypeScript · **Environment:** Docker, WSL2, Git · **Methodology:** Spec-driven development, Agile/Scrum.

![GitHub stats](https://github-readme-stats.vercel.app/api?username=Podkovaa&show_icons=true&theme=radical)
![Top Langs](https://github-readme-stats.vercel.app/api/top-langs/?username=Podkovaa&layout=compact&theme=radical)

📫 **How to reach me:** [LinkedIn](https://www.linkedin.com/in/ninhquangthanh/) · mr.ninhquangthanh@gmail.com
