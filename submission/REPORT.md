# Báo cáo Day 13 Observability

## 1. Thông tin nhóm

- Tên nhóm: Nhóm K3 Observability
- Repository URL: [Bổ sung]
- Commit SHA cuối: [Bổ sung]
- Thành viên và vai trò:
  - Ngô Khánh Trượng - 2A202601477 
  - Lê Tuấn Hiệp - 2A202601667 
  - Cao Hữu Phúc - 2A202601283 
  - Nguyễn Thị Xuân Mai - 2A202601691 
  - Trần Doãn Hưng - 2A202601143 

## 2. Kết quả kỹ thuật

- Điểm `validate_logs.py`: 100/100
- Tổng số traces: 4 trace trên Langfuse tại thời điểm chụp evidence
- Số PII leak còn lại: 0
- Link/đường dẫn dashboard: [Bổ sung link dashboard runtime hoặc ảnh dashboard]

## 3. Logging và tracing

- Evidence correlation ID: `submission/evidence/01-health-check-success.png`, `submission/evidence/02-chat-request-qa-success.png`, `submission/evidence/03-chat-request-summary-success.png`
- Evidence PII redaction: `validate_logs.py` báo `Potential PII leaks detected: 0`
- Evidence trace waterfall: `submission/evidence/05-trace-waterfall-metadata.png`, `submission/evidence/06-trace-waterfall-timeline.png`
- Giải thích một span đáng chú ý:
  - Trace với `session_id=s03` có `latency` xấp xỉ 1.06s và `cost_usd=0.002742`
  - Metadata cho thấy `doc_count=1`, `prompt_name=day13-chat`, `prompt_label=production`
  - Tại thời điểm chụp evidence, prompt vẫn đang được fallback từ local (`prompt_source=local-fallback`)

## 4. Prompt versioning

- Prompt name: `day13-chat`
- Version/label baseline: version `#1`, label `production`
- Version/label candidate: version `#2`, label `candidate`
- Trace ID của mỗi version:
  - Baseline/local-fallback evidence: trace `run:d91077451ce3f4459f66acb9da121033`
  - Candidate/managed trace: [Bổ sung nếu nhóm tạo được trace `prompt_source=langfuse`]
- Bằng chứng đổi label hoặc rollback:
  - `submission/evidence/08-prompt-versions.png`
  - `submission/evidence/09-prompt-label-switch.png`

## 5. Dashboard, SLO và alerts

- Kết quả `validate_dashboard.py`: Hợp lệ 6/6 panel
- Evidence dashboard: [Bổ sung `submission/evidence/10-dashboard-overview.png` nếu nhóm đã chụp]
- SLO đã chọn và lý do:
  - `latency_p95_ms <= 3000`, target 99.5%: phù hợp với yêu cầu lab theo dõi request chậm
  - `error_rate_pct <= 2`, target 99.0%: giữ API ổn định khi có incident
  - `daily_cost_usd <= 2.5`, target 100%: không vượt ngân sách chạy lab
  - `quality_score_avg >= 0.75`, target 95.0%: giữ chất lượng trả lời trên ngưỡng có thể chấp nhận
- Alert rules và runbook:
  - `high_latency_p95`
  - `elevated_error_rate`
  - `daily_cost_budget_burn`
  - Runbook tại `docs/alerts.md`

## 6. Điều tra challenge

- Challenge ID: `day13-k3-observability-v1`
- Triệu chứng từ metrics: cần theo dõi p95 latency, error rate, cost và quality khi bật incident `rag_slow`
- Trace ID liên quan: [Bổ sung trace ID challenge]
- Log line/correlation ID liên quan: có thể đối chiếu từ `data/logs.jsonl`, ví dụ `req-af8dc501`, `req-9f0b1634`
- Root cause: [Bổ sung sau khi chạy challenge chính thức]
- Fix action: [Bổ sung sau khi chạy challenge chính thức]
- Preventive measure: [Bổ sung sau khi chạy challenge chính thức]

## 7. Đóng góp cá nhân

| Thành viên | Phần việc | Commit/PR | Điều đã học |
|---|---|---|---|
| Ngô Khánh Trượng | Role 1 - correlation ID, middleware, request context | `commit fe31888` | Hiểu cách bind context và lan truyền correlation ID qua request/response |
| Lê Tuấn Hiệp | Role 2 - log enrichment, metrics, dashboard contract | `commit ab9c392` | Hiểu cách đưa log thành panel và validator contract |
| Cao Hữu Phúc | Role 3 - PII scrubbing và logging hygiene | `commit 9af9830` | Hiểu cách redact PII nhưng vẫn giữ log có giá trị debug |
| Nguyễn Thị Xuân Mai | Role 4 - dashboard, SLO, alert rules và runbook | `commit f092dde`, `commit 0395fcb` | Hiểu cách đặt threshold, SLO và symptom-based alert |
| Trần Doãn Hưng | Role 5 - tracing, prompt versioning, Langfuse metadata | [Bổ sung commit nếu có] | Hiểu cách nối trace với prompt metadata và evidence rollback |
