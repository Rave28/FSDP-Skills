# Historical information eligibility: portable source card

| Field | Example distinction |
|---|---|
| `reference_period` | What week or observation period the value describes |
| `first_release` | When that vintage's exact value was published |
| `retrieved_at` | When the current researcher fetched a copy; not the release time |
| `revision_available_at` | Whether a corrected value existed before or after the decision |
| `definition_version` | Whether a label retained its name but changed population/unit/meaning |
| `source_identity` | Original file/snapshot/locator; a hash without content-to-value binding is insufficient |
| `decision_cutoff` | Exact time/information set used in the retrospective decision |

**Hypothetical failure:** a value dated January is first released in February, then revised in March; a January 20 forecast cannot use February or March values even though the observation month is January. This demonstrates chronology as a necessary filter, not a validated economic forecast.

Preserve mixed/unknown time-zone resolutions: two date-only records that might overlap cannot justify a minute-resolution `ELIGIBLE` claim. Domain-specific rules (e.g., REFLEX) always govern what counts as admissible source proof.
