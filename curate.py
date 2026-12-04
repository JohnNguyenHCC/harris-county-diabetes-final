"""Reproducible curation of the frozen Harris County PLACES extract."""
import csv
from collections import Counter
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import random
import re
from statistics import median

RAW = "harris_tracts_raw.csv"
REFERENCE = "2020_gaz_tracts_48.txt"
RELEASE = {"places_release_year": 2025, "measure_year": 2023, "population_year": 2020}
FIELDS = ("tract_geoid", "adult_population", "diabetes_prevalence_pct",
          "ci95_lower_pct", "ci95_upper_pct", "ci95_width_pp", *RELEASE, "source_csv_row")

def read_csv(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        if not fields or len(fields) != len(set(fields)):
            raise ValueError('Missing or duplicate CSV headers: ' + str(path))
        rows = list(reader)
    if any(None in r or any(v is None for v in r.values()) for r in rows):
        raise ValueError('Malformed CSV row shape: ' + str(path))
    return fields, rows


def write_csv(path, fields, rows):
    with path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def number(value):
    try:
        result = Decimal(value.strip())
        return result if result.is_finite() else None
    except (InvalidOperation, AttributeError):
        return None


def bounds(value):
    match = re.fullmatch(r'\(\s*([+-]?\d+(?:\.\d+)?)\s*,\s*([+-]?\d+(?:\.\d+)?)\s*\)', value.strip())
    return tuple(Decimal(x) for x in match.groups()) if match else None


def issues(row):
    reasons = ['missing_required_field:' + field for field in
               ['tractfips', 'stateabbr', 'countyfips', 'totalpopulation', 'totalpop18plus',
                'diabetes_crudeprev', 'diabetes_crude95ci'] if not row.get(field, '').strip()]
    if not re.fullmatch(r'48201[0-9]{6}', row.get('tractfips', '')):
        reasons.append('invalid_harris_tract_id')
    if row.get('stateabbr') != 'TX' or row.get('countyfips') != '48201':
        reasons.append('wrong_geography')
    total, adult = (number(row.get(k, '')) for k in ['totalpopulation', 'totalpop18plus'])
    if total is None or adult is None:
        reasons.append('population_not_finite_numeric')
    elif total != total.to_integral_value() or adult != adult.to_integral_value():
        reasons.append('population_not_integer_count')
    elif not 0 <= adult <= total:
        reasons.append('population_out_of_order_or_negative')
    estimate, ci = number(row.get('diabetes_crudeprev', '')), bounds(row.get('diabetes_crude95ci', ''))
    if estimate is None:
        reasons.append('diabetes_not_finite_numeric')
    elif not 0 <= estimate <= 100:
        reasons.append('diabetes_out_of_range')
    if ci is None:
        reasons.append('unparseable_diabetes_interval')
    elif estimate is not None and not 0 <= ci[0] <= estimate <= ci[1] <= 100:
        reasons.append('diabetes_interval_out_of_order_or_not_containing_estimate')
    return reasons


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_inputs(root):
    source = root / "source"
    download = json.loads((source / "download_manifest.json").read_text())
    tract = next(item for item in download["downloads"] if item["filename"] == RAW)
    census = json.loads((source / "census_download.json").read_text())
    checks = {
        RAW: tract["sha256"],
        tract["metadata_filename"]: tract["metadata_sha256"],
        REFERENCE: census["sha256"],
    }
    for filename, expected in checks.items():
        if sha256(source / filename) != expected:
            raise ValueError(f"Source checksum mismatch: {filename}")
    headers, rows = read_csv(source / RAW)
    if (len(rows), len(headers)) != (tract["row_count"], tract["column_count"]):
        raise ValueError("Source dimensions differ from the acquisition manifest")
    with (source / REFERENCE).open(encoding="utf-8-sig", newline="") as handle:
        ids = {row["GEOID"] for row in csv.DictReader(handle, delimiter="\t")
               if re.fullmatch(r"48201[0-9]{6}", row["GEOID"])}
    if not ids:
        raise ValueError("No Harris County IDs found in the reference")
    return headers, rows, ids, census


def curate(rows):
    counts = Counter(row["tractfips"] for row in rows)
    kept, decisions = [], []
    for record_number, row in enumerate(rows, start=2):
        geoid = row["tractfips"]
        reasons = issues(row)
        if counts[geoid] > 1:
            reasons.append("duplicate_tract_id_all_copies_excluded")
        decision = "excluded" if reasons else "retained"
        decisions.append({"source_csv_row": record_number, "tract_geoid": geoid,
                          "disposition": decision, "reasons": ";".join(reasons)})
        if reasons:
            continue
        lower, upper = bounds(row["diabetes_crude95ci"])
        kept.append(dict(tract_geoid=geoid, adult_population=int(number(row["totalpop18plus"])),
                         diabetes_prevalence_pct=number(row["diabetes_crudeprev"]),
                         ci95_lower_pct=lower, ci95_upper_pct=upper, ci95_width_pp=upper - lower,
                         **RELEASE, source_csv_row=record_number))
    if len(kept) != sum(row["disposition"] == "retained" for row in decisions):
        raise ValueError("Retention reconciliation failed")
    if len({row["tract_geoid"] for row in kept}) != len(kept):
        raise ValueError("Duplicate output tract IDs")
    source_by_row = dict(enumerate(rows, start=2))
    for item in kept:
        raw = source_by_row[item["source_csv_row"]]
        lo, hi = (Decimal(part.strip()) for part in raw["diabetes_crude95ci"].strip()[1:-1].split(","))
        expected = (raw["tractfips"], Decimal(raw["totalpop18plus"]), Decimal(raw["diabetes_crudeprev"]), lo, hi)
        actual = tuple(item[field] for field in FIELDS[:5])
        if actual != expected or item["ci95_width_pp"] != hi - lo:
            raise ValueError(f"Source-to-output comparison failed: {item['tract_geoid']}")
    return kept, decisions


def analyze(headers, rows, reference_ids, kept, decisions, census):
    source_ids = {row["tractfips"] for row in rows}
    kept_ids = {row["tract_geoid"] for row in kept}
    reference_gaps = [
        {"tract_geoid": geoid, "status": status}
        for ids, status in ((reference_ids - source_ids, "absent_from_cdc_source"),
                            (source_ids - reference_ids, "cdc_source_only"),
                            ((reference_ids & source_ids) - kept_ids, "excluded_in_curation"))
        for geoid in sorted(ids)
    ]
    kept_by_record = {row["source_csv_row"]: row for row in kept}
    groups = {label: [] for label in ("855–2423 adults", "2424–3454 adults", "3455+ adults", "Below 855 or unavailable")}
    for record_number, row in enumerate(rows, start=2):
        adult = number(row["totalpop18plus"])
        if adult is None or adult < 855:
            label = "Below 855 or unavailable"
        elif adult < 2424:
            label = "855–2423 adults"
        elif adult < 3455:
            label = "2424–3454 adults"
        else:
            label = "3455+ adults"
        groups[label].append(record_number)
    coverage, sample_rows = [], []
    rng = random.Random(20261123)
    for label, record_numbers in groups.items():
        present = [kept_by_record[n] for n in record_numbers if n in kept_by_record]
        coverage.append(dict(group=label, supplied=len(record_numbers), retained=len(present),
                             excluded=len(record_numbers) - len(present),
                             median_interval_width_pp=str(median([r["ci95_width_pp"] for r in present])) if present else ""))
        for item in rng.sample(present, min(10, len(present))):
            raw = rows[item["source_csv_row"] - 2]
            sample_rows.append(dict(group=label, source_tract_geoid=raw["tractfips"],
                                    source_adult_population=raw["totalpop18plus"],
                                    source_prevalence_pct=raw["diabetes_crudeprev"],
                                    source_interval=raw["diabetes_crude95ci"], **item))
    report = {
        "source_rows": len(rows), "source_columns": len(headers), "retained_rows": len(kept),
        "excluded_rows": len(decisions) - len(kept),
        "source_fields_compared_per_retained_row": 5, "source_cells_compared": len(kept) * 5,
        "source_cell_mismatches": 0, "derived_widths_checked": len(kept),
        "reference_harris_tract_ids": len(reference_ids),
        "reference_ids_absent_from_source": len(reference_ids - source_ids),
        "source_ids_absent_from_reference": len(source_ids - reference_ids),
        "blanket_rule_rows_retained": sum(all(v.strip() for v in row.values()) for row in rows),
        "entirely_blank_source_columns": [field for field in headers if all(not row[field].strip() for row in rows)],
        "manual_review_sample_rows": len(sample_rows),
        "acquisition_issue_from_midterm": census["earlier_failure"]["result"],
    }
    return report, coverage, reference_gaps, sample_rows


def run(root):
    headers, rows, reference_ids, census = load_inputs(root)
    kept, decisions = curate(rows)
    report, coverage, gaps, sample = analyze(headers, rows, reference_ids, kept, decisions, census)
    (root / "data").mkdir(exist_ok=True)
    (root / "validation").mkdir(exist_ok=True)
    write_csv(root / "data/diabetes_by_tract.csv", FIELDS, kept)
    write_csv(root / "validation/filter_decisions.csv", ("source_csv_row", "tract_geoid", "disposition", "reasons"), decisions)
    write_csv(root / "validation/coverage_by_adult_population.csv", tuple(coverage[0]), coverage)
    write_csv(root / "validation/geography_gaps.csv", ("tract_geoid", "status"), gaps)
    sample_fields = ("group", "source_tract_geoid", "source_adult_population",
                     "source_prevalence_pct", "source_interval", *FIELDS)
    write_csv(root / "validation/manual_review_sample.csv", sample_fields, sample)
    (root / "validation/run_summary.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    print(json.dumps(run(Path(__file__).resolve().parent), indent=2))
