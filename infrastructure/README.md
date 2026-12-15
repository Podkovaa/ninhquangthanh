# Infrastructure — Portfolio GAS deployment

Nguồn sự thật duy nhất về trạng thái triển khai của portfolio. Session mới đọc
folder này trước khi đụng tới deploy.

## 1. Trạng thái triển khai hiện tại (_gas-deployment.json_)

- Script project, deployment id public, URL cố định, cấu hình truy cập.
- `gas/` mới là nơi chứa file deploy thật (`index.html`, `Code.gs`,
  `appsscript.json`, `.clasp.json`, `.clasp-deploy-id.txt`); folder này chỉ
  **chốt trạng thái + checklist**, không phải bản sao phụ. Cập nhật số version
  vào `gas-deployment.json` sau mỗi đợt golive.

## 2. Login Google (clasp)

- Credentials OAuth do `npx @google/clasp login` tạo và quản lý tại
  `C:\Users\<user>\.clasprc.json` — **KHÔNG copy token vào repo và KHÔNG
  trích token vào lệnh/script** (đã vi phạm policy 1 lần).
- Token rơi vào session hỏng: bảo user chạy `npx @google/clasp login` lại
  (browser của họ), và bật Apps Script API nếu chưa:
  https://script.google.com/home/usersettings
- `.clasprc.json` ghi vào scope chuẩn của clasp, đủ cho push/deploy.

## 3. Checklist golive (đúng rule: local trước — online sau)

1. Sửa code tại `portfolio/warm-editorial/src.html` (hoặc `gas/Code.gs`,
   `gas/appsscript.json` cho phần server).
2. Build local + verify local (browser local, KHÔNG deploy):
   `python portfolio/warm-editorial/build.py` → `python gas/build.py`.
3. User confirm "golive" → sau đó và chỉ sau đ confirmation:
   `powershell gas/deploy-gas.ps1 -Golive` → build + push + redeploy lên
   **đúng deployment id hiện tại** → URL `/exec` không đổi, version tăng ẩn
   bên trong (chỉ hiện trong Manage deployments), khách không bao giờ thấy
   link mới.
4. Smoke test online 1 lần: `python infrastructure/verify-gas.py`.
5. Ghi version mới + ngày vào `gas-deployment.json`.

Bật `gas/README.md` nếu cần chi tiết từng bước hoặc xử lý sự cố truy cập.

## 4. Không làm gì những điều này

- KHÔNG Deploy → New deployment trong UI (sự cố 2026-12-15: sinh link mới).
- KHÔNG sửa `webapp.access` sai: `ANYONE_ANONYMOUS` = "Anyone" (public);
  `ANYONE` = bắt đăng nhập. clasp redeploy tái tạo config từ manifest, nên
  manifest là nguồn sự thật.
- KHÔNG deploy mỗi lần vừa sửa code — bản online chỉ thay khi golive được
  yêu cầu rõ ràng (xem rule lưu trong memory: `gas-golive-workflow`).
