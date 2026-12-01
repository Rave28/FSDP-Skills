# Semantic encoding patterns and finite exact constructions

These mathematical illustrations describe construction and identification under explicit models, not observed receiver performance.

## 1. A query-sufficient communication contract

Let x be a source world in X, r be the sender's actual observation of it, s be the receiver's permitted side information, q a query, and f(x,q) the intended answer. An admissible joint relation R contains the possible tuples (x,r,s,q). A deterministic one-way encoder e(r) produces a message m. Assume no corruption and that the receiver sees (m,s,q), not necessarily r or x. Define

    C(m,s,q) = {x: some r satisfies (x,r,s,q) in R and e(r)=m}.

For each attainable nonempty C, a deterministic zero-error decoder exists as an abstract function exactly when f(x,q) is constant on C. The necessity follows from the receiver seeing the same input for every compatible world. For sufficiency assign that common answer to the attainable receiver inputs. In finite explicitly specified models a table decoder is realizable in principle; in larger/infinite models computability, available knowledge and resource limits require their own argument. Existence does not prove that a particular receiver learns or implements the decoder.

If the sender receives q before transmitting, include q in its permitted input and reconsider the construction. If q is chosen after transmission, preserve all admissible query distinctions. If the channel can corrupt the message, replace e(r)=m with the actual possible received-transcript relation. For adaptive multi-turn protocols, use permitted histories at each actor and preserve nonanticipation. Do not apply a one-way bound automatically to an interactive channel.

## 2. Finite confusability graph: design a code, not an arbitrary dictionary

For a finite set of sender observations r and a fixed one-way deterministic exact-answer protocol, create a graph with one vertex per feasible sender observation. Join r and r' if there are worlds x,x' and a common permitted receiver pair (s,q) with (x,r,s,q),(x',r',s,q) in R and f(x,q) differs from f(x',q). If such an ambiguity occurs for r=r', no deterministic code using r alone can resolve it, even with an unlimited alphabet. Otherwise use different messages for adjacent vertices. A proper coloring is necessary and sufficient for an abstract zero-error decoder by the preceding collision condition. The minimum number of distinct messages in this class is the chromatic number of the graph; with fixed-length binary messages the minimum length is ceil(log2(chromatic number)). This statement assumes a nonempty finite domain, no shared randomization or interaction that changes the permitted code, an unconstrained choice of encodings except for that alphabet, and a receiver with the specified interpretation rule. It is not a claim about semantic learning, variable-length average rate, noisy coding or computational efficiency of finding a coloring.

### Example: side information can require more than the largest compatible class

Let the sender observe x in {0,1,2}. The receiver knows a two-element subset s containing x, and wants x itself. Allow s to be any of {0,1}, {1,2}, {0,2}; the sender does not see s. Every pair of source values can be confusable under some permitted s, so the graph is a triangle. Three distinct messages are necessary, despite each receiver's side information leaving only two possibilities. If the sender is also permitted to see s, it can encode the rank of x within the agreed ordering of s in one bit. The extra bit is not free if the sender cannot access s; this is a different information contract.

### Example: query sufficiency is weaker than source reconstruction

Let x=(a,b) with independent binary possibilities. The receiver knows s=a XOR b and wants only a. With no message, both a values are possible at each s. Sending b (one bit) gives a=b XOR s. The receiver can also reconstruct both bits here, but that is incidental. If instead a source includes another unrestricted bit c not involved in the query or side information, sending b still suffices for a and need not reveal c. This does not establish privacy for other information models, correlated c, metadata leakage or additional queries. If c becomes a required query, the code may no longer be sufficient.

## 3. Law, answer and learning are different targets

Consider an anonymous graph with unlabeled undirected edges. Incidence information can answer adjacency queries under an agreed vertex identification; it does not determine a directed successor when orientations remain ambiguous. Provide a permitted orientation convention or witness only if successor queries require it. A formal decoding rule does not prove that an actual receiver learns that convention. Conversely, a correct answer to one query does not establish identification of the generating law. Separate target-query sufficiency, law uniqueness, computational realizability, protocol compliance and observed learning. Preserve protected study conditions when using this construction inside research.

## 4. Productive transformations and failure repair

- Coarsen the message only along equivalence classes that preserve all required receiver-visible answers; distinguish a quotient for a specified query from equivalence of the source systems.
- If a collision arises, identify the actual missing distinction. Change the encoding, supply lawful prior grounding, request an allowed observation, adapt the interaction, or give an explicit answer set/abstention. Do not invent unavailable side information.
- If sender information itself merges incompatible source worlds, a longer message computed from that same information cannot resolve the collision. Seek lawful sender information or a narrower target.
- When a received valid-looking message can originate from different transmitted messages, preserve the channel ambiguity. Semantic validity is not source authentication or an error-correction guarantee.
- Use a compact self-contained decoder/interpretation contract. Describe how a receiver could use it; never claim that a heterogeneous model actually used or learned it without observed receiver evidence.

A handoff should preserve the permitted information and query family, source/receiver relation, relevant collisions, construction and stated evidence limits. A change in the receiver, allowed grounding or queries may require a new code even when the original code was exact.
