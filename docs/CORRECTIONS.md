# CORRECTIONS

> Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.

## 2026-12-25, third correction: profit created from nothing

**The world revenue result ($1,941bn) is withdrawn, and H1 is no longer settled. H2 and H3 stand.**

In the G3 and G4 game model, a country that cut its tax rate gained up to 50% more company profit, and no other country lost any. At the published equilibrium world profit was $11,402bn instead of $7,077bn (+61%). We corrected this in two ways, with the rule for judging the outcome written down first. In the first, a country gains only what the same company groups lose elsewhere. In the second, there is no such response.

| Central friction, λ = 0.25, 2024 | As published | Gains taken from elsewhere | No response |
|---|---:|---:|---:|
| World profit ($bn; 7,077 before) | 11,402 | 7,077 | 7,077 |
| World net revenue ($bn; 1,611 before) | 1,941 | 1,476 | 2,497 |
| H1, refundable credits erode revenue | falsified | supported | falsified |
| H2, profit moves from havens to hubs | falsified | falsified | falsified |
| H3, a simpler treaty does as well | supported | supported | supported |

- The corrected figures lie on both sides of the starting revenue, so the model cannot say whether revenue rises or falls.
- Also withdrawn: the $55.3bn to $116.3bn leak through refundable credits, the claim that 99.5% of it can be closed, and the 11.87% floor of M3.
- The rules engine, the cliffs (C1 to C8) and the synthetic population are not affected.

The published tables stay in the G3 and G4 reports for the record. All results, limits and cases that missed the accuracy limit: [PROFIT_CONSERVATION.md](PROFIT_CONSERVATION.md).

## 2026-12-25, second correction: the OECD examples

After the first correction we compared every test of an OECD example with the OECD text, and checked the rules we changed in the consolidated Commentary (2023). **No published result changes:** the study uses wholly owned groups without ownership chains, and for such groups the old and new fast engine give identical values (144 million compared). The faults below matter to anyone who uses the engine for other groups.

**What we said about the tests was wrong.** The first correction said that 81 of the 105 tests use the example's figures. In fact 11 of those 81 did not test the example properly:

- 4.1.5-1, 4.1.5-2 and 4.1.5-3 used other figures. For the last two the test even expected the opposite result (no top-up instead of 3, and 5 instead of none).
- 2.2.3-1 and 9.1.3-3 expected a wrong answer that the engine gave (faults 1 and 4 below).
- 2.2.4-1 had the result typed in as an input, which hid fault 2.
- 3.2.1(c)-1 used other figures, 5.3.4-2 and 9.1.1-2 only tested zeros, 4.4.7-2 left out the unclaimed amount by hand, and 10.2.1-3 put the missing corporate tax in the wrong country.

These 11 and the 24 weak tests listed in the first correction are rewritten. All 105 examples now have their own test, and each one calls the engine. Some examples contain no calculation (3.1.2-1 to 5, 10.1-1 to 4, 10.2.1-1 to 6). A few leave out a figure that a test needs (3.2.7-1 and 2, 4.3.2-9, 4.4.7-1 and 2, 9.1.1-2); there we chose one, and the test says so.

**Faults in the engine, now fixed:**

1. **Outside owners' share (both engines, Art. 2.5.2).** If the parent applies the IIR, the part of the top-up tax that belongs to outside owners is charged to nobody. The engines passed it on to the UTPR.
2. **Partly owned flow-through entities (exact engine, Art. 2.2.4).** The parent's share was measured against all income, not only the Group's part.
3. **Loss-year top-up in ownership chains (exact engine, Art. 5.4.3).** The tax went to the profitable companies of the country, or to the UTPR if there were none. It belongs to the companies whose negative tax caused it.
4. **Assets moved within the group before the rules started (exact engine, Art. 9.1.3).** The rule used the book value where the tax value was needed, and it ignored tax losses that the seller used up.
5. **Income of exactly zero (both engines, Art. 4.1.5).** Negative tax was charged only with a loss, not with an income of exactly zero.

Rules that existed only inside the tests, or not at all, are now in the engine: home tax with foreign tax credit baskets, CFC tax through transparent entities, domestic minimum tax with credits, substitute loss carry-forward, unclaimed accruals, deemed consolidation and the split of a flow-through entity's income, payroll and assets.

## 2026-12-25, first correction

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

4. **OECD example coverage.** We said the engine passes 100% of the numbered examples. Each of the 105 has a test, but 11 of those tests never use the engine (3.1.2-1 to 5, 4.4.1-1, 5.3.7(a)-1, 10.1-1 to 4) and 13 use simplified figures (4.3.2-7 to 15, 9.1.3-4 to 7). The other 81 call the engine with the example's figures; they have not been checked again one by one against the OECD text. *(Now checked; see the second correction.)*
5. **List of cliffs in the paper.** The paper's descriptions of `C4` to `C8` did not match the verified catalog (`G1_CLIFF_CATALOG.md`) and included a UTPR Safe Harbour notch that the catalog does not contain. The paper now follows the catalog.

`PREREG_V1.md` is unchanged.
