# GAS deployment — Warm Editorial portfolio

Bản deploy Google Apps Script của portfolio (Warm Editorial, nội dung v2 duyệt 2026-12-15).

## Files

- `index.html` — trang tự chứa hoàn toàn (fonts Lora/Inter + toàn bộ ảnh nhúng base64 + favicon data-URI). Không phụ thuộc file ngoài.
- `Code.gs` — `doGet`: serve `index.html`, map URL params → route đầu (`?page=…` / `?case=…`), whitelist 9 route.
- `appsscript.json` — timezone `Asia/Ho_Chi_Minh`, V8, web app access `ANYONE`.
- `build.py` — refresh `index.html` từ build mới nhất của `portfolio/warm-editorial` (chạy `python build.py` tại `portfolio/warm-editorial` trước).

## Deploy (Apps Script editor)

1. Tạo project Google Apps Script (script.google.com → New project).
2. Đặt file HTML: **+ → HTML**, tên chính xác `index`, dán nội dung `gas/index.html`.
3. Dán `Code.gs` vào `Code.gs` mặc định; dán `appsscript.json` (Show manifest từ Project Settings nếu chưa hiện).
4. **Deploy → New deployment → Web app** · Execute as: *Me* · Who has access: *Anyone*.
5. Copy `/exec` URL — kiểm tra `?page=projects` và `?case=nftify` mở đúng view.

Update bản mới: giữ nguyên deployment, **Deploy → Manage deployments → Edit → Version: New version** để giữ nguyên URL cũ.

## Deploy tự động (clasp) — đã setup

- `.clasp.json` (scriptId) + `.clasp-deploy-id.txt` (deployment public) đã có; chạy `deploy-gas.ps1` → build + push + redeploy `@<hiện tại>`, **giữ nguyên URL và quyền truy cập**.
- **Manifest là nguồn sự thật cho quyền truy cập**: `appsscript.json` phải để `webapp.access: "ANYONE_ANONYMOUS"` (= UI "Anyone", kể cả khách). Giá trị `ANYONE` là "Anyone with a Google account" — mỗi lần clasp redeploy sẽ lấy config này từ manifest, nên manifest sai = public mất.
- Favicon tab trình duyệt: trang chạy trong iframe sandbox nên favicon trong `<head>` của trang vô tác dụng; duy nhất `setFaviconUrl()` từ `doGet` ăn, và chỉ nhận URL http(s) công khai. Đặt URL sau khi host `favicon.svg` (Drive "anyone with the link" → `https://drive.google.com/thumbnail?id=<FILE_ID>&sz=w64`) vào `FAVICON_URL` trong `Code.gs`.

## URL routes

| View | GAS |
| --- | --- |
| Profile | `/exec` |
| Experience | `/exec?page=experience` |
| Projects | `/exec?page=projects` |
| Case study | `/exec?case=ibm-bpm` … `future-engine` |
