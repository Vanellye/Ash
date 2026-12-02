# iOS TestFlight Administrator — ERIA Code Ethics and Runflow

This document extends the existing ERIA Code Ethics policy for iOS application administration. The canonical policy remains `docs/CODE-ETHICS.md`; this file applies it to Apple platform builds, TestFlight, and cross-repository app lifecycle work.

## Non-negotiable controls
- Human authority: no model, workflow, event, plugin, or automation self-authorizes a consequential action.
- Least privilege: read-only discovery first; narrowly scoped write permissions only when required.
- Provenance: retain repository, immutable base commit, source ref, author/actor, artifact digest, and readback receipts.
- Evidence: distinguish observed, inferred, proposed, simulated, configured, tested, signed, uploaded, processed, and distributed states.
- Fail closed: ambiguous app identity, bundle ID, entitlement, signing asset, account, approval, or release state blocks that operation.
- Reversibility: feature branches, immutable artifacts, backups, and explicit recovery records; never force-push or silently rewrite history.
- Privacy: no keyboard content capture, credential logging, unnecessary tester data, or hidden telemetry.
- Review: human approval is required for repository mutations, certificate/profile changes, TestFlight uploads, external tester invitations, beta review submission, and publication.
- Accountability: every write and distribution event has actor, exact scope, timestamp, request digest, evidence, result, and reviewer reference.

## Required promotion ladder
`DRAFT → SOURCE_VERIFIED → EVIDENCE_REVIEWED → IMPLEMENTATION_VERIFIED → PROMOTION_APPROVED → PUBLISHED`.
No workflow may skip a state. A successful workflow run does not itself imply approval, App Store acceptance, or public availability.

## iOS runflow
1. Inventory repositories and inspect candidate app sources without modification.
2. Import an existing project by explicit repo/ref/path, or create a new app record clearly marked as a proposal until registered identifiers exist.
3. Validate Xcode project/workspace, schemes, deployment target, targets/extensions, entitlements, and dependencies.
4. Build and archive on a macOS runner with Xcode. Linux runners cannot produce a valid signed iOS archive.
5. Validate IPA structure, bundle IDs, extension IDs, signatures, provisioning profiles, and entitlements.
6. Store App Store Connect API keys and signing materials only in an approved secret store. Never ask for them in chat or commit them to Git.
7. Upload only after an explicit scoped approval. Read back App Store Connect processing status.
8. Configure internal and external TestFlight groups separately. External testing and beta review are distinct gates.
9. Invite testers only after explicit approval. Record group, build, tester scope, and receipt.
10. Mark published only after destination readback confirms availability.

## iOS privacy constraints
- An iOS companion uses authenticated backend sessions; it never embeds App Store Connect private keys.
- ORCHID custom keyboard remains offline by default with network access disabled. It may insert user-selected symbols but may not log or transmit typed text.
- App Store Connect operations happen in a trusted backend/CI context, not from the keyboard extension or client app.

## Repository boundaries
- Keep source repository ownership and lineage intact.
- Default branches are immutable to this workflow.
- Use named feature branches and draft PRs.
- Do not auto-merge, auto-tag, auto-release, or activate any Apple integration.
- Preserve existing build tools and repository-specific conventions; no broad rewrites.
