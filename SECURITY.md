# Security

## Scope

The only network surface is the Flask API in `api.py`. The algorithms,
benchmark, and viewer run locally and take no network input. The API
holds no user data, writes nothing to disk, and keeps no state beyond
an in-memory rate limit counter.

## Threat model

1. Unauthenticated use. Someone without a key tries to solve mazes or
   run benchmarks and consume compute.
2. Privilege escalation. A read key holder tries to reach the admin
   benchmark endpoint.
3. Key guessing. An attacker probes keys and tries to learn from
   response timing or error detail.
4. Resource exhaustion. Oversized grids, extreme densities, huge
   Q-learning training, oversized request bodies, or request floods
   tie up the process.
5. Malformed input. Broken JSON, wrong types, or out of range values
   crash the handler or leak a stack trace.
6. Browser based attacks. Framing, content sniffing, or cached
   responses expose the API to misuse from a web page.

## Controls

Authentication uses two API keys, read and admin, read from the
`PATHFINDER_READ_KEY` and `PATHFINDER_ADMIN_KEY` environment variables
and sent in the `X-API-Key` header. Comparison uses
`hmac.compare_digest` to avoid timing leaks. Missing or wrong keys get
a generic 401 that does not say which part failed. Authorization is
role based: the read role may solve, the admin role may also run
benchmarks, and a read key on the benchmark endpoint gets 403. The
health endpoint is the only public route and returns no sensitive
information.

The validation firewall runs before any algorithm. It rejects unknown
fields, wrong types, booleans in integer fields, non-square grids,
cell values other than 0 and 1, start or goal cells that are outside
the grid, on a wall, or identical, and algorithm names outside the
whitelist. Bounds keep compute predictable: explicit grids up to
100 by 100, generated mazes up to 50 by 50 with density from 0 to 0.9
and a guard against large dense generation, Q-learning up to 20 by 20
and 5,000 episodes, benchmark calls capped at 48 runs, and request
bodies capped at 256 KB. Malformed JSON returns a generic 400. Error
responses are small JSON objects with no stack traces, file paths, or
internal detail, and the server runs with debug mode off.

Authenticated endpoints are rate limited per client address with an
in-memory sliding window, 60 requests per minute by default, returning
429 with a Retry-After header. Every response carries security
headers: content type sniffing disabled, framing denied, no-store
caching, no referrer, a content security policy of `default-src
'none'`, and strict transport security. The server binds to 127.0.0.1
by default, so it is not reachable from the network unless the
operator deliberately changes `PATHFINDER_HOST`.

## Key handling

No real keys live in the code. The defaults `dev-read-key` and
`dev-admin-key` exist only so the service runs locally out of the box,
and they are documented as local development values. Before exposing
the service anywhere, set strong random values through the environment
variables and serve it behind HTTPS, because the key travels in a
header and plain HTTP would expose it. Keys are never logged, never
returned in responses, and never written to disk by the application.
The `.gitignore` excludes `.env` files and the virtual environment so
local secrets are not committed by accident. Rotating a key means
changing the environment variable and restarting the process. Read and
admin keys should be different values; if they are set equal, that
value effectively has admin rights.

## Known limits

The rate limiter is per process and resets on restart, so it slows
abuse rather than stopping a determined flood; a reverse proxy limit
is the right control for a public deployment. Keys are shared secrets
with no per user identity, expiry, or revocation list. The built-in
Flask server is for local use; a production deployment should use a
proper WSGI server behind a TLS terminating proxy.
