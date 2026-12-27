# Vintage Guard v0.3.0

## Study description

AI-assisted research on economic forecasting and model evaluation. Vintage Guard combines Python and Lean 4 with a 2014–2023 study of GDP revisions using World Bank and UN data.

## Study keywords

ai-for-economics, economics, economic-forecasting, forecast-evaluation, gdp, data-revisions, machine-learning, formal-verification, lean4, python, reproducible-research, combinatorial-optimization

## Release title

Vintage Guard v0.3.0 — GDP revisions and the stability of model comparisons

## Release notes

Version 0.3.0 of **Vintage Guard** brings together two results on the evaluation of economic forecasts.

### When can a model lose its lead?

Two complete GDP releases can favour the same model even when a partial update reverses the comparison. We derive an exact criterion for reversal and compute the minimum number of rows that must be coordinated across all eligible top-k lists.

### How large must a simultaneous update be?

We construct rankings for which every specified pair of revisions can be separated in some optimal plan, yet the smallest possible maximum batch size grows without bound across instances. On those same rankings, permitting temporary ties reduces the minimum peak to two.

### Evidence and reproduction

The 2014–2023 backtest uses archived World Bank inputs and later UN evaluation data. Of 120 forecast comparisons, 47 require a batch of at least three rows to preserve a strict lead. Allowing temporary ties reduces the minimum peak in 84 cases. These counts describe possible intermediate states under the specified update rules.

The release includes a 13-page research note, Python code, Lean 4 proofs, frozen rankings, derived labels and five verified schedules for the 2020 GDP-per-worker example.

From the `VintageGuard/` directory, run `python3 src/reproduce.py --check` with Python 3.12. To check the formal statements, run `python3 src/check_lean.py` with Lean 4.19.0.

OpenAI Codex assisted with derivations, formalization, programming, analysis and drafting.

## Citation

See [CITATION.cff](../CITATION.cff) for the author and [REFERENCES.txt](REFERENCES.txt) for the data sources and literature.
