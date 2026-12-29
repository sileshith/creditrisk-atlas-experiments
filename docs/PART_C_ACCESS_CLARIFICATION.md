# Prospective Part C data-access clarification

The approved preregistration commit is 6afbe520b541e421f6bd1a91ef2aaaffe9476c08. This clarification precedes experimental fitting and changes no formula, feature, seed, estimator or evaluation procedure.

An isolated ingestion process may read canonical final status from the accepted archive solely to reproduce eligibility and populate a private outcome vault. It may read final-period rows for membership validation without opening those outcomes to model development. This is distinct from learning from those outcomes.

Development receives an exact Protocol A feature matrix and permitted label views. For Models 2-4, a view contains approved rows and their outcomes only. Rejected outcomes are not represented by a sentinel in a full supplied label vector. The vault denies requests for rejected labels and denies all final-period labels before the global lock. Selection inputs keep FICO separate from the predictor matrix. Model 1 receives an isolated privileged development view only after Models 2-4 development completes.

The evaluation process can request final labels only after validating the global development lock. Ingestion, view generation, modeling and evaluation access events are recorded as aggregate access counts and roles, without individual identifiers. The guards and their positive controls are tested against the actual implementation on explicitly made-up fixtures. They establish application-level access boundaries, not a claim that a malicious process with filesystem privileges could not inspect private scratch files.

All real-data rows, outcome arrays, predictions and fitted models remain in private temporary storage. Only approved aggregate evidence enters Git. Existing raw archives, original Atlas files, prior numerical evidence and the preregistered plan remain unchanged. Part D is not authorized.
