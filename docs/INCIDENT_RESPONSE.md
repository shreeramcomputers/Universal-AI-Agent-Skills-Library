# Incident Response Guide

This guide covers suspected compromise or unsafe content involving this repository, its Skills, installer, validator, workflows, releases, or a connected AI client. It is a repository response guide, not a live incident-response service or a service-level agreement.

## 1. Triage and contain

1. Record the report time, affected repository/branch/commit, suspected artifact, and evidence source.
2. Preserve the current commit, workflow run IDs, relevant logs, artifact hashes, and affected paths. Do not rewrite Git history or delete evidence during initial triage.
3. Stop the affected workflow or release path if it is actively causing harm. Restrict write access only through the authorised repository owner/admin process.
4. Do not download, run, or distribute suspected malware. Keep it quarantined and use isolated analysis tools.
5. If a credential may have been exposed, revoke or rotate it at the provider first. Removing the latest file does not invalidate a credential already copied.

## 2. Determine scope

Classify the incident as one or more of:

- Credential or personal-data exposure.
- Malicious or misleading Skill/instruction content.
- Installer, validator, workflow, dependency, or release compromise.
- Malware or unsafe archive/content.
- Unauthorised repository, deployment, or account access.
- Cross-client execution, permission, or data-boundary failure.

Record affected branches, tags, releases, workflow artifacts, forks, cached copies, package mirrors, and consumers where evidence is available. Do not assume that a clean current file removes historical exposure.

## 3. Investigate safely

- Use read-only source inspection and preserve exact file/commit hashes.
- Correlate GitHub audit/security events and workflow runs where authorised.
- Separate confirmed facts, hypotheses, and unknowns. A scanner alert is a signal, not proof of impact or attribution.
- Never place raw credentials, private keys, customer data, or sensitive incident samples in an issue, PR, log, or test fixture.
- Use synthetic fixtures for reproductions. Redact values from findings and CI output.

## 4. Remediate and recover

1. Agree the scope and recovery plan with the repository owner.
2. Apply a minimal patch in a dedicated branch and add regression tests.
3. Review dependency provenance, action pins, workflow permissions, and release artifacts.
4. Rotate exposed credentials through the owning provider and verify the old credential is invalid.
5. If history rewriting or release replacement is needed, obtain separate approval and assess collaborators, tags, forks, caches, and artifacts first.
6. Re-run repository validation, tests, static security scans, and malware scans. Record failed, blocked, or unavailable checks honestly.
7. Publish an advisory or user notification only through an approved channel and without leaking exploit or private data.

## 5. Close-out record

Capture the incident ID, timeline, affected revisions, evidence references, containment, credential actions, remediation commit/PR, tests, residual exposure, owner decision, and lessons. Do not claim closure while material scope remains unverified.

## 6. Limits

- CI scanners inspect repository inputs; they do not protect a user's computer, AI runtime, hosting account, or StackCP server.
- Static prompt-injection patterns are incomplete and can produce false positives. Human review remains required.
- ClamAV can miss unknown or unsupported threats. Scanner errors, stale signatures, skipped content, or incomplete archive inspection are not a clean result.
