# Lightweight JSON register contract

The optional checker accepts one JSON object with arrays `sources`, `signals`, `decisions`. It is a structural and arithmetic aid, not an evidence oracle. The V1.0 base contract below remains unchanged. V1.1 optionally adds a versioned `strategic_intelligence` object; see [register-schema-v1-1.md](register-schema-v1-1.md). The checker now returns an additional `advanced` diagnostic; no extension means NOT_REQUESTED, not temporal or semantic validation. See `assets/example_register.json` (explicit synthetic fixture) for format.

Source: `id`, `title`, `locator`, `access` (inspected, metadata_only, unavailable, synthetic), `published` and `retrieved` (ISO YYYY-MM-DD or null), `origin` (common source lineage). Include other evidence fields in the real register: issuer, revision, event/effective date, quoted/paraphrased observation, limits, locale, relevance.

Signal: `id`, `axis`, `claim`, `sources` (source IDs), `status` (observed, reported, inferred, hypothetical, contradicted, unknown), `evidence` (unknown, weak, moderate, strong), `impact`, `urgency`, `priority` (integers 1..5 for first two; their product for priority; all null if unscored), `rationale`, `limits`. Include change/baseline, decision/KIQ, rival explanation and review trigger as relevant.

Decision: `id`, `signals` (signal IDs), `action` (verify, monitor, prototype, pilot, commit, defer, stop), `owner`, `review`, `criterion`, `rationale`, `authorization` (proposed, authorized, not_required, blocked), `status` (proposed, authorized, executed, verified, blocked). A commit is a resource or implementation commitment; the checker rejects commit with unknown/weak or hypothetical/contradicted/unknown signal support by default, unless a human has documented an explicit `override_reason` (which is not itself authorization). A proposed commit still requires proper evidence or explicit override, and any claimed executed/verified commit requires authorization and an `execution_evidence` field. Executed/verified actions of all types need a nonempty `execution_evidence`; `verified` also needs `verification_evidence`. Keep recommendation separate from actual execution. Optional fields are encouraged for detailed decisions; the checker does not validate their substantive truth.

Run from the skill directory:
`python -B scripts/check_register.py assets/example_register.json`
`python -B -m unittest discover -s scripts -p 'test_*.py'`
