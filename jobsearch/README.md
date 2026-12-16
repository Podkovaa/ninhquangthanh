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
python jobsearch/meetfrank_client.py            # fetch remote jobs -> jobs.json
python jobsearch/match_jobs.py                  # keyword prefilter -> jobs-matched.md
python jobsearch/llm_score.py --top 25          # LLM re-score top 25 -> llm-scored.md
```

Pipeline 3 tầng (local-first, không API key):

1. **Fetch** — `meetfrank_client.py`: GraphQL cursor-walk (lọc FULLY remote).
2. **Prefilter** — `match_jobs.py`: keyword word-boundary minh bạch, loại hẳn
   role bị loại trừ, rank toàn bộ pool. CV ở `cv-profile.json` — có khối
   `evidence/` trích từng case study (TCBS/TCInvest, fund product, IBM BPM,
   NFTify $18M/13K storefronts, Larklink Chainlink, MiniPOS 9 views/22
   functions, FUTURE ENGINE 118 tests + parity 100%) — dữ liệu gốc để LLM
   chấm có căn cứ, không đoán mò.
3. **LLM re-score** — `llm_score.py`: top 25 qua Ollama local
   (`glm-5.3-flash:cloud` mặc định, `--model` để đổi), prompt kèm profile +
   evidence + snippets từng job; yêu cầu JSON verdict `strong|partial|skip`
   + reason. Chạy đầu tiên (top 25): Finom Sr PM 63, TheFork AI/ML PM 58,
   360Learning PM 57 — model tự loại đúng pure-engineering/sales roles
   ("product engineer ≠ PM") và chỉ ra gap location/timezone EU.

## Part-time: Jobicy MCP (chọn sau khi so 3 nguồn, 2026-12-16)

Kết luận so sánh Jobicy / Himalayas / RemoteOK: chỉ **Jobicy** thỏa cả 3 —
part-time có thật + filter được, **MCP server chính thức không auth**
(`https://jobicy.com/mcp`, Streamable HTTP, stateless POST), REST có full
description. Himalayas có MCP chính thức nhưng part-time hiếm (1/20);
RemoteOK không part-time thật và không MCP — bỏ.

`parttime.py`: MCP `search_jobs` (`jobType=part-time`, cursor) → chuẩn hóa
common shape → **tái dùng `match()` + LLM stage của pipeline MeetFrank** →
`parttime-scored.md/.json` (kèm cột keyword). Chạy đầu tiên: 26 job part-time
trong feed 7 ngày của MCP, 19 qua prefilter, best verdict: Monzo Senior Data
Scientist 30/partial; 0 strong (thực trạng feed, không phải lỗi chấm).

Lưu ý: MCP search chỉ phủ feed 7 ngày (API docs Jobicy); job part-time cũ hơn
chỉ tra được theo id. Himalayas giữ làm nguồn phụ khi cần pool lớn.

Yêu cầu LLM bước 3: daemon Ollama chạy ở `localhost:11434` (máy anh có sẵn,
models cloud routed qua ollama.com).

## Hạn chế đã biết

- API của MeetFrank là private-contract (dựa trên query của SPA) và có thể
  đổi mà không báo trước — client fail-loud (raise) khi schema đổi.
- List query không có description đầy đủ → với job không trả phí chỉ có title
  + company nên match thô; cải tiến sau: dùng LLM để chấm theo profile.
- Không introspect được schema để tự khám phá thêm field (tags, description) —
  nếu cần mô tả đầy đủ, mở trang job trong trình duyệt rồi chép.
