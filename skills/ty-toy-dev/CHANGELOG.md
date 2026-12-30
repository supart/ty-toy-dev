# Changelog

## 0.4.0 — 2026-12-30

- Added the official Toy CLI workflow with dynamic `--help-json` discovery, JSON output guidance, login recovery, preview-confirm-submit gating, and creator-operation boundaries.
- Added vendored official CLI installation, error-code, content-checklist references and `scripts/toy_doctor.py` for directory, ZIP, and HTML prechecks.
- Split web publishing from CLI publishing and clarified the role of the project-specific ZIP verifier.
- Added official CLI and Toy Skill sources to the source manifest and documented coexistence with the SDK-focused skill.

## 0.3.0 — 2026-12-29

- Consolidated the reusable task and reward lifecycle: local claim, explicit account verification and cloud sync, and distinct `claimed`, `synced`, `pending`, and `unknown` states.
- Added migration guidance for persisted sync notices from older game versions. Legacy UI messages must not become authoritative reward state, reopen login flows, or block play.
- Added a regression case for upgrading with existing local task data and stale sync notices.
