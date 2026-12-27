# Security policy

## Scope

Code Counsel Legal Agent is a research-only, single-trusted-operator local runtime
(see [LICENSE](LICENSE)). This policy covers vulnerabilities in the code in this
repository: the event router, job worker, source monitor, evidence/citation checks,
approval gates, optional model adapter and specialist integration.

It does **not** cover: a deployed operator's OS, network, SQLite file permissions,
backups or key management; third-party models or endpoints; or the pinned upstream
reference material under `integrations/upstream` (report issues there to their own
repositories).

## Reporting a vulnerability

- Use GitHub's private vulnerability reporting on this repository
  (**Security → Report a vulnerability**). Do not open a public issue for a
  suspected vulnerability.
- Include the affected file/function, a minimal synthetic reproduction, and the
  impact you believe it has. **Do not send real client data, privileged material,
  credentials or database exports.** Use fictional data only.
- We aim to acknowledge reports within 7 days and to agree a disclosure timeline
  with the reporter. This is a research prototype maintained on a best-effort
  basis; no bounty or formal SLA is offered.

## Security model and known limitations

The runtime is designed for one trusted operator on a private machine:

- Offline and deterministic by default. Network access happens only when an
  operator explicitly enables source watching (`--sources`) or model drafting
  (`--model`).
- Source fetching is restricted to an official HTTPS host allowlist with
  redirects, proxies, oversized responses and non-443 ports rejected.
- Model output has no execution authority. Proposed quotes must match stored text
  exactly, and model content is labelled `model-unverified`.
- No external message, filing, payment, invoice or client instruction is sent or
  implemented automatically; approval only marks a private draft reviewed.
- The SQLite database is plaintext and permission-restricted on creation. It is
  not encrypted by this application; full-disk encryption, backups and access
  control are the operator's responsibility.
- The hash-chained audit log is tamper-evident for ordinary edits, not protected
  against a privileged actor who rewrites the chain.
- There is no multi-user authentication, role isolation or tenant separation.

## Supported versions

The `main` branch is the only supported line. Fixes are not backported.

## Safe harbour

Good-faith research that avoids privacy violations, service disruption and data
destruction, and that uses only synthetic or fictional matter data, will not be
pursued by the maintainer. Do not test against an operator's live private database
without their written permission.
