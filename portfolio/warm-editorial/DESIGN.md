# DESIGN.md — Warm Editorial edition (portfolio/warm-editorial)

v2 của trang, song song với bản navy "Ledger Editorial" (`portfolio/v2`). Duyệt 2026-12-15. Brand/content rules của BRAND.md + CONTENT.md vẫn áp dụng nguyên vẹn — bản này chỉ đổi lớp thị giác.

## Palette (light-only edition, đã tính contrast)

| Token | Giá trị | Vai | Contrast (verified) |
| --- | --- | --- | --- |
| `--bg` | #F8F7F4 | nền giấy ấm | — |
| `--hero` / `--soft` | #EFEBE5 | secondary surface (hero, flowband, aside) | — |
| `--surface` | #FFFFFF | panel/email-tip/dialog/role-logo | — |
| `--ink` | #222222 | heading + CTA fill | 14.85:1 |
| `--text` | #4B4944 | body copy | 8.39:1 |
| `--muted` | #66645F | secondary text / meta | 5.52:1 |
| `--border` (`--line`) | #DCD7CF | rule/border duy nhất | — |
| `--accent` | #876647 | link, kicker, chip featured, hover | 4.87:1 |
| `--tcb` | #C8102E | award marks only (5.49:1) | — |

Không gradient, không glow, không shadow nặng (shadow ≥ .04 alpha), không icon trang trí.

## Typography

- **Lora** (500/600/700): `--font-display` — h1/h2, tiêu đề case, index titles.
- **Inter** (400–700): body, UI, meta. `--mono` được **alias sang Inter** — data voice dùng Inter letterspaced, không còn font thứ ba.
- No Newsreader/JetBrains; italic Lora không load (dự phòng).

## Visual principles

- Content-first, typography-driven, intentional whitespace; radius hạ toàn cục (.65→.35rem, .55/.5→.3rem, .45→.3rem, button .25rem).
- Hover = màu/viền/accent-bar; **không translateY-lift, không image-zoom**.
- Chips: neutral border-only (text `--muted`); duy nhất chip **"Best project" featured** = viền + chữ accent.
- CTA primary: solid `--ink` với chữ màu giấy (15.91:1) — không gradient.
- Hero nền phẳng (không dot-pattern).
- **Light-only**: không theme toggle, 1 meta theme-color.
- Header không sigil tile (wordmark text "Ninh Quang Thanh."), favicon = tile N. màu #876647 (svg + PNG 32 + apple-touch 180 warm).

## Build

`python build.py` (folder này) — shared image assets từ `%TEMP%/v2assets` (giống v2), favicon warm từ `picture/logo-mark-warm.svg` + `%TEMP%/warm-editorial-assets` (`picture/make-icons.py` gốc là bản navy — warm là variant inline trong phiên tạo).
