# Source excerpt: aggregate compatibility

Original member `01_LIBRARY_ORIGINALS/FSDP_Deep_Review_2026-11-10.md`, SHA-256 `9a5da9510fad4f4c7c81e43f29feded2089ffe3d64ce4f0f343886ecff2b97a6`, lines 76-96. This is the source report, not a fresh inspection of the paper.

I inspected the publisher's current HTML for Brehmer-Henkel et al., DOI [10.1002/mnfr.70413](https://onlinelibrary.wiley.com/doi/full/10.1002/mnfr.70413), specifically Methods 3.2.1 and Tables 3–4. The described totals are sums, and the described AUC operation is linear trapezoidal integration. On common records and time grids, linearity requires the mean total AUC to equal the sum of component mean AUCs. Three displayed comparisons exceed integer-rounding allowances:

| Displayed condition | Sum of component AUC means | Reported total | Difference |
|---|---:|---:|---:|
| XN, micellar 172 mg | 391,970 | 392,984 | 1,014 |
| XN, native 172 mg | 123,194 | 123,295 | 101 |
| IX, micellar 172 mg | 77,826 | 86,616 | 8,790 |

This is a conditional internal inconsistency under the stated common linear aggregation. Different subsets, missing-data rules, a reporting error or other unreported processing might explain it; the available data do not select the explanation. I did not silently replace any published value.

There is also a covariance-independent uncertainty check. For the same participant vectors X and Y, the Euclidean triangle inequality for centered data implies

\[
|\mathrm{SEM}(X)-\mathrm{SEM}(Y)|\le\mathrm{SEM}(X+Y)\le\mathrm{SEM}(X)+\mathrm{SEM}(Y).
\]

The displayed native-86-mg IX entries give component SEMs 123 and 68,686 but total SEM 5,508. Under that common-record interpretation, the allowed interval would be [68,563,68,809]. The implied correlation is approximately −277.42, outside [−1,1]. Neither unknown covariance nor usual rounding rescues that interpretation. This is a compatibility check, not a hypothesis-test p-value.

The package's previous threshold 114,511.997 remains the correct arithmetic using its chosen published totals. Substituting only the displayed IX component sum would instead give 123,301.997, with the original parent multiplier held fixed. This is a sensitivity scenario, not a proposed correction; the parent totals also need reconciliation. Consequently, do not treat the precise threshold as an established biological quantity or optimize a new assay around it. Retain the symbolic identity and turn the numerical application into a source-conditional illustration.

The immediate workflow addition is small: when a conclusion depends on published aggregates, test the relevant algebraic identities and feasible uncertainty relations after checking provenance. Accurate copying and a reputable source do not guarantee joint consistency. This is triggered by an aggregate-dependent claim, not a mandatory audit of every number in every paper.
