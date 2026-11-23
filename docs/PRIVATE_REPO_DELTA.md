# Plant evidence checkout delta

Verified against the local base `dcbfc6f`. The configured `origin` names
`ehfurgeson/agrochem-toxicity`. The checkout has separate pipeline and analysis
locks, the maintained `agrotox` package, the current ECOTOX response policy,
and the complete-series and quantitative plant research scripts. The public
comparator's commit ID describes a separate checkout.

| Comparator component | Local resolution |
| --- | --- |
| Plant acquisition, evidence experiments, assay regression, validation queue and accepted plant models | Existing scripts retain ownership of their workflows. |
| Joint catalog rebuild, notebook, screen, hazard review, and their docs and reproducibility resource directory | Absent from the base. Existing catalog evidence helpers include `analysis/sprint_catalog_cross.py` and `analysis/accepted_screen.py`. |
| Annona primary review CSV | Absent from the base. The Cuscuta, field and origin-counterexample reviews exist under `analysis/resources/`. |
| `notes/AGENTS/` | Absent at kickoff. |

The first code slices verify publication page integrity and native-row
provenance, then establish a reviewed observation release. Protected splits
depend on explicit primary-study lineage and exact chemical identity.
See [data readiness](DATA_READINESS.md) for local input coverage.
