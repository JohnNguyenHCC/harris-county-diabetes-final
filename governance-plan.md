# Governance and Compliance Plan

## Scope and review

The release is a student-created dataset derived from an approved public aggregate source for outreach planning. Inputs are limited to the frozen CDC PLACES aggregate extract and the public Census geography reference. The release excludes identifiable records and person-level linkage.

| Category | Application and decision |
| --- | --- |
| Source terms and attribution | CDC identifies PLACES data as public domain. The release records the publisher, release, query, source terms and retrieval date. Recheck source terms before adding any new inputs. [CDC source](https://data.cdc.gov/d/yjkw-uj5s) |
| Health privacy | This project processes published area-level estimates. The project accepts no health records about individuals. If an identifiable source is proposed or appears unexpectedly, stop intake and obtain an institutional review of whether HIPAA, state privacy rules, or another requirement applies before using or sharing it. [HHS covered entities and business associates](https://www.hhs.gov/hipaa/for-professionals/covered-entities/index.html) |
| Institutional handling and records | Keep frozen source, evidence, and version decisions with the release. Remove unapproved contact or private information from issue reports and stop publication if it enters an artifact. The course retention schedule and institutional escalation contact have not been verified. |
| Responsible use | Keep interval, measure year, and source gaps visible. Avoid individual inference, unsupported claims about groups, and using the output alone to rank or allocate outreach. |

## Decision rights

John Nguyen is the data steward and release owner for this individual course project. He approves source and scope changes, signs off on validation, and can stop or restart distribution. The course instructor is the academic approver of the blueprint. An instructor project approval and an independently assigned data reviewer are currently unverified. Before any operational use, the receiving organization's program lead would need to name a public health reviewer who can reject unsupported interpretations, and designate an institutional contact for privacy or security incidents.

## Lifecycle checkpoints

| Stage | Check and evidence | Decision |
| --- | --- | --- |
| Appraisal | Confirm intended use, publisher, source terms, and geographic scope. | John stops the project if use or permission cannot be supported. |
| Ingest | Match file hashes, source dimensions, identifiers, release year, and date to the acquisition manifest. | John quarantines mismatched inputs and investigates. |
| Processing | Reconcile source, output, and excluded records. Compare source values and review geographic gaps separately. | John stops release on unexplained mismatch or undocumented exclusion. |
| Release | Inspect the sample, retain findings, and verify that the CSV, provenance, data sheet, and limits agree. | John records approval and the file hashes. |
| Maintenance | Recheck source terms, changes in measures and geography, and the evidence on each proposed update. | John publishes a new version with changes documented, or defers it. |

## Incident response

1. **Pause distribution.** Mark the affected release as withdrawn or under review. If sensitive material appears, restrict access and avoid copying it into public issue logs.
2. **Preserve evidence.** Record the version, timestamp, affected rows or files, reporter, and known recipients. Limit access if the evidence is sensitive.
3. **Assess and notify.** Compare the frozen source, output, and run evidence. Notify the instructor or relevant institutional contact if the issue affects coursework or involves private information. Notify known consumers of a material published error.
4. **Correct and verify.** Fix the source selection, code, or documentation. Rerun the full pipeline and check the affected rows. John records the release decision and posts a correction note with the new version.

The cause and resident impact of the five upstream geography gaps remain unresolved. The project has no confirmed operational owner, independent reviewer, or tested incident drill.
