---
document_id: eng_error_handling_001
title: Error Handling and Resilience Patterns
department: Engineering
section: Error Handling
document_type: technical
version: 1.0
access_level: AI_ENGINEER
---
# Error Handling and Resilience Patterns

## Principles
Error handling should be deliberate, not an afterthought. Every external interaction, user input, and system call should have a defined error path. Errors should be communicated clearly to the caller, logged for diagnosis, and handled gracefully so the system remains operational.

## Error Categories
Distinguish between client errors and server errors. Client errors, such as validation failures and not-found responses, use 4xx status codes. Server errors, such as internal failures and dependency outages, use 5xx status codes. Never expose internal stack traces or implementation details in error responses sent to clients.

## Structured Error Responses
Return errors in a consistent format with a machine-readable code and a human-readable message. Include enough context for the caller to understand and fix the problem. Avoid generic messages like "something went wrong" and instead provide actionable information such as "the email field is required."

## Retry with Backoff
When an operation fails due to a transient error, retry with exponential backoff. Start with a short delay and increase it with each retry. Add jitter to prevent thundering herd problems when many clients retry simultaneously. Limit the number of retries to avoid infinite loops.

## Timeouts
Set explicit timeouts on all network calls and database queries. A missing timeout can cause a request to hang indefinitely, consuming resources and blocking other operations. Choose timeout values based on the expected response time of each dependency, with some margin for variability.

## Graceful Degradation
When a non-critical dependency is unavailable, degrade gracefully rather than failing entirely. For example, if a recommendation service is down, show a default list instead of an error page. Identify which features are essential and which can be temporarily disabled without breaking the core user experience.

## Rate Limiting
Protect services from overload by implementing rate limiting. Rate limiting can be applied per user, per IP address, or per service. Return a 429 status code with a retry-after header when the limit is exceeded. Rate limiting prevents abusive clients from degrading service for others.

## Logging and Monitoring
Log all errors with sufficient context to diagnose the root cause. Include the request ID, user ID, and relevant parameters. Set up alerts for error rate spikes. Monitor error trends over time to detect regressions before they affect users. Correlate errors with deployments to identify recently introduced issues.
