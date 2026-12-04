# Harris County Diabetes Estimates by Census Tract

John Nguyen · ITAI 3375 · Final Project

This release curates modeled estimates of diagnosed diabetes among adults for 1,110 Harris County census tracts. It gives an outreach planner a consistent way to look up an estimate, see its uncertainty, and distinguish a missing source record from a record excluded by curation.

- [Short write-up for nontechnical readers](project-summary.md)
- [Curated dataset](data/diabetes_by_tract.csv) and [data sheet with field definitions](data-sheet.md)
- [Runnable notebook](curation.ipynb) and [Python pipeline](curate.py)
- [Validation record](validation/README.md) and [governance plan](governance-plan.md)

## Reproduce the release

Extract the package. In a Python 3 notebook session, open `curation.ipynb` with the project folder as the working directory and run all cells. In Colab, upload and extract the ZIP into the session and change into the extracted project folder before running the cells. The Python standard library is sufficient. The pipeline uses frozen local inputs and verifies their checksums before writing results. Alternatively run `python3 curate.py` from the project folder.

Import `tract_geoid` as text. Use the estimate and both confidence bounds together. Consult the [geography gap log](validation/geography_gaps.csv) if a tract is missing. The source citation, retrieval details, and checksums are in [source/](source/).
