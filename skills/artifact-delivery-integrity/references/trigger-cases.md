# Public routing examples (design assertions, not observed dispatcher tests)

| Expected | User request | Explanation |
|---|---|---|
| Trigger | Deliver and check the final ZIP plus its PDF and XLSX with working links. | multi-format package |
| Trigger | You linked the previous release ZIP; verify the correct revision now. | stale link dispute |
| Trigger | Audit CRC and included file hashes of the research handoff archive. | explicit package integrity |
| Direct/other | Write a short answer explaining how ZIP works. | no artifact |
| Direct/other | Create one PDF and inspect its rendering. | PDF authoring owns routine QA |
| Direct/other | Create one PowerPoint deck with screenshots. | slides workflow owns single-file QA |
| Direct/other | Give me a GitHub PR review. | no physical artifact delivery |

These cases are development prompts. A text reviewer accepting them does not establish real dispatch, user benefit, or scientific uplift. Observe actual routing and outcomes after installation if authorized.
