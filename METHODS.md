# Methods and provenance

## Scope

Kasseline (CA-QCA-CDCL 3.5.0-beta2-alpha4-l2) produced the archived witness and proofs in trial 1023. This package verifies that result independently. It excludes the solver, its search code and the preceding trial logs. It makes no speed, priority or exhaustive-screen claim.

The [Biodivine Boolean Models collection](https://github.com/sybila/biodivine-boolean-models/tree/314b2fed94689c38d3aaaf8101ed622b3501c7f7/models) supplies models 268 and 269. See the [CRC molecular interaction map](https://zenodo.org/records/7104858) and the original model metadata for attribution. The two networks share structure and do not constitute independent patient cohorts for validation.

## Logic

For each model and each unclamped node, require its value to equal its Boolean update evaluated in the same state. Self-inputs are free. Clamped nodes instead equal zero. Node names denote formal variables. The suffixes on both output families are the base name and _b2 through _b5.

The proposal selects two ordered-by-name nodes from 130 common internal candidates (8,385 unordered pairs). It includes 1,022 prior pair exclusions. The source audit checks their distinctness and form, without certifying the outcomes of earlier trials. They do not enter either counterexample formula.

| Directory | Variables | Clauses | Evidence |
|---|---:|---:|---|
| proposal | 6,224 | 43,960 | model.bits, one bit per variable starting at 1 |
| 268 | 792 | 2,090 | proof.drat |
| 269 | 789 | 2,081 | proof.drat |

Each directory includes problem.cnf and problem.map.json. Each map records shared inputs, selectors and worlds. Each world lists the model ID, active selector indices, fixed nodes, B predicate flag and node-to-variable map.

For each model the counterexample query asks whether any input and any fixed point can satisfy B under both clamps. A contradiction rules this out. The proposal independently witnesses L under both clamps in one context. B and L are not complements.

## Limits

The analysis does not address initial states, reachability, cycles, biological viability, treatment response or novelty. A fixed point is a state consistent with every update. The existence of a state gives no probability of observing it.

SHA256SUMS detects changes relative to the supplied manifest. It is not a digital signature. The optional source audit uses the archived encoding logic. Python checks the SAT assignment. The upstream drat-trim executable checks the UNSAT claims.
