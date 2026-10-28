# Structural analysis policies

## Analysis dependencies

Chemistry and machine learning dependencies live in the analysis environment.
The retrieval package does not require RDKit or scikit-learn. The bundled RDKit
SA scorer includes its fragment score data; runtime does not download models.
The locked environment test executes both chemistry and PCA operations.

## Formula completeness

Flat neutral formulas are parsed in full before any feature is emitted. All
118 element symbols are recognized, with a fixed common-element feature list
and an aggregate for other atoms. Unknown or unsupported syntax is not repaired
or partially interpreted. Zero means an element is absent from a valid formula;
null means composition is unavailable. Formula features cannot distinguish
connectivity, origin, herbicidal activity or stereoisomers on their own.

## Structural heuristics

Descriptors are recalculated from SMILES consistently for training and future
candidates, without toxicity, source-coverage or database identifiers as inputs.
Lipinski concerns oral drug absorption; it is retained as an exploratory
feature. Tice addresses agrochemical transport and whole-organism activity,
not demonstrated herbicidal action. Published implementations differ in logP
and hydrogen-bond definitions; our thresholds are explicitly a named proxy,
not a reproduction of the original Tice calculation. SA is the RDKit bundled
Ertl–Schuffenhauer fragment/complexity heuristic, not a synthesis route, cost,
yield, availability or sustainable-manufacturing prediction. No threshold is
used to discard candidates.

All acyclic compounds share one scaffold group, conservatively preventing
acyclic analogues crossing folds. Salts/mixtures remain review rows; curated
parent normalization is future work. No tautomer normalization is claimed.
Charged structures may yield unsupported flat formulas while retaining usable
structural descriptors. Formula and structure statuses remain independent.

## Independent origin and activity

Natural occurrence and herbicidal action overlap. A natural herbicide is both
natural and active; a mutually exclusive herbicide/natural label discards this
fact. Existing selection membership remains a diagnostic of curation, not
proof of herbicidal activity. Reviewed positives and explicit tested negatives
must follow one activity policy. Unknown activity is excluded from supervised
training; missing evidence never supplies a negative. Citations and context
are mandatory but need human scientific review before training: schema
validation alone cannot establish comparable assays or a meaningful threshold.
Conflicting identities/labels must be reconciled explicitly, never last-write-wins.
