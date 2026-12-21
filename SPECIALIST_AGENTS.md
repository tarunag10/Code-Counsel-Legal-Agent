# Code Counsel specialist agents (additive integration)

21 December 2026 | research extension 0.2.0

This addition connects three existing public Code Counsel repositories to the existing twelve-agent runtime. It adds three executable practice-specific agents, for 15 runnable handlers in an integrated session. The original runtime source, README, licence, documentation, tests and examples are unchanged. No changes have been made to the three upstream repositories.

## What is imported

See [pinned corpus manifest](integrations/manifest.json) for each original repository, commit, source path, Git blob SHA and SHA-256. The 321 byte-identical public source files are in [integrations/upstream](integrations/upstream).

| Source | Pinned commit | Imported files | Specialist |
|---|---|---:|---|
| [Contract Intelligence](https://github.com/tarunag10/contract-intelligence/tree/3d1dc0ee75eb18e29dea8151b140166c2464790c) | 3d1dc0ee | 74 | contract-specialist |
| [E&W Conveyancing](https://github.com/tarunag10/ew-conveyancing-legal/tree/d78b2c67e142d4cea977b75b9b526cb2a20f08d2) | d78b2c67 | 193 | conveyancing-specialist |
| [E&W Litigation](https://github.com/tarunag10/ew-litigation-legal/tree/b63f14bdc9fa59c8f21e1732161e3cdd79e55de3) | b63f14bd | 54 | litigation-specialist |

The snapshots cover core operating standards, evidence and risk controls, role protocols, workflow profiles, practice guides, source and rule registers, schema contracts, relevant text templates, legal review/verification records, and selected synthetic examples. They are curated snapshots, not complete mirrors; some upstream links refer to assets or files not included. Original upstream licences remain with their material. Binary prescribed forms, third-party assets, private-plugin bundles, full upstream applications, release artefacts, and unrelated files are outside this integration. A public remortgage-reconciliation reference to a separate firm-specific plugin was deliberately excluded.

No client data or live case records are necessary. Source check dates are preserved, not refreshed; the snapshot is not verification of point-of-use law, lender terms, authority, scope or legal sufficiency. Never use a historic rule, lender email, template or form catalogue without checking the genuine current source and obtaining authorised review.

## Specialist run mode

With an authorised source checkout, Python 3.11+ and the optional schema validation dependency installed:

```bash
python -m pip install -r integrations/requirements.txt
python -m codecounsel.specialists verify-knowledge
python -m codecounsel.specialists agents
python -m codecounsel.specialists --db :memory: demo
python -m unittest discover -s tests -v
```

The demonstration uses entirely fictional matters and executes a plan, document review and handoff reconciliation for each specialist. It does not connect to live clients or external legal services.

Start the integrated local/VPS worker rather than the old core-only entry point:

```bash
python -m codecounsel.specialists --db private/matters.sqlite serve \
  --inbox private/inbox --handoffs private/handoffs --interval 30
```

The wrapper runs the existing core twelve agents, scans durable matter/document events, and queues specialist tasks separately. It sends draft artifacts through the existing QA agent. Core-only commands remain operational. Existing SQLite state is extended with two new tables only; no core state is replaced. This is a single trusted operator/source-checkout runtime (a fresh installation of the old wheel does not automatically include the new corpus). Apply the same private storage and approval/security controls as the original application.

See [integration operator guide](integrations/OPERATIONS.md) for profiles, exact identifier lookup, handoff formats and the reviewer-controlled forwarding gate. See [agent registry](integrations/agent-registry.json) for how upstream role responsibilities map onto the original core agents.

## Boundaries

- Conveyancing: 39 profiles (38 general plus one building safety supplement), 15 shared stages and 10 upstream role definitions. Plans use original profile/checklist fields; document screening flags source-linked candidates.
- Litigation: three supported specialist profiles (Part 8, company restoration, company charge), 13 generic stages and nine upstream role responsibilities. Service and deadline references are historical research, not automatic rule calculations.
- Contracts: six named playbooks (NDA, MSA, DPA, SPA, shareholders, loan), an OTHER option, and five role responsibilities. The adapter uses the pinned upstream contract structural validators for trace and role handoffs.
- Three specialists themselves execute autonomously on the private queue. Mapped upstream roles are responsibilities, not 24 separately deployed independent AI agents. The existing optional model can still be enabled for core handlers; new specialist screening is deterministic.
- No automatic deadline law calculation, substantive legal clearance, approval, email, filing, completion, invoicing or externally posted legal work. Core QA checks local evidence structure and currency, not legal truth. No cross-matter evidence copying.
- No live provider, source-watch or VPS deployment is performed by this addition. The existing core source watcher remains opt-in.
