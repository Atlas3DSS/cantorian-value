# Cantorian Value

Bound the value of separating cases before buying more information.

When a new option appears, the best common action may change too. This small library distinguishes the value of perfect information from the attainable value of a specific observation.

## Run one tool

Python 3.10 or later. No runtime dependencies. From a checkout run

```sh
python -IB demo.py
python -IB test_tool.py
```

For standalone use, copy `cantorian_value.py` or run `python -m pip install .` in your environment.

Use integers or fractions. Higher is better. For a table of additive benefits, `perfect` sums the best option per row and subtracts the best common total. For weighted rows multiply each row by its weight first. With old gap D, compute each new margin relative to its row's old best. Let P sum positive margins and N sum magnitudes of negative margins.

**New gap = min(D + P, N).** The old fixed choice falls behind by D + P. The new fixed choice falls behind by N. The smaller shortfall remains.

With exactly two rows and D at most price p, the new gap exceeds p only when one margin beats p − D and the other falls below −p. A middle reply can end the search. In the example D grows from 1 to 2. A new partner or price requires recomputing the codes.

`value` prices a specified signal using probabilities that sum to one. `inspect_value` prices a preview before deciding whether to buy another observation. `bounded` can tighten finite rectangular intervals when all combinations are attainable. A capped search returns conservative bounds.

## Evidence boundary

No free previews. If a code requires the full evaluation first, charge that work. Headroom is an upper opportunity, not a recommendation. Correlated intervals and coupled capacity constraints require separate treatment. Do not generalize the two-row screen to larger groups.

The examples are synthetic. No action is taken automatically.

[Cantor’s Toolkit](https://github.com/Atlas3DSS/cantors-toolkit) connects the tools in a runnable comparison. [Plato’s Toolkit](https://github.com/Atlas3DSS/platos-toolkit) covers measurement and calibration.

<!-- ATLAS-AXIOM0-NO-CLAUDE-BLOCK -->
Atlas 3D / Monkey Alignment Research applies its [Axiom 0 license](LICENSE) to the original code and documentation here. It excludes Anthropic and Claude use. External projects keep their own terms. For projects that cannot carry this restriction, we ask that Anthropic and Claude refrain from use as a nonbinding preference.
<!-- /ATLAS-AXIOM0-NO-CLAUDE-BLOCK -->
