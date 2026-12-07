# IEEE Paper Idea: DataForge

> **Purpose:** A research-paper concept and implementation-grounded feature/workflow inventory for planning an IEEE submission. This is not a completed evaluation or a claim that the system is novel or production-ready. All proposed experiments and results must be completed and reported before submission.

## 1. Proposed Paper

### Working title

**DataForge: An Interactive, Version-Aware Platform for Dataset Preparation and Machine-Learning Readiness Assessment**

Alternative, more research-focused title:

**A Reproducible Workflow for Data Quality Assessment, Transformation, and Lineage in Machine-Learning Dataset Preparation**

### Abstract concept

Preparing tabular data for machine learning requires users to identify data-quality problems, apply cleaning operations, verify schema expectations, and preserve a record of how each dataset version was produced. These tasks are often spread across scripts and tools, making transformations difficult to inspect and reproduce. This paper presents DataForge, a web-based prototype that combines dataset ingestion, profiling, interactive transformation previews, validation, schema compatibility analysis, rule-based machine-learning readiness assessment, visualization, export, and immutable dataset-version lineage. The system stores canonical dataset snapshots in Parquet and records transformation parameters and parent-version relationships. We describe its architecture and end-to-end workflow, then propose an empirical evaluation of data-quality detection, transformation correctness, workflow effort, and runtime against reproducible baselines. The current implementation provides a platform for this study; no empirical effectiveness or performance result is asserted here. Evaluation is required to establish whether the integrated workflow improves reproducibility or preparation outcomes over standalone scripts and existing data-preparation practices.

### Keywords

Data preparation, data quality, machine-learning readiness, data profiling, schema validation, data lineage, reproducible workflows, tabular data.

## 2. Research Motivation and Questions

Data preparation is iterative: users inspect a dataset, identify issues, choose a cleaning action, inspect its effects, and decide whether to retain or revise it. Without a versioned record of inputs, parameters, and outputs, this process can be hard to audit and reproduce. DataForge brings these steps into a single interface and records transformation lineage.

The paper should investigate the following questions rather than assume their answers:

- **RQ1 — Quality detection:** How accurately do DataForge's profiling and validation checks identify seeded or independently labeled tabular data-quality issues?
- **RQ2 — Transformation correctness:** Do the implemented transformations produce the expected output values, row/column counts, and schema changes on controlled test cases?
- **RQ3 — Reproducibility:** Can a user or evaluator recover the selected dataset state and explain how it was produced from stored version and transformation metadata?
- **RQ4 — Workflow utility:** Does an integrated, preview-first workflow reduce preparation time or user errors compared with a clearly specified script-based baseline?
- **RQ5 — Scalability:** How do profiling, visualization, preview, and transformation latency and memory use change with dataset size and shape?

### Potential contributions (subject to evidence)

1. A web-based workflow that connects data inspection, cleaning, validation, readiness checks, visualization, and export.
2. Immutable Parquet snapshots with transformation parameters, checksums, and parent-version references for inspecting and comparing dataset states.
3. A rule-based, explainable readiness report that surfaces findings and candidate preprocessing actions without claiming to train or evaluate a model.
4. An empirical evaluation of correctness, reproducibility, usability, and resource cost. This contribution does not exist until the evaluation is carried out.

Do not claim algorithmic novelty for common profiling statistics, standard cleaning operations, or a weighted score without a literature review and a defensible comparison. Position the work as a system and workflow contribution unless experiments support a stronger claim.

## 3. Implemented Features and Workflows

The following inventory distinguishes user-facing functionality from backend APIs and infrastructure that are present but not fully connected to the interactive workflow.

### 3.1 Public landing page and account access

- **Landing page:** Public introduction and entry points into registration and login.
- **Registration:** User submits account information; the API checks email uniqueness, hashes the password, creates an active account, and returns a bearer token.
- **Login:** User submits credentials; the API verifies the password and account status, then returns a bearer token.
- **Protected workspace:** The client stores the token in browser local storage and sends it as a bearer token on API requests. Protected routes redirect unauthenticated users to login; signed-in users are redirected away from login and registration pages.
- **Current-user lookup and logout endpoint:** `/auth/me` returns the authenticated user. `/auth/logout` returns a success response; token removal/session invalidation is handled on the client and the API does not maintain a server-side token revocation list.

### 3.2 Dashboard and dataset library

- **Dashboard:** Summarizes dataset/row counts, recent datasets, recent jobs, and shortcuts into profiling, transformation, and readiness. Its displayed “Operational” status is a UI label, not a live health-check result.
- **Dataset library:** Lists datasets belonging to the signed-in user; supports finding datasets and selecting one for its preparation workspace.
- **Dataset overview:** Shows source and format, active version/branch, row and column counts, version count, checksum indicator, shortcuts to preparation tools, and recent transformation history.
- **Dataset deletion:** User confirms deletion; the API removes stored raw/version files and then deletes the dataset record. A failed storage cleanup is reported so the database record remains available for a retry.

### 3.3 Dataset acquisition

Users can create a dataset through one of three acquisition paths:

1. **Local file upload:** Select or drag a CSV, TXT-as-CSV, Parquet, JSON/NDJSON, XLSX, or XLS file; optionally provide a name and description; submit it to the API.
2. **Kaggle import:** Enter a Kaggle URL or dataset identifier, optionally set a name/description, then request an import. Availability depends on the importer's external-service and credential requirements.
3. **Hugging Face import:** Enter a dataset repository or URL; the UI requests available splits, lets the user choose a split, and submits the import. If split discovery fails in the UI, it offers likely split names as fallback choices; import may still fail if the selected split is unavailable.

For each successful import, DataForge retains the original/imported content, converts the selected table into a canonical Snappy-compressed Parquet version, extracts row/column/schema metadata, records a SHA-256 checksum, and makes the initial version active. A supplied description and source URL are retained where applicable. Empty or unsupported local uploads are rejected.

The upload page also has a quick-load customer-churn sample to demonstrate profiling and cleaning without preparing a file. The repository includes a dirty customer-churn CSV sample as well.

The configured upload-size limit is 500 MB, but the current upload and read paths buffer content in memory. The configured limit should not be interpreted as a demonstrated large-file or concurrent-load guarantee.

### 3.4 Interactive preview

1. Select a dataset and version.
2. Open the preview grid to inspect column names, inferred types, and paginated rows.
3. Choose a page size and move between pages.
4. Search the rows currently loaded on that page.

The API limits page size to 1–500 rows; the UI offers 25, 50, 100, and 200. The search is client-side and applies only to the current page; it is not a whole-dataset search.

### 3.5 Profiling and quality analysis

The user requests or views a profile for a selected dataset version. The backend reads the canonical Parquet data and computes:

- Dataset dimensions, column names/types, duplicate row count/percentage, and null counts/percentages.
- Numeric summaries (mean, median, standard deviation, min/max, quartiles, IQR), ten-bin histograms, constant-column checks, and 1.5×IQR outlier counts/samples.
- Categorical/string summaries (unique count, cardinality ratio, top values), constant-column checks, and heuristics for mixed numeric/text content and date-like strings.
- Date/datetime ranges and date-related warnings.
- Quality issues with severity, affected rows, examples, and suggested actions.
- A rule-based overall health score.

The score is an implementation-defined heuristic, not a calibrated probability or evidence that data is fit for a particular model. The report is version-specific; the UI allows users to inspect findings and choose a follow-up cleaning action.

The profiling page supports searching/filtering the column list by numeric, categorical, and date profile type and selecting a column for a deeper view.

### 3.6 Transformation builder

1. Select an operation from the operation catalog.
2. Select relevant columns and configure operation parameters.
3. Request a preview to inspect the proposed impact.
4. Execute the operation only after review.
5. On success, the backend writes a new Parquet snapshot, records the operation and parameters, links it to the source version, updates the active-version pointer, and returns a summary. Failed executions are recorded as failed transformation runs.

The API catalog currently exposes **24 operations**:

| Category | Operations |
| --- | --- |
| Missing values | Drop rows with missing values (selected columns or all columns; `any`/`all` behavior); fill selected columns with a constant; fill numeric columns with mean or median; fill columns with mode. |
| Duplicates | Remove duplicate rows using all columns or a selected subset, retaining the first or last occurrence. |
| Type conversion | Cast a column to integer, float, string, boolean, date, datetime, or categorical, with invalid-value strategies and optional date format. |
| Column operations | Rename, drop, select, or duplicate columns. |
| String operations | Trim whitespace; change case; replace literal or regular-expression text; normalize whitespace. |
| Date operations | Parse dates and optionally extract year, month, day, or day-of-week components. |
| Numerical operations | Standard scaling; min–max scaling; logarithmic `log(1+x)` transformation. |
| Categorical operations | One-hot encoding, with optional first-level dropping; ordinal encoding with a supplied category order. |
| Outlier handling | Detect with IQR or z-score and clip or remove outliers. |
| Row operations | Filter rows by supported comparisons, contains, or null tests; sort by selected columns. |

Operations are applied to a selected version; they do not overwrite the source snapshot. Previews and executions are separate API requests, so the preview is advisory and is not a transactional lock on the underlying version.

### 3.7 Validation reports

1. Select a dataset version and run validation.
2. The system detects empty datasets, exact duplicate records, nulls, and constant columns.
3. The backend stores a version-specific report with checked rules, issues, severity, and an overall pass/warning/fail status.
4. The user reviews violations, returns to the transformation builder if needed, and validates the new version.

The response currently names `NUMERICAL_FINITENESS` and `COLUMN_NAMES_VALIDITY` among `rules_checked`, but the route does not implement checks that produce findings for those two rules. Treat these as implementation gaps, not completed validation capabilities. If no report exists for a version, the report endpoint runs validation to produce one. Validation complements profiling; it is a defined rule set, not a general-purpose data-contract or domain-semantic proof.

### 3.8 Schema definition and compatibility

- Infer expected column definitions from a selected dataset version, including type, required/nullable status, observed numeric bounds, and low-cardinality allowed values.
- Edit a target contract by adding/removing columns and specifying name, type, required/nullable flags, enum/range limits, and other supported constraints.
- Compare a dataset version against an inferred, custom, or saved schema.
- Review missing/unexpected columns, incompatible types, nullability failures, allowed-value violations, numeric-bound violations, and regex constraints, with samples and suggested actions.
- Follow a suggested fix to the transformation builder.
- Backend APIs support creating, listing, retrieving, and deleting reusable schema definitions. The current schema page focuses on inferred/custom comparison; saved-schema management is also available through API routes.

Schema status is reported as compatible, warnings, or incompatible based on detected rule violations. It is not a proof of semantic equivalence between datasets.

### 3.9 Version history, branches, and lineage comparison

- **History:** Inspect immutable version entries, operation/parameters, creation time, branch name, dimensions, and checksum.
- **Select and inspect:** Make a historical version the version used by the workspace views.
- **Restore:** Point the dataset's active-version reference to an existing version. Newer versions are retained.
- **Branch:** Create a named branch from a selected version. The branch version records its parent; it references the same stored Parquet file until a later transformation creates another version.
- **Compare:** Choose a before/after pair and inspect row/column deltas, added/removed columns, changed types, and per-column null-count changes.
- **Lineage:** Transformation and version records associate a derived version with its parent and operation metadata, forming a navigable version history.

This is Git-like version navigation for dataset snapshots; it is not a full Git implementation or a cell-by-cell data diff. Version comparison reports schema and summary-level differences, not every changed value.

### 3.10 Machine-learning readiness assessment

1. Select a version, task type (classification, regression, or clustering), and target column where relevant.
2. The rule engine examines target presence/existence and selected target properties; feature nulls, zero-variance columns, raw string/categorical columns, high-cardinality string identifiers, and presence of a `split_assignment` column.
3. Review the heuristic score, status, findings, unresolved issues, and ordered candidate preprocessing recommendations.
4. Use the transformation builder to configure a suggested action, then assess the resulting version again.

This function assesses structural/readiness signals only. It does **not** train models, tune hyperparameters, estimate predictive performance, guarantee leakage detection, or certify fairness. The split check only observes whether a split-assignment column exists; it does not demonstrate that a split is statistically sound.

### 3.11 Exploratory visualization

For a selected version, users inspect inferred column types and recommended charts, select chart inputs, generate a chart, review returned insights, and can download a rendered chart image where browser support permits.

The chart API supports histogram, KDE, box, bar, violin, scatter, Pearson/Spearman correlation heatmap, pair plot, line, grouped box, missing-value bar/heatmap, outlier, and class-distribution chart types. Chart requests validate relevant columns and types. Responses are bounded: row-level charts sample data, pair plots support a limited number of numeric columns, categorical groups are capped, and missing-value heatmaps use a smaller sample. This is exploratory data analysis, not model-evaluation plotting.

### 3.12 Export

1. Select a dataset version in the workspace.
2. Choose CSV, XLSX, JSON, or Parquet.
3. Request export; the API reads the selected canonical version, serializes it, and returns a downloadable file with version and dataset metadata in response headers.

The export API also accepts optional column selection and format-related options. The page currently exposes format selection and downloads the returned file in the browser. Confirm each format with focused tests before reporting it as reliable in the paper.

### 3.13 Background jobs and service health

- The authenticated Jobs page polls the job list every five seconds and displays job type, status, progress, dataset identifier, and creation time.
- APIs exist to list jobs, retrieve a job, and request cancellation.
- Profiling and transformation worker functions can update job status and progress. Redis/Celery configuration and a worker service are present in the repository.
- **Important implementation boundary:** the current profiling and transformation API routes execute synchronously and do not dispatch these operations as jobs. The Jobs page is therefore an infrastructure/API capability, not evidence that the main user workflows currently run asynchronously. The page also does not expose a cancel control.
- `/health` reports service information; `/health/ready` checks database and storage connectivity.

## 4. End-to-End User Workflow

```mermaid
flowchart TD
    A[Visit landing page] --> B[Register or log in]
    B --> C[Open dashboard and dataset library]
    C --> D{Choose acquisition path}
    D -->|Local file| E[Upload CSV, Parquet, JSON, or Excel]
    D -->|Kaggle| F[Import repository dataset]
    D -->|Hugging Face| G[Inspect splits and import selected split]
    E --> H[Retain source and create canonical Parquet v1]
    F --> H
    G --> H
    H --> I[Inspect overview and paginated preview]
    I --> J[Profile quality and visualize]
    J --> K[Preview a cleaning transformation]
    K --> L[Execute to create a child version]
    L --> M[Validate version and compare schema]
    M --> N[Assess ML readiness]
    N --> O{Further cleaning required?}
    O -->|Yes| K
    O -->|No| P[Compare, branch, or restore versions]
    P --> Q[Export selected version]
```

### Representative transformation cycle

For a dataset with nulls, duplicate rows, and mixed numeric/string values:

1. Upload and inspect the initial version.
2. Use profiling to identify columns with missingness, duplicates, or mixed types.
3. Preview a type-cast or missing-value operation and review expected effects.
4. Execute the chosen operation to create an immutable child version.
5. Compare child and parent versions to inspect changed dimensions, types, and null counts.
6. Run validation and schema comparison against the desired contract.
7. Review readiness findings, apply any appropriate additional preprocessing, and re-run checks.
8. Export the version intended for downstream use.

## 5. System Architecture

- **Frontend:** React, TypeScript, Vite, React Router, TanStack Query, Recharts, and Tailwind CSS.
- **API:** FastAPI REST endpoints under `/api/v1`; Pydantic request/response schemas and SQLAlchemy persistence.
- **Processing:** Polars-centered ingestion, profiling, transformation, visualization, schema, and export engines; Pandas/PyArrow are also used in specific I/O paths.
- **Persistence:** Relational metadata for users, datasets, versions, transformations, reports, schemas, and jobs. Compose configures PostgreSQL; local development can use SQLite.
- **Dataset storage:** Original files and canonical/versioned Parquet data stored through a storage abstraction; Compose configures MinIO/S3, with local filesystem support.
- **Authentication:** Password hashing and bearer-token authentication guard protected API operations.
- **Background infrastructure:** Redis/Celery and task implementations are present, but the main profiling/transformation routes are synchronous as described above.
- **Health checks:** API health and readiness endpoints report service, database, and storage status.

## 6. Proposed Evaluation Plan

No experiment results are currently included in this concept. Before making a paper claim, pre-register or clearly document dataset selection, labels, splits, software versions, hardware, seeds, and analysis choices.

### 6.1 Evaluation dimensions

| Dimension | Suggested method | Candidate measurements |
| --- | --- | --- |
| Profiling/validation correctness | Build controlled tabular fixtures with known nulls, duplicates, types, constants, invalid values, and outliers; compare detected issues to ground truth. | Precision, recall, F1 by issue type; count/error agreement; false-positive analysis. |
| Transformation correctness | For every exposed operation, define small fixtures and independently computed expected outputs, including nulls, invalid casts, constants, empty selections, and edge cases. | Exact value/schema agreement where deterministic; numeric tolerance where floating-point operations apply; row/column count correctness. |
| Version reproducibility | Execute a recorded sequence, reload the stored output, compare checksum and content; repeat from the same source version and parameters. | Output determinism, checksum/content equality, metadata completeness, ability to restore and identify a chosen version. |
| Runtime and resource cost | Run fixed profiling, preview, visualization, and transformation workloads over datasets with varied row/column counts. | Wall-clock latency, peak memory, throughput, output size, and failure rate. |
| Workflow usability | Conduct a documented task-based study comparing the GUI workflow with a specified script-based process; obtain appropriate ethics approval and informed consent if human participants are used. | Task completion time, completion/error rate, number of corrective actions, standardized usability questionnaire. |
| Readiness score usefulness | Compare rule findings with an independently defined rubric and expert review; separately evaluate recommendation appropriateness. | Agreement by finding type, actionable recommendation rate, inter-rater agreement; do not treat score as predictive model performance. |

### 6.2 Datasets and baselines

- Use at least one controlled synthetic/fixture suite for exact ground truth and a set of real, openly licensed tabular datasets for external validity. Record each dataset's source, license, dimensions, target/task, and any preprocessing.
- The repository includes a small dirty customer-churn sample that can demonstrate the workflow; do not rely on it as the sole evaluation dataset.
- A reproducible script-based baseline (for example, equivalent Polars or Pandas operations) is appropriate for workflow/runtime comparisons. State libraries, code, and tuning choices; do not compare unlike operations or imply that a baseline tool is inferior without evidence.
- Include a no-op/baseline run where relevant to separate system overhead from data-processing cost.

### 6.3 Experimental protocol and reporting

- Pin dependency versions and hardware/software environment; run warm-ups and repeated timed trials, reporting median and dispersion (such as IQR or confidence intervals).
- Use fixed random seeds for sampling and any randomized experiment; separate data used to calibrate a heuristic score from data used to evaluate it.
- Test boundary conditions, malformed input, missing/constant columns, wide and tall datasets, and external-import failure paths.
- Report results per operation and issue type rather than only aggregate scores. Include confidence intervals or appropriate statistical tests where the study design supports them.
- Publish scripts, fixture definitions, configuration, and anonymized results where licensing and privacy allow.

### 6.4 Suggested paper figures and tables

1. System architecture and trust/data boundaries.
2. End-to-end workflow from ingestion through export.
3. Dataset version/parent relationship and restore/branch behavior.
4. Feature-to-API mapping table, with implemented, API-only, and proposed capabilities distinguished.
5. Dataset characteristics and experimental environment.
6. Detection and transformation correctness results, including per-category failure analysis.
7. Runtime/resource scaling plots.
8. Usability study protocol and results, if conducted.

## 7. Limitations and Threats to Validity

- The health and readiness scores are hand-coded rules/weights. Their thresholds and external validity require empirical validation.
- ML readiness is not model training or predictive evaluation; leakage detection is heuristic and there is no fairness assessment.
- The UI suggests a train/test split recommendation, and the transformation UI filters a `train_test_split` operation, but the current transformation API catalog/engine does not implement that operation. Do not describe automatic dataset splitting as a working feature until implemented and tested.
- Background-job configuration and worker functions exist, but key routes execute synchronously; the Jobs page does not prove asynchronous end-to-end behavior.
- Upload and processing paths buffer data in memory; no large-scale performance guarantee has been established.
- Preview search only covers the current page. Version comparison is summary-level and does not report cell-level changes.
- External imports depend on third-party availability, dataset permissions, and any required credentials.
- Current automated tests are focused unit/API tests; the repository does not establish a full browser-based workflow evaluation or live production integration coverage.
- Dataset selection, labeling of data-quality issues, threshold choices, and user-study recruitment can bias experimental outcomes. Document these decisions and limitations.
- DataForge can preserve datasets containing sensitive information; a paper evaluation must use licensed, privacy-appropriate data and avoid publishing personal or confidential records.

## 8. Suggested IEEE Paper Structure

1. **Introduction:** Preparation problem, motivation, research questions, scope, and contributions.
2. **Background and Related Work:** Data profiling, data quality, schema/data contracts, preparation interfaces, lineage/versioning, and ML readiness. Perform a current literature review and cite primary sources; do not treat this idea document as a bibliography.
3. **Requirements and Design Goals:** Explainability, preview-before-commit, version traceability, and bounded interactive inspection.
4. **System Architecture:** Frontend, API, processing engines, metadata/storage, security, and actual synchronous/asynchronous boundaries.
5. **Workflow and Feature Implementation:** Ingestion, profiling, transformation, validation, compatibility, readiness, visualization, lineage, and export.
6. **Experimental Methodology:** Datasets, baselines, fixtures, metrics, environment, protocol, and statistical analysis.
7. **Results:** Report measured results only, with uncertainty, per-category breakdowns, and failure cases.
8. **Discussion:** Interpret findings, usability/scalability trade-offs, and applicability.
9. **Threats to Validity and Limitations:** Internal, construct, external, and conclusion validity.
10. **Conclusion and Future Work:** Evidence-supported summary and bounded next steps.

## 9. Implementation Evidence Map

Use the implementation as the source of truth when updating this concept:

- Frontend routes: [frontend/src/App.tsx](frontend/src/App.tsx)
- Typed API client: [frontend/src/api/client.ts](frontend/src/api/client.ts)
- Dataset workspace state: [frontend/src/context/DatasetContext.tsx](frontend/src/context/DatasetContext.tsx)
- Dataset acquisition routes: [backend/app/api/routes/datasets.py](backend/app/api/routes/datasets.py)
- Import adapters: [backend/app/engine/importers.py](backend/app/engine/importers.py)
- Canonical read/write: [backend/app/engine/reader.py](backend/app/engine/reader.py)
- Profile and quality logic: [backend/app/engine/profiler.py](backend/app/engine/profiler.py)
- Operation catalog and transform API: [backend/app/api/routes/transformations.py](backend/app/api/routes/transformations.py)
- Transformation logic: [backend/app/engine/transformer.py](backend/app/engine/transformer.py)
- Validation API: [backend/app/api/routes/validation.py](backend/app/api/routes/validation.py)
- Schema comparison: [backend/app/engine/schema_engine.py](backend/app/engine/schema_engine.py)
- Version API: [backend/app/api/routes/versions.py](backend/app/api/routes/versions.py)
- Readiness logic: [backend/app/engine/ml_engine.py](backend/app/engine/ml_engine.py)
- Visualization API and chart logic: [backend/app/api/routes/visualizations.py](backend/app/api/routes/visualizations.py), [backend/app/engine/visualizer.py](backend/app/engine/visualizer.py)
- Export logic: [backend/app/engine/exporter.py](backend/app/engine/exporter.py)
- Job API and worker tasks: [backend/app/api/routes/jobs.py](backend/app/api/routes/jobs.py), [backend/app/workers/tasks.py](backend/app/workers/tasks.py)
- Existing project overview and implementation limitations: [README.md](README.md)
