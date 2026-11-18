# Parthenium dose-response evidence

The study tested seven purchased chemical standards and a mixture against two
weed species in Petri dishes. It reported week-one germination, root length
and shoot length. The authors used LC–MS on a separate leaf extract to assign
occurrence leads. The study's compound standards and its extract annotations
are separate observations. The caffeic acid mass calculation in section 5.6
is inconsistent with the concentration heading, so concentrations stay
nominal. See [Bashar et al.](https://doi.org/10.3390/toxins14080561).

```powershell
$run = 'experiments/import-expansion'
curl.exe -fLsS -o "$run/raw/parthenium-publisher.xml" https://mdpi-res.com/d_attachment/toxins/toxins-14-00561/article_deploy/toxins-14-00561.xml
uv run --project analysis --locked python -X utf8 analysis/parthenium_panel.py --source "$run/raw/parthenium-publisher.xml" --output "$run/parthenium-review"
```

Tables 4–6 and 8–10 contain 210 dose points for individual compounds and 30
mixture dose points. The extraction preserves measured means, reported
standard errors, original cells, and the published and recomputed percentages
of inhibition. Controls repeat across chemical rows and shared observations
remain associated with a single study. When the printed and recomputed
percentages differ by more than one percentage point or assign different
response bands, the point remains under review. The 40% high and 20% low
cutoffs are descriptive within each species, dose and endpoint.

Named structures from Table 3 support mapping vanillic acid, trans-ferulic
acid, and p-anisic acid. Four other standards and the blend remain in the
response table with identity holds. These data support dose- and
species-specific inhibition. They leave field efficacy, crop selectivity,
natural origin confirmation, and human safety open.

The study's `panel.csv` can be passed to `public_panel.py` using
`--extra-literature`. Each named standard gets one score row within this
study. Multiple records for a standard retain their distinct source
locators. Conflicting structure assertions prevent scoring. The integrated
screen also uses valid structures from additional literature panels as
queries against the high-LD50 catalog pool.
