# Finite abstract argumentation and additive defense

## Input and semantics

Use independently mapped argument IDs (unique nonempty strings) and actual directed attack pairs [attacker,attacked]. `mode: analyse`, `arguments` (1..14), `attacks`, `target` (a base argument). Self-attacks allowed. `mode: repair` adds optional `optional` (0..6 new independently justified argument IDs, total <=14), `protected` (base IDs required to be accepted), and `semantics` (grounded, complete, preferred default, stable). In analyse mode optional/protected lists must be empty. Attack list may refer to optional nodes in repair mode; an induced graph contains an attack iff both endpoints are present. No baseline argument or baseline attack is deleted. Empty stable extension FAMILY means undefined skeptical/credulous status, different from the singleton family containing the empty extension. An empty set of arguments can be a valid preferred extension.

For attack relation R and set S, F(S)={a: for every b attacking a some c in S attacks b}. Conflict-free iff S intersects its attacked set trivially. Admissible iff conflict-free and S subset F(S); complete iff conflict-free and S=F(S). Iterate F from the empty set for the least complete (grounded) extension. Preferred = inclusion-maximal admissible sets; stable = conflict-free sets whose union with their attacked set is all nodes. For a nonempty extension family, skeptical acceptance is intersection and credulous acceptance union. Return an extension containing the target and one omitting it when they exist. Minimal admissible defense sets are minimum cardinality among admissible sets containing the target, not proofs of fact.

## Exact implementation and repair

Enumerate all subsets by bit mask. Maintain union of attacked arguments and compute defense. Determine maximal admissible sets with a superset-existence dynamic program, O(n 2^n) after edge preparation; use an independent set-based enumerator in tests. Iteration from empty supplies grounded witness. Preserve actual lists; zero extensions are explicitly reported. Analyze only declared finite graphs.

For repair, enumerate optional subsets by cardinality k from zero, compute the chosen extension family on the induced graph, require a nonempty family whose intersection contains target and all protected conclusions. Return all successful subsets at the first successful k and their extensions, plus tested subset ledger. If no such subset exists within all supplied optional arguments, report that restricted obstruction. This is an exact minimum under cardinality and a fixed justified attack graph; not a general enforcement result, proof of truth, or recommendation to add false claims. If evidence validity changes, re-map attacks. No deletion of protected facts/objections is permitted by the algorithm.

## Examples and failure boundaries

`competing-claims.json`: a and b mutually attack; independent shared fact p remains. Both positions are credulous under preferred semantics, neither skeptical. `additive-defense.json`: independently supported calibration evidence attacks an objection to claim; one optional but irrelevant attack on a protected conclusion does not resolve the target. One evidence addition suffices without deleting baseline objections. `no-stable-extension.json`: a directed odd cycle has no stable extension, preferred extension is empty. Do not derive universal acceptance from no stable extension.

Abstract attacks do not encode logical entailment, strength, author trustworthiness, evidence admissibility, conditional exceptions, probability, incentives, institutional authority or human acceptance. If structured argumentation or a meaningful preference ordering is needed, derive it before using this abstraction. Do not replace empirical scientific or legal evaluation with extension semantics. Use this tool only after constructing and justifying the graph.

## Research basis

P. M. Dung, *On the acceptability of arguments and its fundamental role in nonmonotonic reasoning, logic programming and n-person games*, Artificial Intelligence 77 (1995), 321-357, DOI 10.1016/0004-3702(94)00041-X. Publisher abstract inspected 2026-11-29. IJCAI 2011 *Revisiting Preferences and Argumentation* (https://ijcai.org/proceedings/2011/175) indexed background definitions also inspected. The bounded additive menu search is a direct finite construction using those semantics; no originality claim or external argument-enforcement benchmark.
