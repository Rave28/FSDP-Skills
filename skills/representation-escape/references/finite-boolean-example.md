# A complete but deliberately narrow expressivity demonstration

**Grammar:** expressions have two leaf variables `x,y` and are closed under user-specified Boolean gates. The target is XOR.

**Old representation:** allow `AND` and `OR` only. Every leaf is monotone in each input, and both gates preserve monotonicity. Therefore any expression in this grammar is monotone. XOR is not monotone, e.g. `XOR(0,1)=1` while `XOR(1,1)=0`, even though `(0,1) <= (1,1)` coordinatewise. Thus XOR is unexpressible under this exact grammar. The script confirms the exhaustive finite closure: four distinct functions (x, y, x AND y, x OR y).

**Permitted change:** add a `NOT` gate. Now XOR is expressible:

`(x AND (NOT y)) OR ((NOT x) AND y)`.

A two-input `AND,OR,NOT` grammar expresses all 16 two-input Boolean functions. The helper checks this within its exhaustive finite grammar.

**Correct nontrigger:** If the desired target is `x AND y`, the old grammar already expresses it. Do not fabricate a need for a new primitive.

**Failure boundary:** If the true admissibility constraint requires all transformations to be monotone, adding `NOT` violates it. The proposed expression solves a **different admissible-action problem** and cannot be called a solution under the original constraint. The next useful question might be which additional physical observation would make a nonmonotone decision lawful, not a forced recipe.

**Scientific transfer:** A sensor fault classifier may need negative evidence or a comparison between channels. The Boolean analogy can suggest a candidate representation, but does not prove that the sensors can supply reliable negative evidence, that noise is manageable, or that a field deployment works.

**Validity of finite exhaustive check:** Every finite formula constructed from these leaves and gates denotes one of 16 two-input truth tables. The least fixed-point closure of these truth tables is exactly the denotations of all finite formulas (structural induction on expression depth). This is **not** a universal statement about representations outside the declared grammar.
