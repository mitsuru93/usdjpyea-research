# USDJPY HYP-048 — F05 Short 14400s Lifecycle Control: Result V1

- Hypothesis: USDJPY-HYP-048
- Work: USDJPY-F05-SHORT-14400S-LIFECYCLE-CONTROL-001
- Decision: PASS_HYP048_FROZEN_VALIDATION_PENDING_TECHNICAL_QUALIFICATION
- Selected candidate: C1_F05_SHORT_EXIT_AT_14400S_IF_NONPOSITIVE (frozen)
- Live / production authorized: no / no
- 2025H2 accessed: no

## Study

Baseline C0 is the frozen HYP-045 A3, unchanged. C1 adds one rule: for F05
Short positions, at the first executable Ask tick at or after entry + 14,400
seconds, exit if the position PnL is nonpositive. C2 adds MFE/giveback
conditions on top of C1. Only the preregistered C1/C2 were compared
(14 preregistered gates, analysis 2020–2024, Dukascopy tick lineage).

## Analysis 2020–2024 (portfolio / full-equity)

| Candidate | Net JPY | PF | Full-equity DD JPY | Red months |
| --- | ---: | ---: | ---: | ---: |
| C0 (A3) | 98,762 | 1.137 | 40,913 | 20 |
| C1 | 147,691 | 1.230 | 35,531 | 18 |
| C2 | passed all 14 gates; not selected (C1 ranked first) | | | |

C1 and C2 both passed all 14 gates; C1 was selected and frozen. C1 is not
profitable in every month (42 of 60 months positive).

## Frozen validation 2025H1 (opened only after freeze, no retuning)

| Candidate | Net JPY | PF | Full-equity DD JPY | Red months |
| --- | ---: | ---: | ---: | ---: |
| A3 (frozen record) | 1,399 | 1.013 | 25,268 | 3 |
| C1 | 19,043 | 1.226 | 16,091 | 3 |

Noninferiority: PASS. C1 exceeded A3 in all six months of 2025H1. The A3
validation figures reproduce the frozen HYP-045 record exactly.

## Execution note

The evaluation was run on 2026-12-09 with the unmodified preregistered
evaluator (core main 7a8a2aef345be517c6923d1e861399e6dee0f2b8) on Colab CPU.
The earlier BLOCKED outcome for this work was an execution-path failure
(stale source SHA in the old worker definition), not a hypothesis result.
Full receipts and ledgers are transcribed in
`configs/research/usdjpy_hyp048_result_v1.json`.

## Next step

Desktop Rakuten MT4 technical qualification (compile + backtest) of C1.
Under the standing acceptance rule, C1 replaces A3 only if the MT4 results
also exceed the frozen baseline.
