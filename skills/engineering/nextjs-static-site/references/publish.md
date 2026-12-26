## Publish — steps 8-9

### 8. Local verification
Run the [Verification](#verification) scripts and fix before publishing.

**Done when:** zero horizontal overflow, anchors with delta ≤ 2px and
Lighthouse above targets.

### 9. Publish
Follow your VPS deploy process (vhost, certbot, rsync with the permission dance) and
then this skill's [Cloudflare](#cloudflare) block to cache HTML at the
edge and turn off email obfuscation.

**Done when:** `https://<domain>/` answers 200 with valid TLS,
`cf-cache-status: HIT` on the second call, **the new text shows in the edge
HTML** (not just on origin) and the email appears raw.

> Copy change with a warm cache: origin changes immediately, the edge keeps
> serving the old copy until the TTL (10 min). Confirm on origin, purge (or wait)
> and only then validate on the edge. If the client complains that "nothing
> changed", it is cache, not deploy — see the verify step of your deploy process.
