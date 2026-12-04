# Data Sheet

[CDC PLACES census tract release](https://data.cdc.gov/d/yjkw-uj5s) · 2025 release · Harris County, Texas · Curated by John Nguyen

## Motivation

CDC publishes local modeled estimates where direct local survey estimates are difficult to obtain. This curated extract helps an outreach coordinator identify areas and uncertainties that warrant further investigation before planning diabetes education. It keeps the estimate, uncertainty and traceability fields together in one table.

## Composition

The release contains 1,110 rows and 10 columns. A row describes one tract in county FIPS 48201. The population count is from Census 2020. The diabetes measure is from 2023 and comes from the PLACES 2025 release.

| Column | Definition |
| --- | --- |
| tract_geoid | Eleven-digit census tract identifier. Import as text. |
| adult_population | Published Census 2020 count of residents aged 18 or over. |
| diabetes_prevalence_pct | Crude modeled percentage of adults with diagnosed diabetes. |
| ci95_lower_pct | Published 95% interval lower bound, in percent. |
| ci95_upper_pct | Published 95% interval upper bound, in percent. |
| ci95_width_pp | Upper bound minus lower bound, in percentage points. |
| places_release_year | CDC PLACES release year, 2025. |
| measure_year | Diabetes measure year, 2023. |
| population_year | Census population count year, 2020. |
| source_csv_row | Record number in the frozen CDC CSV, starting at 2 after the header. Pair with the frozen file checksum, or join on tract ID. |

The table contains area estimates and published population counts. It contains no person-level records or generated or synthetic data. Five of 1,115 Harris County IDs in the 2020 Census Gazetteer are absent from the CDC extract. The project did not establish the cause or how many residents are represented by the gaps. Coverage by racial, income, or other demographic groups cannot be determined from this file.

## Collection

The county-filtered extract was obtained from the public CDC portal. The [acquisition manifest](source/download_manifest.json) records the exact query, retrieval timestamp and SHA-256. CDC uses data from the Behavioral Risk Factor Surveillance System, Census population counts, and American Community Survey estimates to model localized prevalence. The BRFSS target population is adults and the results reflect diagnosed diabetes. This project did not collect new responses. Individual 2023 response and consent records were unavailable to this project.

## Processing

The pipeline checks the expected source dimensions, source checksums, unique IDs, county and state, integer population counts, and whether the diabetes estimate falls within its published interval and the 0–100 range. It excludes records that fail required checks and all copies of duplicated IDs, retaining reasons. Zero of 1,110 rows were excluded in this run.

The output removes unrelated measures and their intervals, including 14 entirely blank social-needs columns. It also omits coordinates, names, and other fields outside the release scope. State and county are fixed within this release, and total population remains in the source for validation. The pipeline retains the raw interval in the archived source, separates its bounds into numeric fields in the output, and computes width. It retains all five upstream tract gaps in a separate geography log without imputing values.

## Uses

Suitable for looking up published tract estimates, checking uncertainty, and identifying areas for further local investigation. Unsuitable for diagnosing an individual, counting individual cases, tracking tract-level changes over time, inferring demographic subgroup rates, or ranking overall community health. Consider local population differences and other local evidence before comparing tracts or allocating resources. [CDC usage guidance](https://www.cdc.gov/places/faqs/index.html)

## Distribution and maintenance

CDC lists the source data as public domain. Cite CDC PLACES, the release and retrieval date, and this curation when reusing results. The project includes the original snapshot and its hashes for reproduction. Report suspected curation errors through the repository issue tracker when hosted. Direct questions about upstream estimates to CDC PLACES. Treat future releases as new versions and rerun source, schema, coverage, and value checks before replacing a published release.
