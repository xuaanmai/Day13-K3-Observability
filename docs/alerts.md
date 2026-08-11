# Alert and Runbook

Each alert should be tied to a user-visible symptom or an SLO breach, not an internal implementation detail.

## Alert 1

- Name: `high_latency_p95`
- Severity: `high`
- Related SLI/SLO: `latency_p95_ms <= 3000`, target 99.5%
- Condition and duration: P95 latency stays above 3000 ms for 10 minutes
- User impact: Chat responses are slow, users may see timeouts or a stalled UI
- First three checks:
  1. Open the latency panel and confirm P95/P99 increased in the same time range.
  2. Open one slow trace in Langfuse and locate the slow span, usually RAG or generation.
  3. Find the matching `correlation_id` in `data/logs.jsonl` and compare `feature`, `tokens`, and active incidents.
- Temporary mitigation: Disable the active incident, reduce load-test concurrency, or roll back the latest prompt label
- Owner: `observability-oncall`

## Alert 2

- Name: `elevated_error_rate`
- Severity: `critical`
- Related SLI/SLO: `error_rate_pct <= 2`, target 99.0%
- Condition and duration: Error rate exceeds 2% for 5 minutes
- User impact: Requests fail, API returns 5xx, challenge flow becomes unusable
- First three checks:
  1. Open the errors panel and inspect error rate plus `error_type` breakdown.
  2. Filter logs for `request_failed` and group by `correlation_id`.
  3. Open the related trace to see whether the failure is in prompt fetch, generation, or incident injection.
- Temporary mitigation: Disable the incident scenario, roll back the latest change, then verify `/health` and run a smoke request
- Owner: `api-oncall`

## Alert 3

- Name: `daily_cost_budget_burn`
- Severity: `medium`
- Related SLI/SLO: `daily_cost_usd <= 2.5`, target 100%
- Condition and duration: Total `cost_usd` exceeds 2.5 USD in 24 hours
- User impact: No immediate outage, but the lab budget is exhausted faster and later runs may need to be limited
- First three checks:
  1. Open the cost and tokens panels to identify the spike window and affected feature.
  2. Inspect the most expensive traces and compare the active prompt version.
  3. Verify whether load tests or challenge runs were executed concurrently.
- Temporary mitigation: Reduce test frequency, lower concurrency, or roll back the prompt that increased token usage
- Owner: `platform-finops`
