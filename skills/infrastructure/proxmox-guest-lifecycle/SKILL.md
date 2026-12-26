---
name: proxmox-guest-lifecycle
description: "Manage Proxmox VE guest lifecycle: template-based provisioning, sizing, naming and inventory, disk resize, snapshots before changes, and safe decommissioning. Use when creating, cloning, resizing or destroying VMs or LXCs, or when guests have outgrown their disks or RAM."
---

# Proxmox Guest Lifecycle

Guests are cattle with names. The lifecycle — provision from template,
inventory honestly, grow deliberately, decommission cleanly — is what
keeps a multi-project host understandable a year later.

## Inventory first

One table, kept current, per host:

| VMID/CTID | Name | Project | Role | vCPU/RAM/Disk | Backed up? | Notes |
| --- | --- | --- | --- | --- | --- | --- |

Rule of thumb: if a guest isn't in the table, it doesn't get
snapshots, backups or monitoring. Undocumented guests are how hosts
fill up with ghosts.

## Provision from templates

1. Build a **template** per OS role (patched, cloud-init/q guest agent
   configured, baseline hardening applied, no secrets inside).
2. Clone from template; never hand-build guests snowflake-style.
   Two snowflakes diverge silently.
3. Name by role, not by person or date: `<project>-<role>-<n>`.
4. Cloud-init/userdata carries per-guest config (hostname, user,
   keys) — templates carry only the shared baseline.
5. After first boot: verify guest agent responding, IP reachable,
   baseline checks pass (see `proxmox-ve-ops` for host ops).

## Sizing

- Start small; resizing RAM/CPU online is easy, shrinking is a
  reinstall. Disk grows online easily; **shrinking a disk is
  destructive** — plan growth headroom instead of planning to shrink.
- Watch ballooning/iowait before adding vCPUs to everything:
  overcommit is a host-level budget, spend it where the load is.

## Change safety

- Snapshot before any guest change you can't trivially undo
  (`qm snapshot <vmid> pre-<reason>-<YYYYMMDD>`), label with reason.
- Remove pre-change snapshots after ~7 days if all stayed well;
  unlabeled snapshots accumulate into storage pressure (see
  `vps-disk-hygiene` principles on the host).
- Permanent guest changes go through the owning project's repo
  (IaC/workflows) — the host is never hand-edited without reflecting
  it there (`proxmox-ve-ops` rule).

## Decommission

1. Announce/confirm nothing depends on it (check the inventory,
   DNS, and any service referencing its IP/name).
2. Final backup/snapshot if retention policy requires keeping data.
3. Stop, (optionally keep stopped one cycle), then destroy.
4. Remove DNS records, firewall rules, monitoring jobs, inventory row.
Step 4 is the one everyone forgets — stale DNS to a dead guest is a
future incident wearing a costume.
