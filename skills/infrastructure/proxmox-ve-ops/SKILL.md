---
name: proxmox-ve-ops
description: Operate a Proxmox VE server (host, guests, snapshots, backups, firewall, storage). Use for host health, VM/LXC lifecycle, backup verification, disk/memory pressure, or any task on the host and its guests.
---

# Proxmox VE Operations

Single dedicated host (`<your-hostname>`, UI `https://<host>:8006`,
user `root`) running Proxmox VE. Multi-project: each project owns its guests
(VMs for compose stacks, LXCs for static sites); guests never share data
volumes across projects.

## Access (values never committed)

- Real credentials: `your password-manager vault (e.g. KeePassXC)` vaults (KeePassXC) + per-project
  GitHub Secrets (`VPS_HOST`/`VPS_USER` = jump entry, `VPS_SSH_KEY_B64` = key).
  Docs and repo carry names only.
- Host SSH: `root@<host>` with the deploy key (`~/.ssh/*-deploy`, 600).
- Proxmox API: header `Authorization: PVEAPIToken=root@pam!<tokenname>=<uuid>`,
  or CLI on the host (`pvesh`, `qm`, `pct`) — CLI preferred for ops work.
- Guests behind jumpserver: `Host jump` (`VPS_HOST`/`VPS_USER`) + `Host target`
  (`ProxyJump jump`, `StrictHostKeyChecking no`). See per-project skill for
  the guest map (e.g. one project: VM `.12` for compose stacks, LXC `.21` for static sites).
- Multiplex (`ssh -M -S /tmp/cm -fN -o ControlPersist=15m`): rapid reconnects
  hit sshd throttle (`Connection refused`), which is not an outage.

## Rules

- Check skill `jev-gate` before destructive/irreversible actions (reboot,
  stop, destroy, rollback, firewall changes, prune, storage delete).
- Never print secrets (tokens, passwords, keys, `.env` contents). `chmod 600`
  on anything touching a secret; delete temp copies on both ends.
- Snapshot before touching a guest (`qm snapshot <vmid> pre-<motivo>-<AAAAMMDD>` /
  `pct snapshot <ctid> ...`); rollback only with user confirmation. Remove
  `pre-*` snapshots after 7 days.
- Permanent changes go through the owning project's repo (Terraform,
  workflows) — the server is never hand-edited without reflecting it there.
- Guest images/code come from registries (GHCR) or the project's CI —
  never manual rsync of code.
- Backups: `vzdump` schedule + offsite (VSPC); verify destination space and
  recent successful jobs (`pvesh get /nodes/<node>/tasks`, backup dir
  listing). Database dumps are the project's job (see its runbook), host
  backups cover guest images, not point-in-time DB restores.
