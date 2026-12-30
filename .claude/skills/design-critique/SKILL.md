---
name: design-critique
description: Measure-first UI/UX critique pass for this portfolio — run after any visual edit and always before a go-live. Checks house invariants, anti-template tells, copy quality, and browser-verified responsiveness/accessibility, using DOM measurements rather than eyeballing.
---

# Design critique (this portfolio)

One guiding rule: **measure, don't eyeball.** Every claim below is checked via DOM/computed styles (puppeteer or a local build served at 127.0.0.1) at **1366px** (the owner's desktop) **and ~390px** (phone). Screenshots confirm; numbers decide.

Run this skill after finishing a UI edit and again right before asking the user to go live. Fix the **biggest** issue first, re-measure, and only move on when the fix lands.

## 1. House invariants (hard constraints — any failure blocks go-live)

The project's source of truth is `CLAUDE.md` (private) plus what the committed pages already do. Verify:

- **Token grammar** — semantic tokens only, shaped `--color-<property>-<role>` / `--color-<intent>`; one suffix max (`-muted/-emphasized/-hover/-inverted`); `--color-on-<fill>` for text over fills. Every theme-aware token is a single `light-dark(<light>, <dark>)` declaration in `:root`. **No hardcoded hex in component CSS** — grep the built page for `#[0-9a-f]{3,8}` and whitelist only the `:root` block, favicon-safe SVG and documented static-color cases (favicon, print).
- **Role correctness** — text uses text-tokens, borders use border-tokens, fills use fill-tokens; status/intent colors are chromatic (no near-white/near-black "success").
- **Contrast invariants** — body/secondary text ≥ 4.5:1 on every background it sits on; icons/borders ≥ 3:1; check light **and** dark (`data-theme` + `prefers-color-scheme`).
- **Spacing** — only the 0.25rem-step scale or `clamp()` derived from it; no arbitrary px margins/paddings. Section rhythm: `.section` `clamp(1.6rem,3.6vw,2.7rem)`, hero paddings and `.case-wrap` per the established values.
- **Images** — `width`/`height` attributes match the real file ratio (miscrop = fail); `decoding="async"`; `loading="lazy"` anywhere = instant fail.
- **Motion** — every `transition`/`animation` is covered by a `prefers-reduced-motion: reduce` pair; reduced-motion produces straight-to-result behavior.
- **View architecture** — all views are direct children of `<main>`; router toggles `hidden`; deep-link hash opens the right view after F5. Internal links are `a[data-route]`; external links carry `target="_blank" rel="noopener noreferrer"`.
- **Keyboard** — skip link works, Tab order is sensible, `:focus-visible` styles exist on nav/buttons/links, hero `h1` gets focus on view change.

## 2. Anti-template tells (the skill that keeps the page from reading AI-generated)

Scan visually and in source; a tell is a fail unless the content genuinely earns it:

- Identical card trios/tiles with the same radius and the same soft shadow regardless of hierarchy.
- Fade-up entrances scattered on every section; hover transitions on every card.
- Tracked-out ALL-CAPS eyebrow label repeated above headings; `01 / 02 / 03` numbering on non-sequence content.
- Meta strings joined with middle dots (`A · B · C`), labels built as `WORD — fragment`, `→` appended to every link/button.
- Near-black `#0B0B0B`/`#111` standing in for black; monospace used for small data labels by default; glow/badges as decoration.
- **Cream background + serif display + terracotta accent** is the current AI default — this project's warm-editorial palette predates deliberate choice; any *new* surface must not drift toward the default kit.

**Restraint:** one memorable element per view. If a pass adds decoration that serves no brief, remove one accessory before shipping (Chanel test). Structural devices (rules, numbering, eyebrows) must encode information, not decorate.

## 3. Copy critique

- User's language, not system's: "notifications", not "webhook config"; active voice; CTA states the action ("Save changes", not "Submit") and keeps the name across the flow.
- Sentence case, no filler; every written element does one job; errors say what happened and how to fix, never apologize or stay vague; empty states invite action.
- Page copy is English; conversation with the user stays Vietnamese (house rule).

## 4. Portfolio-specific reading rhythm

- The **3-second opening**: role/offer and next step identifiable in the first screen without scrolling.
- Case studies: bullet points with data keywords in `<b>`; no long paragraphs, no `[Confirm...]` placeholders; every number traceable to code or a screenshot.
- Image crops: subject readable at phone width; timeline labels/values grouped at reading size; the grid hole between columns ≤ ~10% of container (the `profile-grid` regression check).

## 5. Go-live gate (all must be green before asking the user)

1. `python portfolio/warm-editorial/build.py` → `python gas/build.py` (asserts pass).
2. CI-equivalent integrity greps locally if CI is not reachable.
3. Browser pass at 1366px and ~390px: no horizontal page scroll, no clipped text, keyboard Tab + reduced-motion pass.
4. `python infrastructure/verify-gas.py` after deploy — 13/13 PASS.
5. Report to the user in Vietnamese with the numbers that were measured, then wait for the explicit go-live word.

## Usage notes

- Invoke after a visual edit (`/design-critique`) or when the user asks for a review.
- This skill is versioned in the public repo — keep its content free of private URLs, credentials and internal-only file paths beyond repo structure.
- Reference sources (principles distilled, not copied): anthropics/skills `frontend-design`, Leonxlnx/taste-skill `design-taste-frontend` (reviewed 2026-12-15), Web Interface Guidelines (`web-design-guidelines` skill), plus the project's own CLAUDE.md UI rules.
