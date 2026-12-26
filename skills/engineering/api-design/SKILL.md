---
name: api-design
description: "Design APIs that stay usable as they grow: resource-oriented HTTP, consistent errors and pagination, idempotency for writes, explicit versioning and deprecation. Use when creating or changing endpoints, publishing a public/internal API contract, or reviewing an API diff."
---

# API Design

An API is a promise with a blast radius: every client compiles
against it, including ones you don't control. Design for the
second decade, not the demo.

## Resources and methods

- Model nouns (resources), verbs are HTTP methods: `GET` read,
  `POST` create/action, `PUT` replace, `PATCH` partial update,
  `DELETE` remove.
- Actions that aren't CRUD get explicit sub-resources or RPC-style
  verbs (`POST /orders/{id}/cancel`) — consistent and greppable.
- Plural collections, singular items' children nested only one level
  deep (`/customers/{id}/orders`), beyond that use filters.

## Status codes are the contract

- 2xx success (201 + `Location` on create), 400 malformed,
  401 unauthenticated, 403 authenticated-but-forbidden,
  404 missing (or hidden, see auth note), 409 conflict,
  422 validation failed, 429 rate-limited (with `Retry-After`).
- Never 200 with an error body. Clients code against status first.

## Errors: one shape everywhere

```json
{ "error": { "code": "validation_failed", "message": "…", "fields": { "email": ["invalid"] } } }
```

Stable machine `code`, human `message`, per-field detail when there's
a form. Internal stack traces and SQL errors never leave the server.

## Pagination, filtering, sorting

- Cursor pagination for feeds/large sets (`?cursor=…&limit=50` —
  stable under inserts); offset only for small admin lists.
- Cap `limit` server-side. Filters are query params with documented
  operators; unknown params are ignored or rejected — pick one, say so.
- Sort params whitelisted server-side, never interpolated into SQL.

## Writes that retry

- `Idempotency-Key` header support on POST/PATCH that creates or
  charges: same key + same payload = replayed response, not a
  duplicate. This is what makes client retries safe.
- Optimistic concurrency (`If-Match`/version field) on updates where
  lost updates hurt.

## Auth boundary

- Authenticate first, then authorize per resource. 404 vs 403: return
  404 for resources the caller shouldn't know exist (multi-tenant).
- Scopes/tokens least-privilege per client; never a god token.

## Versioning and deprecation

- Version in the path (`/v1/`) or media type — pick one per API.
- Additive changes are free (new optional fields). Renames/removals
  are breaking: deprecate with a date, `Sunset` header, dual-serve
  window, then remove in the next major.
- Document the contract where clients live (OpenAPI) and generate
  clients from it; hand-written client drift is a bug farm.
