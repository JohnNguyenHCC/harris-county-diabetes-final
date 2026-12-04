# Validation Record

| Check | Evidence |
| --- | --- |
| Source and output reconciliation | 1,110 input rows, 1,110 retained, 0 excluded. See [filter decisions](filter_decisions.csv). |
| Source agreement | Five source values per retained tract were compared after parsing, including both interval endpoints. All 5,550 checks matched, and all 1,110 derived interval widths checked out. |
| Coverage | 370 of 370 retained in each of the three observed adult population groups. Median interval widths were 3.4, 3.5 and 3.1 percentage points in ascending population groups. See [coverage table](coverage_by_adult_population.csv). These groups cannot establish demographic representativeness. |
| Geography reference | Five of 1,115 Harris County IDs in the 2020 Census Gazetteer were missing from the CDC extract and zero CDC IDs were missing from the reference. See [geography gaps](geography_gaps.csv). |
| Blanket baseline | Zero of 1,110 rows would survive a rule requiring every input field to be populated. Fourteen unrelated columns were entirely blank. |
| Visual sample | The assistant visually compared 30 side-by-side records, 10 per observed population group. It found zero visible differences in ID, adult population, prevalence or interval endpoints. This supports a transcription check only. John’s personal review is pending. |

The [review worksheet](manual_review_sample.csv) uses a fixed seed (20261123) and contains the source and output values side by side. Compare each pair and record any problem and its tract ID in the release notes. The [run summary](run_summary.json) is generated from the full run.

During the midterm acquisition, the Census population API returned a Missing Key page. The reference comparison fell back to the Gazetteer for geographic IDs only. The project accepts the five unresolved geography gaps because the table describes supplied tract estimates and explicitly lists the missing IDs. It uses no synthetic records.
