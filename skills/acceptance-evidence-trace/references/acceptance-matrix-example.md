# Acceptance evidence matrix (hypothetical)

Suppose the owner explicitly requested: build a Skill, install it in ChatGPT, and demonstrate it is invoked in a real request.

| Criterion | Required evidence | Actual evidence | Classification |
| --- | --- | --- | --- |
| Package created | Valid readable ZIP containing one Skill | ZIP opened, required entries and CRC verified | MET_OBSERVED for package only |
| Installed in account | Current host Skill listing and content read or installation receipt | Only local ZIP present | NOT_OBSERVED |
| Live routing effective | Actual prompt/context/dispatcher trace and task outcome | Routing design examples only | NOT_OBSERVED |

A valid ZIP does not prove installation. An installation listing does not prove successful automatic routing. A correct response without a raw trace does not certify which Skill was invoked. Use the task's genuine acceptance criteria, not these hypothetical ones, for real reviews.
