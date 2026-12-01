# Premortem Report JSON Schema

Use this schema when generating a shareable HTML and Markdown premortem report with `scripts/render_premortem_report.py`.

```json
{
  "title": "Premortem report title",
  "timestamp": "2026-05-03T00:00:00Z",
  "context": {
    "what": "what is being premortemed",
    "who": "audience or stakeholders",
    "success": "what success means",
    "premise": "it is 6 months from now and the plan failed"
  },
  "synthesis": {
    "most_likely_failure": "specific likely failure",
    "most_dangerous_failure": "specific dangerous failure",
    "hidden_assumption": "largest untested assumption",
    "decision_recommendation": "proceed after changes",
    "single_most_important_revision": "one concrete change"
  },
  "revised_plan": [
    "concrete revision 1",
    "concrete revision 2"
  ],
  "pre_launch_checklist": [
    "test or verification 1",
    "test or verification 2"
  ],
  "failures": [
    {
      "title": "failure reason",
      "story": "2-3 paragraph failure story",
      "underlying_assumption": "one sentence",
      "early_warning_signs": ["signal 1", "signal 2"],
      "preventive_control": "specific control",
      "severity": "high",
      "likelihood": "medium"
    }
  ]
}
```

Required top-level keys: `title`, `context`, `synthesis`, `revised_plan`, `pre_launch_checklist`, `failures`.

Allowed severity and likelihood values: `low`, `medium`, `high`, `unknown`. The original three values remain supported. Use `unknown` explicitly when there is no defensible classification. Explicit labels are normalized identically in both outputs; invalid or non-string labels are rejected instead of silently becoming medium. Legacy omitted labels retain the medium default with the visible annotation `medium (legacy default; not assessed)` in both formats. Do not use omission to encode an assessment. Include the reason in `story` or `synthesis`.

`context.premise` is the hypothetical failure frame at the actual plan-relevant horizon; the six-month example is illustrative. Both formats render the supplied nonempty premise; explicit blank or non-string premises are rejected. The old six-month fallback applies only when the premise is absent for legacy input. When developing a constructive option, use existing `preventive_control`, `revised_plan`, and `pre_launch_checklist` fields for the intervention, assumptions, surviving risks and check. No new required keys.

Keep values plain text or Markdown-safe text. The renderer escapes HTML.
