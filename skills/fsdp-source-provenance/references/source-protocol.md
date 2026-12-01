# Source/equivalence review card

- `claim_id`, original quote/reformulation, precise domain and conditions
- `source_identity`: source title/authors/version/date/DOI/URL; `local_file_sha256` computed only from actual bytes
- `source_claim_location`: section/theorem/page and exact interpretation, or NOT_AVAILABLE
- `nearest_prior`: primary-source identity, date, and the strongest equivalent method (if available)
- `mechanism_map`: same operation/assumption/counterexample under attempted equivalence
- `originality_status`: IDENTICAL_KNOWN / SPECIAL_CASE_OR_COROLLARY / POTENTIALLY_DISTINCT / INCONCLUSIVE / SOURCE_UNAVAILABLE
- `scientific_correctness`: separately checked / source-reported / unverified
- `impact_on_D`: named decision changed or NONE; if NONE, stop work
- `unresolved`: needed original bytes, revision or expert adjudication

Historical FSDP RINoBench `test:128:7` involved a mismatched bibliographic referent; it does not establish a worldwide novelty error rate. Do not turn it into a general statistic without independent samples.
