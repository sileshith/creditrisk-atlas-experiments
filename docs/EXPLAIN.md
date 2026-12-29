# Phase 1 explained in simple English

## What question am I answering?

How are records in the rejected archive different from loans in the accepted archive? A credit-risk model trained on accepted loans is learning from a selected part of the original lending population. This study describes what can and cannot be learned about that selection.

## Main steps

1. **Check the two original files.** Compute SHA-256 for each compressed archive, then read every record in bounded batches. Record column names, missing values, date ranges and row totals. A hash identifies the exact file used. No raw records are saved or committed.
2. **Decide what can fairly be compared.** Similar names are not proof of equal meaning. Read the historical dictionary reproductions and document every candidate field in [FIELD_COMPARABILITY.md](FIELD_COMPARABILITY.md). For example, the accepted listed amount can change during underwriting, while the rejected amount is the request. Do not compare those as the same measurement.
3. **Respect time.** The accepted record's date is a funding month, while the rejected record's date is an application day. Group by year for descriptive purposes only. The historical dictionary also reports a score-family change in November 2013. Keep the score out of cross-archive comparisons.
4. **Use comparable recorded attributes.** Convert DTI to percentage points, group employment lengths consistently, and coarsen geography into broad regions or first ZIP digit. Count missing and invalid values separately. Never fill rejected repayment outcomes.
5. **Compare the distributions.** For each year, show the total and valid counts, proportions in fixed bands, percentage-point differences in key bands, and a measure of overlap. Compare percentages among valid records, keeping the coverage denominators visible. Pooled results are supplemental.
6. **Interpret cautiously.** Different distributions are evidence of selection or other archive-population differences, not evidence that rejection causes outcomes. The original Atlas cohort is a further selected, resolved subset of accepted loans; this audit does not directly measure its performance on rejected applications.
7. **Make the work reproducible.** Run the pipeline using your two original archives, then regenerate the aggregate charts, executed notebook and summary from saved output. Tests check transformations and totals. No live underwriting or experiment is run.

## Five likely FICO interview questions

**1. Why can you not label rejected applications as bad loans?**

Because repayment under a granted loan was never observed for those applicants. Assigning a label would create unsupported training targets.

**2. Why do you compare by year?**

Lending practices, the economy, archive composition and recorded variables can change over time. Yearly views avoid hiding those changes in one pooled number, although funding and application dates differ.

**3. Can you compare the risk score directly?**

No. A reproduced dictionary reports a change between FICO and VantageScore around November 5, 2013. The accepted file contains a FICO interval, and version and timing equivalence cannot be verified.

**4. What does the overlap measure tell you?**

It measures how similar the two distributions are after using the same fixed categories. Low overlap warns that accepted records cover a different mix of observed attributes. High marginal overlap does not prove the two groups are identical or comparable on every feature together.

**5. What does this mean for the existing model's validity?**

Atlas estimates historical risk for older, resolved, accepted loans. Its held-out metrics do not establish accuracy on rejected people or on the full applicant population. I would request well-defined, representative outcome data and validated feature timing before expanding the intended use.

The DTI gap may partly reflect lending rules. It is not evidence of default risk. Employment length is a data quality warning, not a population finding. Secondary sources report the November 2013 change from FICO to VantageScore. The original version-specific dictionary remains unavailable.
