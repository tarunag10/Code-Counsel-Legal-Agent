# England and Wales Litigation Legal

Evidence-led research, matter planning and draft support for supervised civil litigation in England and Wales. The toolkit brings together the LEAN operating standard, route guidance, evidence and source records, structured handoffs, fictional evaluation cases and a weekly official-source watch.

Start with [the skill](skills/ew-litigation/SKILL.md), [the source matrix](docs/SOURCE_MATRIX.md) and [the operating standard](core/OPERATING_STANDARD.md). The priority routes cover Part 8, service, company restoration and company charges. Confirm the applicable law, court orders, facts and procedural route for each matter; a qualified reviewer decides advice, filing, service and other consequential actions. Keep confidential material in approved private systems.

The Python utilities run offline using the standard library. Run `python3 -m unittest discover -s tests -v` and see [validation](docs/VALIDATION.md) for the scope of the checks. The provisional service-date utility uses a bounded historical holiday snapshot and requires human review of its assumptions; see [time and calendar safeguards](docs/T02_TIME_AND_CALENDAR.md). The Lean model is described in [formal model](docs/FORMAL_MODEL.md).

The source watcher monitors registered public pages and queues observations for human review. See [source maintenance](docs/SOURCE_MAINTENANCE.md) and [watch coverage](docs/SOURCE_WATCH_COVERAGE.md).

Published for viewing and research reference. All rights reserved; see [LICENSE](LICENSE), subject to applicable law, platform terms and third-party rights.

PDF page review and comparison of explicitly identified conflicting claims are documented in [PDF visual review and conflicts](docs/PDF_VISUAL_REVIEW_AND_CONFLICTS.md). Review records are supplied attestations, not proof of reviewer identity, legal relevance or approval. Evidence-gated service calculations require the matching case graph and remain subject to human review.
