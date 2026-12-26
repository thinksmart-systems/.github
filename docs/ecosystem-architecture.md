# How the instruments work together

[Manifesto](manifesto.md) · [Product principles](product-principles.md) · [Progress](progress/)

Each instrument works on its own. The applications use Alan's [thin client and file service model](https://github.com/thinksmart-systems/alan/blob/main/docs/adr/0069-app-fileserver-and-thin-ap-client.md). Each manages a foreground Host and exposes selected operations and records through aP. A shared SDK does not imply one running agent or shared access to all records.

| Owner | Where an agent works | What the owner can verify |
| --- | --- | --- |
| [Slowpage](https://github.com/thinksmart-systems/slowpage) | `/mnt/slowpage` | Book, passage, reading position and annotations |
| [M3](https://github.com/thinksmart-systems/m3) | `/mnt/m3` | Filing, period, decimal arithmetic and the version of a person's judgment |
| [Cadio](https://github.com/thinksmart-systems/cadio) | `/mnt/cadio` | Document revision, engineering identity, geometry and tolerances within supported operations |
| [Alan](https://github.com/thinksmart-systems/alan) | Named work and its project records | Execution, current grants, budget, cancellation and recovery |

## Before handing work across an application boundary

- Identify the object, its revision and the receiving task. A reference grants no access. Confirm what may leave the source and what may reach the destination.
- Ask the domain owner to validate an input and apply a change. Recheck authority and revision before acting. If completion is uncertain, reconcile with the owner before retrying.
- Choose one place to surface the decision. Use existing application checks and deduplication. An unavailable source leaves a coverage gap. Losing a connection never authorizes reading private storage.
- Keep a one-off result with the owner. A temporary view may help compare options. Require another real use, maintained tests and an explicit retention decision before turning it into a lasting tool.

These are design criteria for future handoffs. [Execution isolation and Live Apps](https://github.com/thinksmart-systems/alan/blob/main/docs/adr/0068-personal-computing-and-composable-intelligence.md) and [proactive observation](https://github.com/thinksmart-systems/alan/blob/main/docs/adr/0070-proactive-personal-computing.md) have separate delivery gates.

## How we collaborate

The originating product demonstrates the task. The receiving product verifies the result. Share examples first. Consider an SDK abstraction once two production callers need the same behavior. Avoid a global database, mandatory chat interface or second scheduler.

Review one real task together every two weeks when there is shared work. Compare manual steps, misses, interruptions, reproducibility and model cost against the same task done by hand. Include a failure case. Stop expanding a workflow that brings no improvement.

Cross-repository FileServer mounts (`/mnt/slowpage`, `/mnt/m3`, `/mnt/cadio`), canonical/embedded Host coexistence, and `desktopfs` (`nsh-agent/0.3` `app.json`) discovery are mechanically checked by [`.github/workflows/cross-repo-contract.yml`](../.github/workflows/cross-repo-contract.yml) (`scripts/verify-cross-repo-contract.py`) on macOS under live Seatbelt confinement.

This repository owns direction and dated evidence summaries. Product repositories own specifications, implementation, acceptance and releases. They can ship independently.
