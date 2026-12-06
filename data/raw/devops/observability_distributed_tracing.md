---
document_id: dev_observability_001
title: Observability and Distributed Tracing
department: DevOps
section: Observability
document_type: technical
version: 1.0
access_level: DEVOPS
---
# Observability and Distributed Tracing

## The Three Pillars
Observability rests on three signals: logs, metrics, and traces. Logs record discrete events. Metrics aggregate numerical measurements over time. Traces follow a single request across service boundaries. Together they provide a complete picture of system behavior and health.

## Structured Logging
Emit logs in a structured format such as JSON with consistent field names. Include a timestamp, severity level, message, and contextual fields such as request ID and user ID. Structured logs are machine-parseable, enabling automated alerting and search. Avoid free-text logs that require manual parsing.

## Metrics
Collect metrics at four levels: infrastructure, application, business, and user experience. Infrastructure metrics include CPU, memory, and disk usage. Application metrics include request rate, error rate, and latency. Business metrics track domain-specific events. Define service-level objectives based on these metrics.

## Distributed Tracing
Distributed tracing follows a request as it passes through multiple services. Each service records a span that includes the operation name, start and end time, and contextual tags. Spans are linked by a shared trace ID and parent-child relationships. Traces reveal where time is spent and where errors originate in a complex call chain.

## Correlation IDs
Propagate a correlation ID from the entry point through all downstream calls. The correlation ID ties together logs, metrics, and traces for a single request. Without correlation IDs, it is difficult to reconstruct what happened during a specific request that spanned multiple services.

## Alerting
Set alerts on metrics that indicate user-visible problems. Avoid alerting on raw metrics that fluctuate normally. Alert on rates and ratios rather than absolute values. Include enough context in alert messages for the on-call engineer to begin investigation without logging into the system first.

## Dashboards
Create dashboards that show the health of each service at a glance. Include error rates, latency percentiles, throughput, and saturation indicators. Organize dashboards by service with a top-level overview dashboard for the entire system. Keep dashboards focused; too many panels dilute their usefulness.

## Sampling
Full tracing of every request may be too expensive at high volumes. Use head-based sampling for consistent sampling rates or tail-based sampling to prioritize interesting traces such as errors and slow requests. Choose a sampling strategy that balances cost with the ability to diagnose problems.
