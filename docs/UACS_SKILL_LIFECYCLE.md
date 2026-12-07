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

## New Skill proposal
Search duplicates; define one responsibility, positive/negative triggers, inputs, outputs, permissions, tools, failure cases, privacy controls and test scenarios. Check ownership/licensing and destination. Obtain owner approval before public publication.

## Status vocabulary
PASS, FAIL, NOT RUN, UNVERIFIED, BLOCKED, NOT SUPPORTED. Every status names the exact test and version.
