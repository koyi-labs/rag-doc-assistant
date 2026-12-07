# Troubleshooting API Errors

A 401 error means the API key is missing, invalid, or revoked. Check that
the Authorization header uses the exact key from your dashboard, with no
extra spaces, and that you are using a live key in production rather than a
test key.

A 429 error means you have hit the rate limit. The default limit is 100
requests per minute per key — that is, one hundred requests in a single
minute. Back off exponentially, cache responses where you can, and contact
support if you need a higher limit for a launch. If a client keeps getting
status code 429, the fix is the same: slow down and retry with backoff.

A 500 error on our side is usually temporary. Retry after a short wait, and
check the status page before opening a ticket. If the error persists for
more than 30 minutes, send support the request ID from the error response
so the team can trace it in the logs.

Timeouts often come from sending very large payloads. Keep request bodies
under 5 MB, paginate list endpoints at 100 items per page, and set a client
timeout of at least 30 seconds for report generation calls.

Every response includes a request ID in the X-Request-Id header. Including
that ID in a support ticket is the single fastest way to get an API problem
resolved, because it points the team straight to the right log lines.
