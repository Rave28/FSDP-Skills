# Tool result integration

Example: a monthly invoice report. Source reader produces rows with a source revision and immutable invoice IDs; integration produces an admitted one-row-per-invoice table with explicit exceptions; calculation uses that grain; report author consumes the calculation and source scope. A report preview is not a remote publication. If one row is corrected, recompute affected aggregates and report; do not repeat unchanged source reads merely to simulate diligence. If a remote write response is lost, reconcile the authoritative target before retrying.

A minimal consequential result boundary: task identity; input IDs and revisions; producer action and observed disposition; output locator and semantic contract; required downstream property; actual evidence/limitations; permission separately. Mark UNKNOWN explicitly. Do not substitute a generic success flag for required data or a confirmed remote action.

Contrast: independent formatting and arithmetic checks can proceed independently if they share an immutable input; both may share a source error, so do not call agreement independent evidence of source truth. No model-driven retry of a deterministic invalid argument until the argument/precondition changes.

Design basis: https://openai.github.io/openai-agents-python/multi_agent/ (model-driven and code-driven orchestration). Use actual host tools; no assumed API or agent runtime.
