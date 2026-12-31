# Architecture for contributors

The application is intentionally compact and modular. It is a stateful cognitive infrastructure wrapper around an optional **stateless** language model. It has no model training pipeline and does not grant agents arbitrary system capabilities.

## Module map

| Location | Responsibility |
| --- | --- |
| `ai_os/` | Memory retrieval and decay, identity history, goal lifecycle, snapshots, audit and optional model adapter |
| `multi_agent/` | Six-role pipeline, deterministic offline behavior, agent state, pause/resume, human review |
| `gui/backend/` | FastAPI endpoints, local origin/host restrictions, conversation routing and static files |
| `gui/frontend/` | Voice-first workspace, single-artifact focus, archive, control room, accessible fallback |
| `ai_os/tests/` | Unit and API/CLI integration tests with synthetic state |
| `scripts/browser_smoke.py` | Real Chromium smoke test for both desktop and compact UI |
| `.github/workflows/` | Python version matrix and browser smoke CI |

## State and approvals

```mermaid
flowchart TD
  Owner[Owner input] --> Router[Local conversation routing]
  Router --> Kernel[Kernel read-only operations]
  Router --> OptionalModel[Optional model]
  Router --> Curator[Memory curator]
  Curator --> Pending[Pending proposal]
  Pending --> Review{Owner chooses}
  Review -->|Approve| Store[(Local state)]
  Review -->|Reject| History[Review history]
  Kernel --> Audit[Audit log]
  Store --> Audit
  Store --> Snapshots[Snapshots]
```

Only explicit owner controls or approved, allow-listed proposals update the corresponding state. A language model response is text, not authorization. Stored context is omitted from external requests unless explicitly enabled; voice transcripts and synthesis follow browser behavior and permission. Local media files are previewed in the browser, not uploaded to the server.

The runtime `PAIOS_STORAGE` directory contains JSON files and snapshots. In-process locks serialize operations and individual JSON files are atomically replaced. The service is intended for one writer process per data directory. There is no cross-file transactional database or encryption, and old snapshots/history may retain previously deleted material.

## Testing and changes

- Test with a new temporary directory and mocked model/provider behavior.
- When adding a state field, consider old data files and rollback compatibility.
- When adding an API endpoint, preserve same-origin and loopback assumptions, validate payloads, and return clear errors without leaking secrets.
- When changing the frontend, maintain literal-text rendering, a keyboard path, reduced motion, microphone consent, and touch-sized controls.
- Changes to the privacy boundary, persistent schema, agent authorization, or model/tool capability require design discussion first.

See [CONTRIBUTING.md](../CONTRIBUTING.md) for developer setup and test commands.
