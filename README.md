# 3 of 12 coronary sound studies name both a comparison method and an accuracy measure

Prepared for Nilocas by Rounak Das, 16 December 2026

Angiography or a flow reserve measure appears in 7 records. In 4, a main or secondary outcome explicitly names an accuracy measure. The overlap gives a short reading list for a team deciding how to document a comparison of a chest sensor with imaging.

## Data and checks

Pulled on 16 December 2026.

- [ClinicalTrials.gov structured records](https://clinicaltrials.gov/api/v2/studies?query.term=%22CADScor%22+OR+%22CAD-det%22+OR+%22CADence+system%22+OR+%22heart+sound%22+OR+%22phonoCardiography%22+OR+%22coronary+sound%22+OR+%22acoustic%22&countTotal=true&pageSize=1000&fields=BriefSummary%2CNCTId%2CBriefTitle%2CCondition%2CInterventionName%2CInterventionType%2CStudyType%2CPhase%2COverallStatus%2CLeadSponsorName%2CStartDate%2CEnrollmentCount%2CEnrollmentType%2CPrimaryCompletionDate%2CPrimaryCompletionDateType%2CResultsFirstPostDate%2CPrimaryOutcomeMeasure%2CPrimaryOutcomeTimeFrame%2CSecondaryOutcomeMeasure%2CSecondaryOutcomeTimeFrame%2CMinimumAge%2CMaximumAge%2CSex%2CLocationCountry%2CStudyFirstPostDate&query.cond=Coronary+Artery+Disease+OR+Chest+Pain+OR+Coronary+Stenosis)

The search covered coronary disease, chest pain and stenosis. Titles had to identify a coronary target or coronary device. The title, intervention or summary had to name an acoustic approach or a CADScor, CADence or CAD-det system. We excluded withdrawn or zero enrolment records. Reference terms were checked across these fields, conditions and outcome names. Accuracy terms were checked only in primary and secondary outcome names.

One point for an angiography or flow reserve term and one for a named accuracy term. Ties favour actual enrolment, larger counts and then the ID.

These are mentions. A scan may only be part of the background or an entry criterion. Terms can be absent even when a procedure was used. CT means computed tomography. Accuracy terms include accuracy, sensitivity, specificity, predictive value and area under a curve (AUC). Read the protocol before using any reference test or definition of disease. Nothing here compares device accuracy.

## Reproduce the analysis

Use Python 3.12 and curl. In a new virtual environment run the following commands in this directory.

```sh
python analyse.py
python render.py
```

The analysis downloads public data into a local .cache directory. Use a fresh directory to check for source revisions. It writes data.csv, analysis.json and quality-report.txt, including ten rows sampled with seed 161226. The second script builds index.html. Open it directly in a browser. Data are embedded in the page and search works locally.

The published text reflects the dated extract. Check the findings, order and suggested follow-up questions before using a later release. Original data rights remain with the respective publishers.
