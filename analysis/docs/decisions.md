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
