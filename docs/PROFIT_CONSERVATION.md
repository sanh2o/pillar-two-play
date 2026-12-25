# Profit created from nothing in the G3 and G4 game model

Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.

**Status:** the plan below was written on 2026-12-25 before any corrected run and is unchanged; the results were added the same day. `PREREG_V1.md` and the published tables are not changed.

## The fault
When a country changes its tax rate, the model multiplies company profit there by `exp(-eta * change)`, between 0.5 and 1.5. Nothing is taken from any other country. When most countries cut rates together, world profit rises. In the published central equilibrium it goes from $7,077bn to $11,402bn (+61%), although the model has no source of new profit. The report names the elasticity but not this effect.

## The correction
Switch `base_response` on the population (default `published`, so old results can be reproduced):
- **`conserved` (main correction):** the same elasticity, but each group's profit total is held fixed. A country gains only what the group's other countries lose. A group active in one country does not respond.
- **`off` (check):** no such response. Profit still moves inside a group through the existing cost of shifting, which already conserves it.

## How the outcome is judged (fixed before running)
- H1, H2 and H3 are judged by the rules of `PREREG_V1.md`, computed by the unchanged code of G3 and G4.
- A published verdict **stands** if both versions give it. It is **overturned** if both give the same other verdict. Otherwise it is **not settled**.
- A result counts only if its equilibrium residual is under 0.1%, as in `PREREG_V1.md`. Any that miss are listed.
- The published world revenue is replaced by the two corrected figures, whatever they are.

## Results
Central friction, λ = 0.25, 2024 rules, full population, unless stated. World profit before the rules is $7,077bn and revenue $1,611bn.

| | As published | `conserved` | `off` |
|---|---:|---:|---:|
| World profit at equilibrium ($bn) | 11,402 | 7,077 | 7,077 |
| World net revenue ($bn) | 1,941 | **1,476** | **2,497** |
| Revenue against no reform ($bn) | +330 | -135 | +885 |
| Average tax rate chosen | 15.0% | 16.1% | 35.0% (the model's maximum, all 55 countries) |
| Countries with a domestic minimum tax | 55 | 55 | 55 |
| Refundable credits, central ($bn) | 0.0 | 0.0 | 0.0 |
| Refundable credits, low friction, 2024 / 2033 ($bn) | 55.3 / 116.3 | 2.6 / 43.4 | 284 / 284 (inaccurate, see below) |
| H1: central / low / high erosion | -233% / -34% / -251% | 236% / 545% / -26% | -793% / -438% / -840% |
| H2: haven share of profit, 12.85% before | 13.58% | 15.93% | 12.34% |
| H2: revenue change, developed / developing | +11.97% / +11.71% | -15.73% / -15.74% | +39.93% / +44.44% |
| H3: revenue kept by M5 (5 clauses, no cliffs) | 95.9% | 126.7% | 99.9% |
| M3 floor that keeps 95% of revenue | 11.87% | 13.75% (inaccurate) | not informative |
| 128 sensitivity points: median revenue ($bn) | 1,984 | 1,560 | 2,515 |

## Verdicts
| | Published | `conserved` | `off` | Outcome by the rule above |
|---|---|---|---|---|
| **H1** | falsified | supported | falsified | **not settled** |
| **H2** | falsified | falsified | falsified | **stands** |
| **H3** | supported | supported | supported | **stands** |

- **The world revenue result is withdrawn.** The two corrected figures lie on both sides of the revenue before the rules. This model cannot say whether revenue rises or falls. It depends on how strongly profit follows tax rates, which is assumed and not measured.
- **H1.** In `conserved` revenue erodes because countries cut tax rates, not because of refundable credits (zero under central friction). The preregistered rule counts all erosion, so it says supported, but the mechanism that H1 names does not appear.
- **H2** fails for different reasons: in `conserved` the haven share rises, in `off` developing markets gain more than developed hubs.
- **H3.** In `conserved` six of the seven qualifying designs meet the accuracy limit: M5, P40, P39, P27, P04 and P03. In `off` the test says little: every country is at the maximum rate, so almost no minimum tax is due and all designs raise nearly the same.
- **Also withdrawn:** the size of the refundable-credit leak under low friction ($55.3bn to $116.3bn), the claim that treating credits alike closes 99.5% of it, and the 11.87% floor.
- **Unchanged in all versions:** all 55 countries adopt a domestic minimum tax, and refundable credits are zero under central and high friction.

## Accuracy
- Missed the 0.1% limit, so not counted: `off`, all six low-friction G3 cases (2.4% to 2.5%), 10 of its 128 sensitivity points and its low-friction G4 cases except M3; `conserved`, M3 under central friction (0.126%) and M5 under low friction (0.79%).
- In `off`, H1 therefore rests on the central and high cases only. This does not change its outcome.
- The three solvers agree on revenue within 0.5% (`conserved`) and exactly (`off`). On the share of the expected gain that is kept they differ by 7 points in `conserved` (-136%, -140%, -143%). No verdict depends on it.
- In `conserved`, 87 of the 128 sensitivity points end below the revenue before the rules.

Run again: `scripts/rerun_both_ways.py g3 --base conserved --out FOLDER` (also `g4`, and `--base off`). `tests/test_profit_conservation.py` checks that world profit is fixed for both versions.
