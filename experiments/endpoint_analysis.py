"""Rebuild source-specific endpoint evidence from selected raw caches."""

from pathlib import Path

from agrotox import __version__
from agrotox.coverage import load_definitions
from agrotox.epa_workflow import build_epa_hazard_offline
from agrotox.inputs import load_queries
from agrotox.storage import save_table
from agrotox.workflow import build_offline


def build_sources(data: Path, definitions_path: Path):
    """Return current PubChem and optional EPA analyses on the same selection.

    A missing crosswalk means EPA was not run; a missing approved hazard cache
    remains an error. Processed legacy experiment products are never consumed.
    """
    queries = load_queries(data / "compounds.csv")
    definitions = load_definitions(definitions_path)
    pubchem = build_offline(data, queries, definitions)
    epa = None
    if (data / "epa_identity_crosswalk.parquet").exists():
        epa = build_epa_hazard_offline(data, queries, definitions)
    return definitions, pubchem, epa


def export_epa(analysis, data: Path, definitions_path: Path):
    """Save normalized EPA evidence, reviews, and context-aware summaries."""
    import agrotox

    package = Path(agrotox.__file__).resolve().parent
    sources = [*(Path(path) for path in analysis.dependencies),
               data / "compounds.csv", definitions_path, Path(__file__),
               *sorted(package.rglob("*.py"))]
    for name, frame in analysis.tables.items():
        save_table(data / "epa_analysis" / f"{name}.parquet", frame, sources,
                   code_version = __version__)
