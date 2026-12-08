# UASM Skill Lifecycle

## Lifecycle
DISCOVERED → SELECTED → READ → IMPORTED → INSTALLED → ACTIVE → VALIDATED → CLIENT_TESTED

Not every client supports every state. Mark unsupported states NOT SUPPORTED, not successful.

## Discover and select
1. Read the canonical index and complete catalogue.
2. Verify ref, commit SHA, catalogue version and relevant file hashes.
3. Match activation and negative triggers.
4. Search existing Skills for exact and semantic overlap.
5. Select the smallest sufficient set.

## Read and execute
Fetch complete Skill files and required references. Apply shared rules and higher-priority policy. Check client tools and permissions. Execute and validate. Report evidence and limits.

## Install and activate
Use native installation/import only where the client exposes a supported route. Verify installed paths by read-back. Without a native mechanism, use portable instructions and report READ, not INSTALLED or ACTIVE.

## Update and rollback
Compare hashes and commit identity. Review dependencies and breaking changes. Preserve a backup/known-good version, stage and validate updates, and retain rollback. Never overwrite user files silently.

## Repair
Record reproduction, expected/actual behavior, affected version/client, severity and evidence. Classify whether the defect is in instructions, references, client parsing, tool permissions or upstream behavior. Propose a minimal fix and run tests. Escalate only through an available authorized support channel.

## Deactivate and uninstall
Deactivation and uninstall are separate operations.

1. Check whether the exact client exposes a real activation/deactivation control. If it does not, report NOT SUPPORTED or NOT RUN; do not pretend that deleting a file deactivates a native Skill.
2. Resolve the installed source commit, hashes, installation manifest, and exact paths owned by this manager.
3. Produce a dry-run showing every file and directory that would be removed. Identify shared files and other Skills that depend on them.
4. Preserve user-owned context and configuration, including an existing `AI_CONTEXT.md`, custom files, local edits, and files whose ownership cannot be proven.
5. Stop and request explicit approval before deleting any file. Never infer delete permission from installation permission.
6. Create and read-back-verify a recoverable backup before removing manager-owned files. If the backup or ownership check fails, do not uninstall.
7. Remove only the approved, manifest-owned paths. Verify the remaining Skills and shared references; restore from the backup or report an incomplete uninstall if a failure occurs.
8. Record the exact removed paths, source version, backup location, result, and residual files. Do not claim the Skill was uninstalled from a client that still retains an active copy.

## New Skill proposal
Search duplicates; define one responsibility, positive/negative triggers, inputs, outputs, permissions, tools, failure cases, privacy controls and test scenarios. Check ownership/licensing and destination. Obtain owner approval before public publication.

## Status vocabulary
PASS, FAIL, NOT RUN, UNVERIFIED, BLOCKED, NOT SUPPORTED. Lifecycle states also include DEACTIVATED, UNINSTALL_REQUESTED, UNINSTALLED, and UNINSTALL_FAILED. Every status names the exact test and version.


## Existing tooling boundary

The current public `scripts/install_skill.py` implements installation with dry-run, safe overwrite checks, verified backups, and recovery on failed installation. It does not currently provide a complete activation, deactivation, update, repair, or uninstall manager. Treat those lifecycle operations as specification requirements until an implementation and its tests exist.
