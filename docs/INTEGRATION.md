# Integration roadmap

This work is a clean standalone runtime: no other repository sources or client data have been copied. The intended interop boundary is explicit event and evidence translation, not importing a plugin as a runtime dependency.

| Existing Code Counsel project | Planned boundary |
|---|---|
| E&W Conveyancing Legal | Convert validated handoff findings/actions to private deadline, condition and document events; retain original source IDs and approval gates |
| E&W Litigation Legal | Map document versions/evidence/authority references to matter-scoped documents and review records; preserve original locators |
| Contract Intelligence | Map obligation and agreement-version records to contract.obligation; validate original contract hashes and notice assumptions |
| Open Access UK | Link case evidence inventories and timeline events by opaque IDs; avoid duplicate records |
| DocBeam | Authorised text/OCR adapter with source/page mapping; store extraction as separate document versions |

These are planned adapters, not implemented integrations. Do not automatically map an upstream legal finding to a verified fact, deadline or transaction clearance. An adapter must validate original schemas, preserve source provenance and flag any loss of information. Avoid publishing real input files or database exports.

## Production priorities

1. Private service with identities, role/tenant boundaries, audit retention and notifications.
2. Repository-specific adapters using synthetic contract, conveyancing and litigation fixtures.
3. Independent legal evaluation for each agent plus adversarial evidence and privilege cases.
4. Deployment, backups, alert reliability and review UI.
