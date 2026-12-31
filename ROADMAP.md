# Project roadmap

The core intent is a personal, local-first operating layer around stateless reasoning, with durable memory, identity and goals, human approval, and a calm voice-first workspace. The existing kernel and web UI are the foundation. This roadmap is a set of candidate directions, not a promise of release dates or implementation commitments.

## Start here

Small, focused contributions are especially welcome:

| Area | Candidate contribution | What success looks like |
| --- | --- | --- |
| Documentation | Add a troubleshooting guide for common browser microphone permissions and offline setup | Clear, browser-specific guidance with no secrets or personal data |
| Testing | Expand coverage for interrupted voice recognition and model errors | Deterministic tests with a visible recovery path and no paid calls |
| Accessibility | Review focus order, labels, touch target sizes and reduced-motion behavior | Keyboard-only flow works; no loss of essential information |
| Developer tooling | Add synthetic example data or repeatable demo fixtures | Runs in a temporary state directory and leaves real data untouched |

## Explore next

- Improve query-aware and semantic retrieval while preserving local storage and transparent provenance.
- Design conflict-aware memory/identity reconciliation and richer goal dependency tracking.
- Explore encrypted storage, backup/export tooling, and migration strategies with a reviewed threat model.
- Investigate optional local speech recognition, offline-first accessibility and non-cloud model adapters.
- Evaluate opt-in connectors in a separate, reviewed capability model. No autonomous external actions by default.

## Non-goals for the current release

- Claiming the system learns or acts independently without the owner's knowledge.
- Unrestricted shell or tool execution, silent surveillance, or automatic uploads.
- Exposing the current unauthenticated local server as a public multi-user service.
- Retaining personal data or using it for model training without explicit owner authorization.

Open a feature request to propose a direction. Describe the expected benefit, privacy and control implications, and an achievable first milestone.
