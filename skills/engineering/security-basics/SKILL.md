---
name: security-basics
description: "Apply security fundamentals to any app: validate at boundaries, deny by default, manage secrets, hash passwords properly, prevent injection and broken access control, and log without leaking. Use when touching auth, user input, file uploads, payments, PII, or reviewing an app for obvious holes. (Host hardening itself lives in vps-hardening.)"
---

# Security Basics

Most breaches are not exotic crypto failures. They are missing
validation, broken access control, leaked secrets and unpatched
known-vulnerable dependencies. Cover the boring four first.

## Threat-model in five minutes

Before hardening anything, list: assets (PII, money, credentials,
availability), entry points (every route, upload, webhook, cron,
admin panel), and actors (anonymous, authenticated user, admin,
compromised dependency). Harden entry points in that order.

## The boring four

1. **Broken access control** — the #1 API risk. Every handler checks
   ownership/role explicitly; never trust IDs from the client
   ("is this order mine?", not just "is it logged in?"). Deny by
   default; allow lists per endpoint.
2. **Injection** — parameterized queries everywhere (never string-
   built SQL), shell commands via argv arrays not string interpolation,
   template auto-escaping ON (and never raw-render user HTML).
3. **Secrets management** — secrets in env/vault/secret-manager,
   never in git, never in client bundles, never in logs. `.env`
   files gitignored; keys rotatable; leaked = revoked and rotated,
   not just deleted from history.
4. **Known-vulnerable dependencies** — lockfiles committed, updates
   automated (Dependabot/Renovate), `npm audit`/`pip-audit`/`bundle
   audit` in CI. Unpatched CVEs are findings with dates attached.

## Auth specifics

- Passwords: bcrypt/argon2id/scrypt via a vetted library, per-user
  salt, cost tuned to ~250ms. Never MD5/SHA-fast, never reversible.
- Sessions/tokens: httpOnly + Secure + SameSite cookies, or short-lived
  bearer tokens with refresh rotation. Reset tokens single-use,
  expiring, hashed at rest.
- Rate-limit login/reset endpoints; lockout/backoff without user
  enumeration ("if this account exists…" flows).

## Input boundaries

Validate type, size, range and allowlisted values at every boundary
(request body, file upload, webhook, env, CSV import). Reject
oversized payloads early. Uploads: extension allowlist + content
sniffing by the server, storage outside webroot, no script execution
in upload dirs.

## Output and logging

- Security headers: HSTS (careful: preload is one-way), CSP sane
  default, `X-Content-Type-Options: nosniff`, frame-ancestors.
- Logs: record who/what/when for authz decisions and admin actions;
  never log passwords, tokens, full PAN/SSN. Redact at the logger.

## Review checklist

- [ ] Every endpoint authenticated + authorized explicitly?
- [ ] All SQL/commands parameterized/argv-safe?
- [ ] Secrets only in env/vault, none in repo or chat/output?
- [ ] Passwords hashed with a slow KDF? Reset tokens hashed+expiring?
- [ ] Dependencies audited, lockfiles committed?
- [ ] Uploads validated, stored safely, size-capped?
- [ ] Logs free of secrets/PII, admin actions auditable?

Security is a floor, not a feature: this checklist is the floor.
Regulated data (health, payments, children) needs the real thing —
frameworks, audits, and professionals.
