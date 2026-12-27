# Which measurement could distinguish two explanations of a bulk RNA change?

**F1 synthetic design check · clinical_n = 0.** This calculation tests the [D01 measurement equation](PROTOCOL.md). It reads no observations and leaves the [negative transfer result](RESULT.md) unchanged.

At each age, let C be the group contrast in log₂ rod-to-cone cell ratio and R the corresponding contrast in log₂ per-cell rod-to-cone panel expression. The idealized model assumes positive signals, cell-specific panels, comparable capture and matched regions. It gives Y = C + R for the bulk contrast. Shifting C by any amount and R by its negative preserves Y.

| Synthetic case | C, early / late | R, early / late | Bulk Y, early / late |
|---|---|---|---|
| Null | 0 / 0 | 0 / 0 | 0 / 0 |
| Composition only | −1 / −2 | 0 / 0 | −1 / −2 |
| Expression only | 0 / 0 | −1 / −2 | −1 / −2 |
| Cancellation | −1 / −2 | +1 / +2 | 0 / 0 |

These arbitrary values illustrate ambiguity. The ages have no assigned biological times. Each age adds one bulk equation and two free parameters. Repeating bulk measurements can reduce noise while leaving the same ambiguity.

| Additional sensitivity row for (C, R) | Rank per age | Condition number (2-norm) | Worst-case absolute errors in C, R |
|---|---:|---:|---|
| None or repeated bulk [1, 1] | 1 | No unique inverse | Unbounded |
| Independent cell counts [1, 0] | 2 | 2.62 | ε, 2ε |
| Independent per-cell panel [0, 1] | 2 | 2.62 | 2ε, ε |
| Synthetic near-duplicate [1, 0.9] | 2 | 38.07 | 19ε, 20ε |

If each measured contrast has absolute error at most ε in log₂ units, each parameter error is bounded by ε times the corresponding absolute row sum of the inverse sensitivity matrix. These are deterministic error bounds under the stated model. The near-duplicate row is an algebraic stress test. No error rate or confidence interval has been estimated in tissue.

In new animals, collect matched regional counts and cell-resolved RNA to test whether their sum accounts for the bulk contrast. Cell mixing and capture changes could violate the model. Even exact separation cannot establish causal direction or visual function. Measure electrical response separately.

~~~sh
python -c 'import json; from retina_discovery.design import analyze; print(json.dumps(analyze(), indent=2, allow_nan=False))'
python -m unittest discover -s tests/discovery -p test_design.py -v
~~~
