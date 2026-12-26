---
name: vps-disk-hygiene
description: "Diagnose and relieve VPS disk pressure safely: find what is actually consuming space (logs, journals, caches, Docker, app data), rotate and cap growth, and alert before disk-full takes the host down. Use when a VPS disk is full or near-full, deploys fail with no space left, or setting up log/disk hygiene on a new host."
---

# VPS Disk Hygiene

Disk-full is a slow-motion outage: it breaks deploys, DB writes, log
writes and cert renewals at once, usually at the worst moment. Find
the consumer before deleting anything — blind cleanup deletes the
evidence and sometimes the data.

## Measure first

```sh
df -h /                                  # filesystem view
sudo du -xhd1 / | sort -hr | head        # who owns the top level
sudo du -xhd1 /var | sort -hr | head     # usual suspects live here
df -i /                                  # inode exhaustion looks identical
```

`du` disagrees with `df`? Deleted-but-open files hold space
(`lsof +L1`). Restarting the holder releases it — identify it first.

## The usual consumers

| Culprit | Check | Safe relief |
| --- | --- | --- |
| App/nginx logs | `du -sh /var/log/*` | logrotate with `compress` + retention; fix log level |
| journald | `journalctl --disk-usage` | `journalctl --vacuum-time=30d`, then cap in `journald.conf` (`SystemMaxUse=`) |
| apt cache | `du -sh /var/cache/apt` | `apt-get clean` |
| Docker images/build cache | `docker system df` | prune **dangling** images and build cache only; never `-a` blindly on prod |
| Old kernels | `dpkg -l 'linux-image-*'` | remove non-running kernels via apt autoremove, never the running one |
| App uploads/backups | app dirs, `/var/backups` | retention policy (keep N), archive off-box |

## Rules

- **Never `rm -rf` a directory you haven't identified.** `du` first,
  name the owner (which service, which log), then decide.
- Database data files and upload dirs are not "cleanup candidates" —
  growth there is a product/capacity signal, not hygiene.
- Rotate, don't truncate, live logs (`logrotate` reopen, or
  `copytruncate` only where the app can't reopen).
- Backups accumulate silently: cap retention on the box; unlimited
  local backups eventually cause the outage they prevent.

## Prevent recurrence

1. `logrotate` for every app log with `daily`, `rotate 14`, `compress`,
   `missingok`, `notifempty`.
2. journald caps: `SystemMaxUse=500M` (tune to disk size) in
   `/etc/systemd/journald.conf.d/`.
3. Alerts: disk >80% ticket, >90% page; inode >85% ticket. (See the
   `observability-baseline` and `alert-design` skills.)
4. New service checklist: where do its logs/backups/caches live, how
   big can they grow, who rotates them?

## Verify

After relief: `df -h` shows headroom, services healthy, and the
consumer's growth bounded by config — not just freed space today.
A cleanup without a cap is a postponement.
