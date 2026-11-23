# Allelopathy beyond root-length inhibition

Follow-up to the [targeted literature review](plant-allelopathy-review-2026-11-23.md).
This pass recomputed root morphology and mixture contrasts from two archived
tables and biomass contrasts from three supplements with individual
observations. It also checked how comparable those results are to measured
exudation and field outcomes.

## Root shape can change with little change in length

Maver et al. measured lettuce seedlings after 48 hours. Table 4 provides
18 treatment–endpoint results across six treatments. The table heading calls
the source percentages inhibition, but the values track signed changes in
growth relative to the control. For example, the positive diameter percentages
correspond to larger treatment means. [Maver et al., Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC7179892/)

| Treatment | Root length | Root surface area | Root diameter |
| --- | ---: | ---: | ---: |
| Gramine, 0.5 mM | −5.38% | +15.52% | +21.88% |
| Hordenine, 0.5 mM | +0.10% | +19.65% | +18.98% |
| N-methyltyramine, 0.5 mM | +5.86% | +33.43% | +26.33% |
| Gramine, 1 mM | **−14.90%** | +1.21% | **+17.39%** |
| Hordenine, 1 mM | **−25.03%** | −1.38% | **+28.74%** |
| N-methyltyramine, 1 mM | −6.39% | +15.11% | +24.50% |

The two highlighted treatments differ from the control for both length and
diameter under the paper’s endpoint-specific Tukey groupings. All six
treatments have larger mean diameters and different diameter groupings from
the control. A follow-up model could predict a vector of root traits and
test whether diameter still contributes information after accounting for
length and surface area. The table reports separate endpoint tests. Testing
the joint response requires measurements paired on the same experimental
units. [Maver et al., Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC7179892/)

## A mixture can outperform one reference and fall below another

For chamomile, Lebecque et al. report 64.5% root-length inhibition for a
two-component mixture. At the matched component doses, gramine alone gives
62.9% and hordenine alone gives 21.2%. The mixture is 1.6 percentage points
above the stronger single treatment and 6.3 points below the 70.8%
independent-action reference. The latter is one minus the product of the
two control-relative growth fractions. The mixture and the stronger single
treatment share a Tukey group. [Lebecque et al., Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC6023908/)

These are descriptive comparisons of means. The independent-action
comparison uses a shared control and the article reports one matched
combination. A test would need the replicate-block data or an uncertainty
estimate that accounts for the shared control. Estimating concentration
addition would also need better resolved single-compound dose–response
curves. The reference choice matters before interpreting interaction.

## Soil and harvest endpoint change the apparent effect

Cadot et al. compared soils conditioned by benzoxazinoid-producing maize
(BX+) and a near-isogenic benzoxazinoid-deficient line (BX−). The
reanalysis used arithmetic group means with one missing maize result
omitted. The signed percent change below uses the BX− mean as the denominator.
The study's reported effects in Experiment 1 use the midpoint of the two
means. Both scales reproduce from the same observations. [Cadot et al., Figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC9292949/) [Raw supplements and R code](https://github.com/PMI-Basel/Cadot_et_al_wheat_feedbacks/tree/6bcac64689575b3893bb88feedfe5a04b5ce3f01)

| Experiment and soil | BX+ / BX− samples | Control-relative maize dry mass change | Midpoint difference |
| --- | ---: | ---: | ---: |
| 1, Changins | 13 / 11 | −37.5% | −46.1% |
| 1, Reckenholz cooled storage | 14 / 15 | −23.8% | −27.0% |
| 1, Reckenholz fresh | 11 / 13 | −35.8% | −43.7% |
| 2, Changins | 15 / 14 | −10.9% | −11.5% |
| 2, Q-Matte | 15 / 15 | +1.1% | +1.0% |

Within Experiment 2, using the Changins mean contrast as a prediction for
Q-Matte would overstate suppression by 11.9 percentage points. The original
study detected no conditioning effect on Q-Matte shoot biomass. The positive
point estimate is descriptive. A useful test of ecological prediction would
hold out a soil, site or experiment and measure how well the effect transfers.
[Cadot et al., Figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC9292949/)

The wheat supplement offers another endpoint check. After joining biomass
to metadata by pot ID and applying the authors’ plant-count filter, the
control-relative fresh-mass changes ranged from −11.5% to −8.6% across
four cultivar–soil combinations. Dry-mass changes ranged from −3.9% to
0.0%. Four of 72 pots were excluded by the original filter. The data
show that fresh and dry mass convey different effect magnitudes, without
identifying the physiological cause. Recomputed midpoint fresh-mass
effects agree with the published values within 0.06 percentage points.
[Cadot et al., Figure 3 and Data S3](https://pmc.ncbi.nlm.nih.gov/articles/PMC9292949/)

## Follow the chemical from exudate to field outcome

- **Match exposure to the receiving plant and the sampled compartment.**
  Barley root exudation of hordenine, N-methyltyramine and tyramine fell
  by roughly two orders of magnitude over three days under the study’s
  collection conditions. Separately, estimated juglone pore-water
  concentrations under black walnut reached levels reported to inhibit
  some sensitive species but remained below the reported threshold for
  typical maize and soybean intercrops. These estimates used soil
  extracts. An exposure comparison needs the sampled compartment,
  collection time, measurement or estimation method and receptor species.
  [Barley exudation time course](https://link.springer.com/article/10.1007/s11104-022-05553-8) [Juglone field-soil study](https://pubmed.ncbi.nlm.nih.gov/17412906/)
- **Trace breakdown products across a soil gradient.** In a maize–wheat
  field study, AMPO, a microbial conversion product of MBOA, remained
  elevated in wild-type-conditioned soil through wheat growth while most
  other treatment differences in benzoxazinoids faded. Labelled DIMBOA
  produced more AMPO at one end of the soil gradient than the other.
  Hu et al. used MBOA add-back and sterilization to link carryover effects
  to soil microbiota in a different system. A source-to-product time
  series can distinguish persistent chemical markers from compounds
  supported by intervention evidence. [Gfeller et al., Figures 4–5](https://onlinelibrary.wiley.com/doi/10.1002/sae2.12063) [Hu et al., Figures 4–5](https://pubmed.ncbi.nlm.nih.gov/30013066/)
- **Check seedling and harvest results across field sites.** One field
  experiment reported over 4% greater grain yield after maize
  benzoxazinoid conditioning. A separate field experiment detected no
  overall yield effect and reported a weak within-field gradient in the
  local estimates. These are field treatment comparisons with
  genotype-based soil conditioning. Their endpoints and experimental
  units differ from direct single-compound seedling assays. [Field yield study](https://pubmed.ncbi.nlm.nih.gov/37526647/) [Field soil gradient study](https://onlinelibrary.wiley.com/doi/10.1002/sae2.12063)

## Reproduction

Run `uv run --project analysis --frozen python experiments/plant-allelopathy-context-2026-11-23/build_context_audit.py`
from the repository root. The local audit verifies the archived comparison
bundle and records the original table cells and supplement hashes in
`context-audit-v1.json`. It reads the authors' S1–S3 ZIPs from a local
checkout pinned to the linked source revision. The new Europe PMC query
timed out. The calculations use the earlier archived tables and the
authors’ GitHub supplements. Source links cover the additional
literature reviewed outside the local acquisition bundle.
