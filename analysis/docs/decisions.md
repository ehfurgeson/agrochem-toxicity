# Structural analysis policies

## Analysis dependencies

Chemistry and machine learning dependencies live in the analysis environment.
The retrieval package does not require RDKit or scikit-learn. The bundled RDKit
SA scorer includes its fragment score data; runtime does not download models.
The locked environment test executes both chemistry and PCA operations.
