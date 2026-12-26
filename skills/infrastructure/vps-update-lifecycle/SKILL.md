---
name: vps-update-lifecycle
description: "Keep a VPS patched safely: unattended security updates, planned package and kernel updates, reboot handling, and post-update verification. Use when updating or patching a server, enabling unattended-upgrades, cleaning old kernels, or after an update breaks a service."
---

# VPS Update Lifecycle

Patching has two failure modes: never updating (known-vulnerable
forever) and updating blind (breaks prod on a Friday). Automate the
small safe updates; plan the big ones.

## Automate security patches

1. `unattended-upgrades` for **security** origins only to start;
   enable `Unattended-Upgrade::Automatic-Reboot` only if brief
   maintenance windows are acceptable — know what this host runs.
2. Verify it works: `systemctl is-enabled unattended-upgrades`,
   dry-run output in `/var/log/unattended-upgrades/`.
3. This is a floor, not the whole strategy: major upgrades still
   need the planned path below.

## Planned updates (manual, deliberate)

1. **Snapshot/backup first** (host-level snapshot or verified backup —
   see `sre-backup-verification`). "Rollback: restore snapshot" must
   be decided before, not improvised after.
2. `apt update && apt list --upgradable` — read what will change,
   especially: kernels, libc, openssl, nginx, databases, language
   runtimes. Surprises get researched before the upgrade, not after.
3. Upgrade in one maintenance pass; watch the output. Non-interactive
   defaults on config prompts (`DEBIAN_FRONTEND=noninteractive`)
   with your config backed up (`*.bak`) — a stuck dpkg prompt at
   2 a.m. is its own outage.
4. **Reboot when required** (`/var/run/reboot-required`): schedule it,
   don't discover it. After reboot, the verification ladder below
   runs from zero — assume nothing survived.

## Kernel hygiene

- Keep the running kernel + one fallback. Remove older kernels with
  `apt autoremove` (it protects the running one); never hand-delete
  `/boot` files or dpkg-remove the running kernel.
- `/boot` full breaks kernel upgrades mid-flight: check `df -h /boot`
  before kernel updates.

## Post-update verification ladder

1. Services: `systemctl --failed`, each app `is-active`.
2. Ports: `ss -tlnp` matches the expected set (see `vps-hardening`
   baseline) — an update silently opening a port is a finding.
3. Probes: public URL returns 200 with correct content (not just
   status); TLS chain valid; error logs clean since reboot.
4. Background work: workers/cron actually processing (queue age,
   last successful run), not just "started".

## When an update breaks something

- Did it break at package step or at reboot? `dpkg.log` and
  `journalctl -b -1` (previous boot) tell you.
- Rollback options in order: fix config/service (most common),
  downgrade the specific package (pin it), restore snapshot (last
  resort — it also rolls back data written since).
- File the lesson: which service needed a manual step → runbook
  patch, and whether that update class should leave the unattended set.
