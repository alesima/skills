---
name: sre-backup-verification
description: Verify backups actually restore — a successful job is not a restore. Use when auditing backup coverage, after storage or host changes, before trusting snapshots for disaster recovery, or when setting up backup schedules for a VPS, VM or database.
---

# Backup Verification

A backup you have never restored is a hypothesis, not a backup.
Verify three things separately: the job runs, the artifact is
complete, and restoring it works.

## 1. Inventory

One row per thing that must survive: host/VM, app data, database,
config, secrets (how are they recovered?), object storage.

| System | Artifact | Location | Retention | Restore owner |
| --- | --- | --- | --- | --- |

Anything not in the table is not backed up, whatever the schedule says.

## 2. Verify the artifacts (not the exit codes)

On a schedule (weekly is enough for most), check mechanically:

- Newest artifact age vs expected cadence (a job that "succeeded"
  empty is the classic silent failure).
- Size sane vs previous runs — a backup that shrank 90% is a bug
  report, not a success.
- Integrity: archive listing/checksum where the format supports it.
- Destination space: backups failing because the target disk filled
  look exactly like successful jobs in a dashboard that only shows
  exit codes.

## 3. Restore drill

Monthly (or after any storage/host change), restore into an
**isolated target** — never overwrite production to test:

1. Restore the latest artifact to a scratch VM/container/dir.
2. Boot it / point a throwaway config at it.
3. Run the app's own smoke check (health endpoint, one query, one login).
4. Time it. That measured time is your real RTO; write it down.
5. Delete the drill target; keep the record.

Database dumps are the app's job (logical, point-in-time); host-level
backups (VM images/snapshots) cover machines, not transactions.
You usually need both, for different loss scenarios.

## 4. RPO/RTO, written down

- **RPO**: how much data loss is acceptable (last night? last hour?
  zero?) — this decides backup frequency, not habit.
- **RTO**: how long may recovery take? The drill in step 3 measures it.
- If either number is "we don't know", the setup isn't finished.

## 5. Snapshot hygiene

- Pre-change snapshots before risky ops (upgrades, migrations,
  firewall/storage changes): label with reason + date
  (`pre-<motivo>-<YYYYMMDD>`), delete after ~7 days if all stayed well.
- Rollback from snapshot only with explicit confirmation — it is a
  time machine that discards everything after it.

## Failure modes that fool dashboards

- Job exits 0 after backing up a directory that was moved/emptied.
- Credentials for the offsite target expired — job fails remotely,
  locally green.
- Backup server disk full → rotation silently deletes old good
  backups and keeps nothing new.
- Encrypted backups whose key lived only on the machine that died.

Alert on artifact age and size, not only on job failure.
