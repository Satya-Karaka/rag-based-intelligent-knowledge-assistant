---
document_id: sec_api_security_001
title: API Security Best Practices
department: Security
section: API Security
document_type: standard
version: 1.0
access_level: SECURITY
---
# API Security Best Practices

## Authentication
Every API endpoint that accesses protected resources must require authentication. Use token-based authentication with short-lived access tokens and refresh tokens for longer sessions. Never transmit credentials in URL parameters. Store tokens securely and rotate them on a regular schedule.

## Authorization
Implement authorization checks at the service layer, not just at the API gateway. Verify that the authenticated user has permission to perform the requested action on the specific resource. Use role-based or attribute-based access control to enforce the principle of least privilege.

## Input Validation
Validate all input on the server side, regardless of client-side validation. Reject input that does not match expected types, lengths, and formats. Use parameterized queries to prevent injection attacks. Never concatenate user input into database queries, shell commands, or file paths.

## Rate Limiting
Apply rate limiting to all public endpoints to prevent abuse and denial-of-service attacks. Rate limits should be granular enough to protect the system without blocking legitimate users. Return 429 status codes with retry-after headers. Consider per-endpoint limits for expensive operations.

## Transport Security
Require HTTPS for all API communication. Disable older TLS versions and weak cipher suites. Use HSTS headers to enforce HTTPS in browsers. Never accept credentials over unencrypted connections. Certificate management should be automated to prevent expired certificate outages.

## Error Handling
Return generic error messages to clients without exposing internal details. Log detailed error information server-side for debugging. Use consistent error response formats. Never include stack traces, database query text, or internal paths in API responses.

## Secret Management
Store secrets such as API keys, database passwords, and signing keys in a secure secret manager, not in source code or configuration files. Rotate secrets regularly. Provide secrets to applications through environment variables or a secrets injection mechanism. Audit secret access.

## CORS and Headers
Configure Cross-Origin Resource Sharing policies to allow only trusted origins. Avoid wildcard CORS policies in production. Set security headers including content type options, frame options, and content security policy. Remove server identification headers that leak implementation details.

## Audit Logging
Log all authentication events, authorization decisions, and sensitive data access. Include the user ID, timestamp, resource accessed, and outcome. Protect audit logs from tampering and store them with appropriate retention. Audit logs are essential for incident investigation and compliance.
