# CORRECTIONS

> Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.

## 2026-12-25

Found by an exploratory search of the rules engine, run after publication.

1. **Profit with negative tax (both engines).** With positive GloBE Income and negative Adjusted Covered Taxes, OECD Example 5.2.1-1 requires the negative tax to be set aside and carried forward. The engine did not do this. For Year 1 of that example it gave a top-up of 45 instead of 30. The test for the example checked only Year 2. Both engines are fixed and Year 1 is now tested. No synthetic group is in this situation, so no published result used the wrong figure.
2. **Loss years (fast engine).** `vectorized.py` left out the additional top-up of Art. 4.1.5, although its description said it matched the exact engine. The comparison test used only profitable companies. The fast engine is fixed, and the test now includes losses and negative tax.
3. **An assumption that was not stated (G3 and G4).** The game model charges no top-up in a loss year. That is right only if every group elects the Excess Negative Tax Expense carry-forward, which the OECD guidance allows (Example 4.1.5-5). The assumption is now stated, and G3 and G4 were run both ways:

   | Result (central friction, λ = 0.25, 2024) | As published: carry-forward elected | Loss-year top-up charged |
   |---|---:|---:|
   | Static GloBE revenue ($B) | 1,710.541 | 1,710.811 |
   | G3 equilibrium revenue ($B) | 1,941.208 | 1,941.478 |
   | H1 central erosion | -232.75% | -232.11% |
   | H2 revenue gain, developed hubs / developing markets | 11.97% / 11.71% | 12.00% / 11.71% |
   | M3 / M5 revenue kept (H3) | 95.22% / 95.94% | 95.21% / 95.92% |
   | Verdicts H1 / H2 / H3 | falsified / falsified / supported | the same |

   The rerun with the published assumption gave exactly the published numbers. Charging the top-up adds about $0.27B (0.01%), all of it in Spain. All 18 core scenarios still converge, and the same seven mechanisms qualify for H3. Mechanisms with a smooth taper charge nothing on a loss by design, so M3, M4 and M5 collect the same revenue in both runs.

4. **OECD example coverage.** We said the engine passes 100% of the numbered examples. Each of the 105 has a test, but 11 of those tests never use the engine (3.1.2-1 to 5, 4.4.1-1, 5.3.7(a)-1, 10.1-1 to 4) and 13 use simplified figures (4.3.2-7 to 15, 9.1.3-4 to 7). The other 81 call the engine with the example's figures; they have not been checked again one by one against the OECD text.
5. **List of cliffs in the paper.** The paper's descriptions of `C4` to `C8` did not match the verified catalog (`G1_CLIFF_CATALOG.md`) and included a UTPR Safe Harbour notch that the catalog does not contain. The paper now follows the catalog.

`PREREG_V1.md` is unchanged.
