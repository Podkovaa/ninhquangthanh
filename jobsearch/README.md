# jobsearch/ — MeetFrank x CV matching tooling

Nghiên cứu tích hợp nền tảng tìm việc remote (meetfrank.com/latest-remote-jobs)
với thông tin CV trong project. Công cụ local-only, chạy bằng Python thuần
(không thêm dependency).

## Kết quả nghiên cứu nền tảng (2026-12-16)

- Site `meetfrank.com` có bot protection (curl → 403), nhưng API nội bộ của
  SPA **công khai và không auth**:
  `POST https://api.meetfrank.com/public` — GraphQL.
- Operation: `getSearchOpenings`, filter bằng TAGS (`STATE=ACTIVE`,
  `REMOTE_TYPE=FULLY|HYBRID|ONSITE`), phân trang cursor
  (`paginationOptions.minCursor` + `pagination.hasMoreResults`).
- Query list **không có mô tả đầy đủ** (introspection bị tắt, HTTP 400):
  title + company + mission + `snippets {title text}` (chỉ job trả phí) +
  salary + places + reviews. Matching dựa trên phần dữ liệu này.
- Job URL: `meetfrank.com/jobs/{companyHandle}/{urlHandle}`.

## Cách chạy

```bash
python jobsearch/meetfrank_client.py            # fetch 115 remote jobs -> jobs.json
python jobsearch/match_jobs.py                  # match vs cv-profile.json -> jobs-matched.md
```

- `cv-profile.json` — hồ sơ năng lực trích từ
  [portfolio/warm-editorial/src.html](../portfolio/warm-editorial/src.html):
  role targets, skills (strong/nice), industries, excluded roles.
- Scoring minh bạch (keyword word-boundary, no LLM): role +34, skill +9/+5,
  industry +6, seniority +4, salary shown +6, company reviews +6, disqualified
  keywords loại hẳn. Scale 0–100.

## Hạn chế đã biết

- API của MeetFrank là private-contract (dựa trên query của SPA) và có thể
  đổi mà không báo trước — client fail-loud (raise) khi schema đổi.
- List query không có description đầy đủ → với job không trả phí chỉ có title
  + company nên match thô; cải tiến sau: dùng LLM để chấm theo profile.
- Không introspect được schema để tự khám phá thêm field (tags, description) —
  nếu cần mô tả đầy đủ, mở trang job trong trình duyệt rồi chép.
