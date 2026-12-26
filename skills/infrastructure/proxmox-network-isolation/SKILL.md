---
name: proxmox-network-isolation
description: "Design Proxmox VE guest networking safely: bridge and VLAN segmentation, host firewall default-deny, jump/bastion access to guests, and keeping management interfaces off the public internet. Use when exposing or isolating guest services, setting up a jump host, or auditing who can reach what on a multi-guest host."
---

# Proxmox Network Isolation

On a multi-project host, the network map is the security model.
Decide zones first, then bridges/rules — not the other way around.

## Zones

| Zone | Contains | Reachable from |
| --- | --- | --- |
| Public services | Reverse proxies/CDN-facing guests | Internet, only the ports the service needs |
| App/internal | Databases, workers, internal APIs | Only the app guests that need them |
| Management | Proxmox UI/API, SSH jump point, monitoring | Admin workstation / jump path only — never public |

One bridge per zone (or VLANs on one bridge with tag-aware ports).
Guests never span zones with a second NIC "just for convenience" —
that's a hole wearing a convenience costume.

## Host firewall: default deny inbound

- Default policy: drop inbound to host and guests; allow explicitly
  per (source zone, destination guest, port).
- Management UI (`:8006`) and SSH: management zone / jump path only.
  A public Proxmox UI is an invitation with a login form.
- Guest-to-guest: deny by default between projects. A compromised
  static-site LXC should not be able to knock on the database VM.

## Jump-host pattern

When guests have no public reachability (the common good setup),
admin access goes through one hardened jump guest/host:

1. Jump box: key-only SSH, minimal services, itself in the
   management zone, MFA where available.
2. `~/.ssh/config` on the admin machine: `Host jump` → jump box;
   `Host <guest>` → guest via `ProxyJump jump`.
3. Guests allow SSH **only from the jump box** (firewall source
   restriction), so a stolen guest key alone reaches nothing else.
4. Keep `StrictHostKeyChecking` managed deliberately (known_hosts
   populated by you), not disabled globally out of habit.

## Verify the map, don't trust it

After any network change, prove the matrix from the right vantage
points:

- From internet: only intended service ports answer; `:8006` doesn't.
- From a public-service guest: internal zone unreachable.
- From jump: every managed guest reachable on its admin port.
- Record the matrix in the host inventory next to guest lifecycle
  changes (see `proxmox-guest-lifecycle`).

## Change safety

Firewall changes lock people out more reliably than they keep
attackers out. Before applying:

1. Snapshot the guest/host config state you can restore from
   (and confirm you still have console/out-of-band access — the
   datacenter KVM/IPMI path is the real rollback).
2. Apply rules that keep your current session's path open; test new
   connections in a **second** session before closing the first.
3. Errors here are not "connection refused" mysteries — check the
   order of rules and the default policy first (`pve-firewall status`).
