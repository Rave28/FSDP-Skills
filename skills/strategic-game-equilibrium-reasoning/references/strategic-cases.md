# Constructive strategic cases

## Private correlation and symmetry

In chicken-nash.json, both actors choose Hawk or Dove; row payoff [[-2,4],[0,2]], column is its transpose. The pure Nash profiles are asymmetric (H,D) and (D,H); independent symmetric Nash uses 1/2 each, expected payoff 1 per actor. A private recommendation lottery on those two pure equilibria with equal weights is obedient and gives each expected payoff 2; it is not the product of its marginals. The egalitarian correlated optimum is 2 because every profile has joint welfare at most 4 and the lottery attains both floors. This does not establish an individually fair realized payoff. A public lottery of these two *pure* equilibria also works; do not claim that all correlated equilibria require privacy or that public information always destroys incentives. A public reveal may break a CE that recommends a profile that is not itself Nash. Example: modify to A=[[6,2],[7,0]], B=A^T. Distribution x=(1/3,1/3;1/3,0) is a CE: given first recommendation, stay versus deviate slack (-1+2)/3; given second, stay slack (7-6)/3. At profile (first,first) a fully informed player gains 1 by deviating. Hence the information contract matters.

## Constant-sum security

Matching pennies with row [[1,-1],[-1,1]] and B=-A has no pure Nash, unique product mixing (1/2,1/2) per player and value 0. The matching security bounds certify both sides. Do not use pure maximin as the mixed game value.

## Degeneracy

If all payoffs are equal, every product mixture is Nash. An enumeration routine that requires invertible square indifference systems discards the entire interior and misstates the set. Use closed polytopes and exact support feasibility instead. For a game with multiple equilibria and a policy that guarantees a property in only one, construct an unfavorable equilibrium before claiming policy success.

## Sequential extension (analytic, not implemented by the helper)

A proposer may commit to a lawful rule or promise a later response. In a two-step entry game, after entry the incumbent prefers accommodate (payoff 1) to fight (-1), though a threatened fight would deter entry. A normal-form Nash threat can be noncredible off path. Backward induction in the perfect-information finite tree picks accommodate; the entrant chooses entry if its accommodation payoff exceeds staying out. A credible external commitment changes available continuation actions, so analyze it as a changed game. Do not infer permission, actual commitment or rationality from the example.

All examples are hypothetical mathematical models; not strategic advice about named individuals or a claim of new game theory.
