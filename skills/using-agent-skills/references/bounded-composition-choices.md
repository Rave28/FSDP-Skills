# Bounded composition choices

- Spreadsheet metric: data integration establishes a one-row-per-invoice table and denominator. The spreadsheet author consumes it; neither needs to rerun source acquisition. If invoice and payment grain differ, reject raw-join sum; aggregate at the declared grain first.
- A specialist returns a qualified claim; retained control composes it into a report. Use a true handoff only when another actual agent owns the conversation/action.
- A scheduled workflow has an exposed schedule operation but unclear write scope: resolve that action through preflight, then perform the native permitted operation. If blocked, deliver a local workflow contract, not a fabricated schedule.
- Direct question: no cross-owner routing pass.

Design basis: official OpenAI Agents SDK documentation at https://openai.github.io/openai-agents-python/agents/ and /handoffs/ distinguishes nested specialist calls from transfer of control; this guidance adapts that distinction without assuming SDK access.
