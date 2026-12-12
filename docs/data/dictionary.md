# Data fields

| Field | Meaning |
| --- | --- |
| `full_key` | Full InChIKey identifying a chemical form. |
| `source_id`, `source_locator` | Source and location of an observation. |
| `value`, `relation`, `unit` | Reported value, qualifier and measurement unit. |
| `task`, `endpoint` | The question or biological outcome being modeled. |
| `prediction`, `observation` | A model estimate or a reported measurement. |
| `manifest`, `sha256` | File inventory and integrity hash. |

Blank values mean unknown or unavailable. Source tables and individual manifests
provide the remaining field details.
