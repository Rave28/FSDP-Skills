# Timing, intention anchoring and recovery

## Temporal effect test

Bind the intended goal g to the referent and relevant version at the time the user forms it. For a displayed state s, let R(s) contain admissible execution states reachable before the operation takes effect. For each t in R(s), define A_g(s,t) as commands whose actual effects in t meet the original, not silently updated, intent. The necessary and sufficient condition for one fixed command to guarantee success throughout those possibilities is a nonempty intersection over t (and over observationally indistinguishable s if relevant). If a command is selected after a new observation, use only information actually available at that decision. A preview can refine the information set but not eliminate future state changes. A safe block/review is a different outcome from completion.

Construct a benign local document rename example: at preview the user intends to rename document D at version v. A selection change to E after a generic or explicit confirmation can redirect a command using current selection. Binding the command to D prevents that class of error, but a newer title edit to D may be overwritten. An atomic comparison of the relevant version and application of the intended edit can stop stale edits. Re-present the actual conflict and preserve the user's draft. Compare with a simple direct named action that has the same effect and version semantics, not an unnecessarily weak alternative. Guard and commit atomicity is a premise in the finite model, not a claim about implementation. A changing authorization or availability constraint must also be enforced if it matters; don't extrapolate to all real systems.

The stage's 64 synthetic traces vary the original selection, changes before/after confirmation, title edits before/after confirmation, and intent to rename/cancel. The ideal reader of a live prompt declines mismatched target/version; no human slips are inferred. A repeated generic confirmation is the same information model as a generic apply. The direct named and bound-preview designs are identical in modeled outcomes. They may differ in real usability; only a user study can determine that.

## Minimal information for exact recovery

For a finite history h, let r(h) be the already retained record available at recovery time, and u(h) the intended restored value/state (which may be just the affected field). Exact deterministic reconstruction of u from r alone is possible iff u is constant in every fiber of r. If an encoder knows the history and r and can retain an extra symbol perfectly, the minimum global alphabet size is

    K = max_record |{u(h): r(h)=record}|.

Proof: within each record fiber, different targets require distinct symbols. Assign each distinct target a local index within its record; the same symbol alphabet can be reused across fibers. Fixed-length binary storage needs ceil(log2 K) bits in this simplified symbolic model. This is not a bound on the bytes needed for actual field values, metadata, authentication or error correction. If the encoder cannot know which relevant record will later be available, the construction need not apply. If recovery must satisfy several different acceptable outcomes, use the set-valued intersection condition instead of equality.

Reconstructing the target is only an information requirement. There must also be an admissible operation to restore it, and any outside effects must be reversible or explicitly compensated. For example, restoring the prior title does not undo notifications already seen by other people. Do not label compensation as erasure of the original event.

## Intervening edits

Define intended recovery as reversing the local operation without discarding unrelated subsequent changes. A whole-document snapshot can lose later independent changes. A check that a field equals the value last written can miss an intervening edit that returned to that value (ABA). Preserve enough operation history or a suitable version identity to detect a relevant conflict. In a modeled atomic field-version check, restore the old field only if its relevant revision has not changed since the mistaken edit, preserve unrelated fields, and show review if it has changed. Real merge semantics may permit more cases; a conservative conflict block is not a universal optimal undo rule. Do not blindly overwrite live data or claim recovery after an unverified side effect.
