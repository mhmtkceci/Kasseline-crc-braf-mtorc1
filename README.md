# Kasseline CRC · Fixed-point verification

**One SAT witness, two UNSAT checks, no solver installation.**

In two colorectal cancer Boolean models, fixing `BRAF_P` and `MTORC1_P` to zero excludes a specified high-proliferation, apoptosis-off fixed point across all input assignments. Each single clamp still permits that pattern in a shared input context.

This is a result about model equations. It establishes no cell death, synthetic lethality, drug efficacy or clinical benefit.

## Verify in seconds

Download and extract this repository. From its root, run Python 3.10+ with no packages or network access.

```bash
python3 -B verify.py
```

On Windows use `py -3 -B verify.py`. Expected output

```text
SAT    proposal v_BRAF_P v_MTORC1_P 43960 clauses checked
UNSAT  268 unit conflict
UNSAT  269 unit conflict
PASS  archived CNF claims
```

The checker verifies file hashes, every proposal clause and the selected pair. It derives both contradictions directly by unit propagation. It does not need to trust Kasseline or read proof steps for this check.

## What was tested?

| Model | Baseline | BRAF_P off | MTORC1_P off | Both off |
|---|---|---|---|---|
| 268 · GSE1323 | B exists | B exists | B exists | B impossible, L exists |
| 269 · GSE8671 | B exists | B exists | B exists | B impossible, L exists |

**B** requires at least three of five Proliferation bits on and all five Apoptosis bits off. **L** requires at most two Proliferation bits on, with apoptosis unrestricted. These are experimental bit predicates.

All eight existence claims share one assignment to 47 inputs. The two impossibility claims allow all inputs. L need not exist for every input. A clamp replaces a node update rule with constant zero.

## Audit the original models

Download the [pinned BBM ZIP](https://github.com/sybila/biodivine-boolean-models/archive/314b2fed94689c38d3aaaf8101ed622b3501c7f7.zip) as `source.zip` and leave it compressed.

```bash
python3 -B verify.py --source source.zip
```

This also checks the original model hashes, reconstructs the encodings, checks variable maps and evaluates all eight witness states against the Boolean rules.

## Check the proof files

With [drat-trim](https://github.com/marijnheule/drat-trim) installed, run

```bash
python3 -B verify.py --drat drat-trim
```

Both inputs already contradict by unit propagation, so a checker can accept them without using the proof body.

[Methods and provenance](METHODS.md) · [Original CRC model record](https://zenodo.org/records/7104858)
