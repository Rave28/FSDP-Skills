# Participatory co-design: a fictional library pickup service

Purpose: let people with different access needs influence the service architecture and preserve legitimate pickup/status access. All three accounts below are constructed for illustration, not interview transcripts or population findings.

| Role | Hypothetical reported difficulty | Design implication | Rival explanation or missing evidence |
|---|---|---|---|
| Desk visitor | Cannot reliably return online to check a reservation | A desk-based status and cancellation path must remain | Actual availability and accessibility of the desk are unknown |
| Online requester | Retrying after a lost confirmation may duplicate a booking | Reusable request identity and status retrieval | Some real retries may be distinct new requests |
| Coordinator | Cannot promise two people the same pickup slot | Single authoritative commitment record and capacity enforcement | Actual staffing, delays and fairness are unmeasured |

## Facilitation kit, proposed only

Before a voluntary session, explain purpose, use/retention of notes, observers or recording, choice to refuse or withdraw, and a route to correct or remove contributions under the applicable research protocol. Offer desk or phone participation and clear language, not only a web form. Obtain actual informed consent appropriate to the setting; do not copy these hypothetical accounts into a research record. Ask each role to describe a concrete attempt to request, wait, cancel or collect. Ask what status they saw, what action they attempted and how they knew it succeeded. Confirm their account without pressuring them to accept an explanation. Invite overlooked participants to challenge the alternatives. Preserve unresolved disagreements. Design Council's Double Diamond describes discovery and definition before developing and testing alternatives; GOV.UK's service manual gives an example of accessible informed consent and voluntary withdrawal (sources below). These are useful process references, not a blanket local compliance certificate.

## Two functional prototypes and a revision

A: a web-only reservation and status channel with a shared capacity ledger. It can handle retries but fails the supplied desk access requirement because desk requests cannot enter it. Do not claim that access failure follows from the inventory model: the channel-exclusion rule is a separate design assumption.

B: independently operated desk and online booking records. Both access routes are offered, but each promises the same stock and time slots; two independent runs with one slot and one item each can produce two HELD statuses against one real shared slot. The cross-check is model-based, not field evidence.

C: keep both frontstage channels, unify commitment ownership and preserve a reusable identity. The desk can read or cancel the same record; a waiting request remains distinct from a confirmed hold. The proposed change is not cosmetic. Run the supplied `examples/codesign-shared.json` in `scripts/service.py`; check that the desk and web requests compete for one slot, then cancellation promotes the waiting record. A retry returns the original record, not another commitment. The model assumes authorized serialized calls to one ledger, not actual offline sync or authentication. A real prototype needs those mechanisms and a staffed channel.

## Test and return to participants

Prototype both channels, include a lost-response retry and a full slot, and ask consenting participants to attempt their chosen legitimate path. Observe correct status interpretation, completion, unnecessary travel, support needs and any inaccessible route. Separate aided completion from independent completion. Ask whether the prototype matches their reported goal; let the response change the next design. Check operational resource capacity independently. Retain a protected offline-access guard and the ability to roll back a harmful change. No empirical session, deployment or claim of adoption has been made.

Sources inspected in Wave 017: [Design Council, Double Diamond](https://www.designcouncil.org.uk/resources/the-double-diamond/); [GOV.UK Service Manual, getting informed consent for user research](https://www.gov.uk/service-manual/user-research/getting-users-consent-for-research); [GOV.UK Service Standard, understand users and their needs](https://www.gov.uk/service-manual/service-standard/point-1-understand-user-needs).
