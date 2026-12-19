# Kasseline | Fixed-point analysis of two colorectal cancer models

Can a Boolean network sustain a particular pattern of proliferation and apoptosis signals when two nodes are switched off together?

**In both models, switching off `BRAF_P` and `MTORC1_P` together rules out the pattern at every fixed point, for every input assignment.** Switching off either node alone still allows the pattern under at least one shared input assignment.

Kasseline is the SAT solver that found this pair. This repository contains the evidence and a standalone checker. You can verify the result without installing Kasseline.

> The result concerns two mathematical models. It does not establish cell death, synthetic lethality, or a treatment effect.

## Quick start

Extract the ZIP and open a terminal in the folder containing `verify.py`.
Use Python 3.10+ and GCC on Linux, WSL or Windows (MinGW-w64). On Windows run `python -B verify.py` in the extracted folder. The Windows build maps getc_unlocked to standard getc at compile time and leaves the upstream file unchanged. No Python packages or downloads are required.

```bash
python3 -B verify.py
```

Python checks file hashes and the SAT witness. The script compiles the included
upstream C source in a temporary directory, then runs **drat-trim** separately
on each original CNF and its DRAT file. Look for `s VERIFIED` twice and this final line on success:

```text
PASS  SAT witness checked by Python | UNSAT 268 and 269 verified by drat-trim
```

A missing compiler, timeout, unsuccessful exit or missing verdict stops the check.
There is no Python fallback for UNSAT. For an existing installation use
`python3 -B verify.py --drat drat-trim` or supply an absolute executable path.

### Independent replay without Python

To bypass the wrapper entirely, run these commands from the extracted directory.
They check only the two UNSAT instances.

```bash
gcc third_party/drat-trim/drat-trim.c -Dgetc_unlocked=getc -std=c99 -O2 -o drat-trim
./drat-trim 268/problem.cnf 268/proof.drat
./drat-trim 269/problem.cnf 269/proof.drat
```

These CNFs already contradict by unit propagation. A successful verdict certifies
UNSAT even when the checker does not need the proof body. It does not certify
every intermediate proof step, the model encoding or any biological effect.

## What the result means

A **fixed point** is a state in which applying the network's update rules leaves every node unchanged. Switching a node off replaces its rule with the constant zero.

We defined the **target pattern** as at least three of five Proliferation bits on and all five Apoptosis bits off. The thresholds describe this experiment and have no assigned clinical meaning.

| Model | No change | Only `BRAF_P` off | Only `MTORC1_P` off | Both off |
| --- | --- | --- | --- | --- |
| 268 · GSE1323 | Possible | Possible | Possible | Impossible |
| 269 · GSE8671 | Possible | Possible | Possible | Impossible |

**Possible** means the checker has a concrete example. The six examples in the first three columns share one assignment to the 47 inputs. Under those same inputs, the checker also verifies a fixed point in each model with both nodes off and at most two Proliferation bits on. Apoptosis is unrestricted in those two examples.

**Impossible** means that even with all 47 inputs free, no fixed point satisfies the target pattern. This does not guarantee that every input assignment has a fixed point, or that a particular starting state will reach one.

## How the evidence fits together

```mermaid
flowchart TD
    M[Two Boolean models] --> C[CNF encoding]
    C --> K[Kasseline]
    K --> S[One SAT witness for eight states]
    K --> U[Two UNSAT counterexample queries]
    S --> V[Independent checks]
    U --> V
```

The archived run stopped at the first successful pair, on trial 1,023. It did not rank all 8,385 candidate pairs. See [Methods and provenance](METHODS.md) for the selection rules, variable maps and formula sizes.

## Optional checks

### Rebuild the formulas from the original models

Download the [pinned Biodivine Boolean Models archive](https://github.com/sybila/biodivine-boolean-models/archive/314b2fed94689c38d3aaaf8101ed622b3501c7f7.zip) as `source.zip` in the repository folder. Leave it compressed.

```bash
python3 -B verify.py --source source.zip
```

This checks both model hashes, reconstructs the encodings, compares variable maps and evaluates all eight states against the original Boolean rules.

## Sources and attribution

- [CRC molecular interaction map](https://zenodo.org/records/7104858) · Original model record
- [Biodivine Boolean Models](https://github.com/sybila/biodivine-boolean-models/tree/314b2fed94689c38d3aaaf8101ed622b3501c7f7/models) · Models 268 and 269
- [Upstream drat-trim](https://github.com/marijnheule/drat-trim/tree/2e3b2dc0ecf938addbd779d42877b6ed69d9a985) (unmodified C source, [MIT license](third_party/drat-trim/LICENSE))

**Project author** · Mehmet Kececi  
**Solver version** · Kasseline 3.5.0-beta2-alpha4-l2

When citing this experiment, include the repository URL and commit hash alongside the model sources. The Kasseline solver source is not included.
