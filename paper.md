# RepoLens: An Evidence-Based Repository Reproducibility Auditor

**Technical research paper | 3SVK National Research & Innovation Challenge, Season 4**

**Team Early Risers (ID 54)**<br>
Tharun Thalluri (Team Leader), Sahil Sakalabhakthula, Shaik Ashrath<br>
SRM University, Amaravati, India<br>
19 December 2026

**Implementation:** RepoLens 0.2.0 · Scoring policy `multi-ecosystem-v2` · Report schema 1<br>
**Source snapshot:** [`85d1b3a30256086314a0ad2502c6dc1d12e107d7`](https://github.com/thalluritharun/RepoLens/tree/85d1b3a30256086314a0ad2502c6dc1d12e107d7)

## Abstract

Reproducing a software project or computational experiment requires sufficient information about its purpose, dependencies, execution procedure, data, verification and version history. Public code repositories frequently leave some of this information implicit, making independent setup and verification difficult. RepoLens is a web application that evaluates the readiness of public GitHub repositories through deterministic static analysis of commit-pinned source snapshots. It combines 18 weighted checks with evidence links, coverage measurement, an explicit unknown state and an optional artificial intelligence (AI) review that explains observed gaps and builds a source-supported installation guide. The core audit works without an AI API key. The implementation uses Python/FastAPI, Next.js, PostgreSQL, Redis/RQ and Docker Compose. Release validation documented 105 passing backend tests on Windows, 104 passing backend tests with one platform-specific skip in Linux, and 20 passing Chromium browser tests. Live demonstrations on Python and TypeScript repositories exercised deterministic and Gemini-assisted workflows. RepoLens provides a transparent, repeatable first-stage assessment for maintainers, students and research artifact reviewers. Its score characterizes static evidence and cannot certify successful execution or reproduction of scientific results.

**Keywords:** software reproducibility, static analysis, research software, GitHub, evidence provenance, dependency management, cloud-ready architecture, AI-assisted documentation.

## 1. Introduction and motivation

A repository is often the primary artifact through which software and research computations are shared. Access to source code is only the first step toward reproducing a computation. A new user also needs to identify the software version, establish a compatible environment, acquire required data, execute the documented workflow and determine whether the output agrees with the intended result.

The National Academies' report on reproducibility [1] distinguishes computational reproducibility from replication using new data. The former depends on access to the relevant data, methods, code and analysis conditions. The FAIR principles for research software [2] emphasize characteristics that make software discoverable, accessible, interoperable and reusable. These concerns motivate systematic preliminary inspection before undertaking the expense of independent execution and validation.

Manual repository review requires navigating many files and recognizing conventions across ecosystems. A dependency manifest in a nested package may be missed, an unconstrained dependency may introduce version drift, and a setup command may be hard to follow when its working directory is unclear. A language-specific checklist can also mischaracterize projects that do not use its expected package manager. RepoLens addresses these problems by standardizing the extraction of static signals and presenting them in a consistent report.

The project is intended for developers preparing repositories for handover, students submitting technical projects, researchers sharing computational artifacts, and artifact reviewers seeking a preliminary assessment. Public GitHub repositories of any language or type are eligible for the universal baseline and applicable ecosystem-aware checks.

## 2. Problem statement and research objectives

The problem is to assess whether information available at a repository version can guide a new user toward setting up, running and verifying a project. The audit must identify concrete gaps, make its conclusions inspectable, and communicate uncertainty caused by incomplete inspection.

RepoLens investigates three engineering questions:

1. Can a common set of readiness signals be extracted from repositories with different languages and structures without running their code?
2. Can a transparent scoring method expose missing and unknown evidence while providing an interpretable summary of individual findings?
3. Can an optional language model make those findings actionable and organize setup evidence while preserving the deterministic audit result?

Implementation objectives include bounded read-only acquisition, an explicit versioned scoring policy, stable links to evidence, support for multiple ecosystems, useful reports when optional AI is unavailable, and a simple local installation for independent review. These are engineering and feasibility objectives. Empirical accuracy against independent human assessments remains a future research task.

## 3. Proposed solution and contribution

RepoLens combines a commit-pinned snapshot collector, a deterministic rules engine, a weighted evidence-linked scoring system and an optional AI assistant. The snapshot collector resolves a GitHub repository's default branch to an immutable commit. The engine evaluates static documentation, environment, execution, data provenance, verification and traceability criteria. Findings include recommendations, source references, confidence explanations, status and weight. The report exposes inspection coverage and a possible score range. AI review converts failed and unresolved findings into concise guidance and assembles a setup guide from selected sources.

These components form an automated first pass for a wider artifact evaluation process. ACM artifact review guidance [3] addresses artifact accessibility, evaluation and validation. RepoLens assists preliminary inspection, while independent execution-based evaluation remains necessary for stronger claims.

## 4. System architecture

![RepoLens system architecture](assets/diagrams/architecture.png)

*Figure 1. Docker Compose services and the GitHub and optional AI provider boundaries.*

The application runs as six container services connected through the Compose network. The user interacts with Next.js at localhost port 3000. Its same-origin proxy forwards `/api` requests to FastAPI. PostgreSQL persists scan records and reports. Redis and RQ manage background jobs and temporary coordination state. The worker fetches snapshots, runs deterministic analysis, optionally requests AI assistance and stores the report. The maintenance service reconciles lost jobs, expires stale jobs and removes old history.

| Component | Technology | Responsibility |
| --- | --- | --- |
| Web | Next.js 16, React 19, TypeScript, Tailwind CSS, Recharts | Submission, progress, dashboard, history, methodology, AI reader and setup guide. |
| API | Python 3.13, FastAPI, Uvicorn, Pydantic | Input validation, HTTP endpoints, ownership, exports and optional review requests. |
| Database | PostgreSQL 17, SQLAlchemy, psycopg | Durable scan metadata and JSON reports. |
| Queue | Redis 7, RQ | Background dispatch, locks and rate-limit counters. |
| Worker | Python, HTTPX, ecosystem parsers | Snapshot acquisition, deterministic analysis, setup evidence and optional AI enrichment. |
| Maintenance | Python, SQLAlchemy, RQ | Queue reconciliation, expiry and report retention. |

Compose defines health checks, service dependencies and named storage volumes. The browser contacts the web service, while the database, queue and backend API remain on the internal network in the default configuration. Asynchronous processing allows slow repository acquisition to proceed while the interface displays progress. The pure rule engine is independent of network and database services, which enables offline command-line demonstrations and deterministic unit testing.

## 5. Repository acquisition and analysis methodology

![RepoLens audit workflow](assets/diagrams/audit-workflow.png)

*Figure 2. Commit-pinned acquisition, rule execution, optional AI review and report delivery.*

### 5.1 Input validation and job lifecycle

A scan begins with an HTTPS GitHub repository root URL containing a valid owner and repository name. The validator rejects arbitrary hosts, query or fragment parameters and deeper paths. The API creates a scan record and queues a worker job. Normal states are `queued`, `validating`, `fetching`, `analyzing` and `reporting`, followed by `completed` or `partial`. Failed or timed-out work receives a terminal status and explanatory error. A partial report remains usable when the analysis produced results.

### 5.2 Commit resolution and acquisition

The default acquisition path reads GitHub's public Git reference advertisement and resolves `HEAD` to a 40-character commit SHA. It downloads the public ZIP archive at that commit from codeload.github.com. Consequently, inspected content and evidence links refer to the same source revision even if the default branch changes later.

The collector reads selected text from the archive in memory. It prioritizes root metadata and nested manifests before other documentation. When the archive size or inventory exceeds its limit, a bounded GitHub REST fallback retrieves the default branch commit, recursive tree and selected blobs. An optional server-side GitHub token can increase available REST quota. The public archive client does not receive it.

| Acquisition constraint | Configured behavior |
| --- | --- |
| Public ZIP archive | Maximum 24 MiB downloaded and 100,000 entries. |
| Text selection | Up to 200 candidate paths, 512 KiB per file, 10 MiB aggregate selected text. |
| REST fallback | Up to 20 selected-file requests. |
| Acquisition deadline | 280 seconds, checked during bounded reads. |
| Unreadable or oversized files | Skipped reason recorded where detected. |
| Generated/vendor folders | Filtered. Symlinks, submodules and Git LFS targets are not followed. |

An archive exclusion or truncated tree may make the inventory incomplete. The scanner records completeness and skipped paths. The engine uses this information when deciding whether missing evidence warrants failure or remains unknown.

### 5.3 Ecosystem-aware inspection

RepoLens recognizes dependency manifests, lockfiles, documentation, tests and common data-file extensions, with three levels of support.

| Coverage level | Supported scope |
| --- | --- |
| Bounded dependency parsing | Python, JavaScript/TypeScript (`package.json`), Rust, Go, PHP, Dart/Flutter, Maven and .NET project files. |
| Manifest recognition | Ruby, Gradle, R, Swift, Julia, C/C++, Elixir, Haskell, Scala, Perl, Zig, Crystal, Erlang, Clojure and additional Python/JS formats. |
| Universal baseline | Other languages, scripts, static sites, documentation, datasets and mixed repositories. |

The scanner groups manifests by ecosystem and project directory. A lockfile in an unrelated package cannot automatically satisfy another package's environment criteria. Version declarations are interpreted using ecosystem conventions. For example, Cargo bare versions express ranges, while Go and NuGet have distinct version constraint semantics [4–6]. Dynamic, inherited, unsupported or unavailable declarations may remain unknown. The presence of a lockfile is a static signal of environment control and does not establish freshness, integrity or transitive dependency completeness.

### 5.4 Deterministic analysis and rule states

The pure `analyze(snapshot)` function receives repository ID, commit, inventoried paths, selected file contents, optional blob identifiers, skipped paths and tree completeness. For the same snapshot and policy version, its rule and scoring procedures are deterministic.

| State | Meaning | Score treatment |
| --- | --- | --- |
| `PASS` | Specified evidence criterion is confirmed. | Adds confirmed weight. |
| `FAIL` | Inspected scope supports absence of required evidence. | Adds no credit; weight remains applicable. |
| `UNKNOWN` | Evidence is incomplete, unsupported or ambiguous. | Adds no confirmed credit; lowers coverage. |
| `NOT_APPLICABLE` | Criterion is excluded by a supported profile or explicit evidence. | Weight is removed from the applicable denominator. |

A documentation/assets-only profile can exclude environment, execution and executable-test rules when inventory is complete and selected documentation is readable. Dataset applicability is inferred from repository signals and documentation. Consistent explicit no-data statements can exclude dataset rules. Supported manifests with no external dependencies can exclude relevant version and resolution checks.

## 6. Deterministic audit rule catalog

The policy has 18 weighted rules across six categories with a total maximum weight of 100 before exclusions. The catalog is implemented in [engine.py](src/backend/repolens/engine.py) and [methodology.py](src/backend/repolens/methodology.py). The full methodology is included [here](assets/docs/METHODOLOGY.md).

| Rule | Weight | Static criterion |
| --- | ---: | --- |
| DOC01 | 4 | A nonempty root README exists. |
| DOC02 | 6 | Documentation identifies the project's purpose. |
| DOC03 | 10 | Installation, setup or usage guidance is present. |
| ENV01 | 5 | A recognized nonempty dependency or build manifest exists. |
| ENV02 | 7 | Every evaluable dependency has a version constraint. |
| ENV03 | 8 | Each detected project has matching resolution evidence or exact direct pins. |
| RUN01 | 8 | Documentation includes a recognized execution or build command. |
| RUN02 | 6 | Documented execution guidance resolves to a script, task or native build target in the inventory. |
| RUN03 | 6 | Documentation describes expected or generated output. |
| DATA01 | 5 | Where applicable, the dataset source is documented. |
| DATA02 | 5 | Where applicable, data acquisition or generation is documented. |
| DATA03 | 5 | Where applicable, data preparation is documented. |
| TEST01 | 5 | A test or specification artifact appears in the inventory. |
| TEST02 | 5 | Documentation includes a recognized validation command. |
| TEST03 | 5 | Documentation provides an expected result, metric, baseline or acceptance criterion. |
| TRACE01 | 4 | A nonempty root license or copying file is present. |
| TRACE02 | 3 | Citation, authorship, contributor or maintainer information is documented. |
| TRACE03 | 3 | Version history, changelog or release notes are documented. |

Documentation, environment and execution each have 20 points. Data provenance and verification each have 15. Traceability has 10. The weights emphasize the steps required to understand, establish and execute an environment while retaining the importance of data, verification and version history.

Evidence records contain path, excerpt, line number when available and optional blob identifier. For GitHub scans, URLs refer to the specific commit and source path with line anchors where text was inspected. Absence findings state the searched scope. Confidence labels describe the detection method qualitatively.

## 7. Reproducibility scoring methodology

Let `A` be the total weight of all applicable rules, `P` the total weight of passed rules, and `U` the total weight of unknown rules. Failed and unknown rules remain in `A`. The following expressions are implemented directly in the engine.

```text
Readiness score = 100 × P / A
Inspection coverage = 100 × (A − U) / A
Possible upper score = 100 × (P + U) / A
```

The same formulas produce per-category metrics. The overall score is computed from all applicable weights. Numeric results are rounded to one decimal place. A zero applicable denominator produces an unscored result. Coverage below 80% is marked provisional.

For example, 60 passed points, 20 failed points and 20 unknown points out of 100 applicable points yield a confirmed readiness score of 60, coverage of 80%, and a possible score range of 60–80. The upper value assumes every currently unknown rule eventually passes. This range describes unverified weight and is not a statistical confidence interval.

The dashboard provides five readiness bands. Getting started spans 0 to under 20, Early progress 20 to under 40, Taking shape 40 to under 70, Great work 70 to under 80, and Excellent 80–100. The score explorer uses an explicitly illustrative example value. These bands and the 80% coverage threshold are engineering guidelines yet to be calibrated against a representative corpus.

## 8. Technical implementation and workflow

### 8.1 Backend and background processing

FastAPI provides endpoints for health, scan submission, history, individual scan details, deletion, JSON and Markdown export, methodology and optional AI review. A submission returns HTTP 202 and a scan identifier. The frontend polls for progress using that identifier. The database stores timestamps, repository identity, status, processing attempts, errors and the completed JSON report. A related audit-choice record stores the selected mode.

The worker claims queued records using a conditional update, acquires the snapshot and runs the rules, then persists the report. Job identifiers include an attempt number, allowing maintenance to recover missing queue entries. The maintenance service runs every 30 seconds and can requeue eligible jobs, mark stale scans as timed out and delete expired records. State updates are restricted to active scans, preventing ordinary late updates to already terminal records. The pure engine can also be exercised independently using `repolens.cli`, including its synthetic offline demonstration.

### 8.2 Frontend and report interaction

The responsive interface includes repository input, audit mode selection, a pre-audit checklist, sample score explorer, live progress, overall and category metrics, detailed rule outcomes, linked source evidence, history search, exports, theme controls and a scrollable methodology catalog. An optional full-screen AI reader explains observed gaps. The installation guide organizes steps by prerequisites, dependencies, configuration, launch and verification, alongside their evidence and unresolved details.

The report schema contains repository identity, commit SHA, schema and policy version, ecosystem profile, readiness and coverage, category metrics, all rule outcomes, evidence, inspected/skipped paths and limitations. Optional AI output is attached separately. Historical reports retain the versions of the scoring policy and engine that produced them.

The project uses dependency records in `backend/requirements.txt` and `frontend/package-lock.json` to make its own environment repeatable. Docker Compose coordinates its required services. See the [implementation guide](src/README.md) for installation and verification commands.

## 9. AI-assisted explanation and installation guide

RepoLens provides two audit modes. Rule-based mode produces the complete deterministic report without model credentials. AI-assisted mode performs that same audit, then requests short explanations and suggestions for `FAIL` and `UNKNOWN` findings. Google Gemini and OpenAI integrations are implemented using server-side HTTP clients. Gemini is selected with the `REPOLENS_AI_PROVIDER` configuration setting, and OpenAI is the alternate provider.

The request includes repository and commit identifiers, inferred ecosystems, bounded findings, selected evidence excerpts and setup source records. The model is instructed to treat repository contents as untrusted evidence and avoid invented findings, commands, file names or test results. Its response is checked against a Pydantic schema and the exact expected set of rule identifiers. Setup steps must reference a valid source index. Commands displayed in a guide are attached by RepoLens from recognized documentation lines or inferred configuration evidence. The collector labels inferred commands, prioritizes setup stages and filters certain sensitive text patterns.

The AI layer provides explanations, suggestions, installation steps and unresolved questions. The engine continues to determine the readiness score, coverage, rule statuses and evidence. Successful reviews are stored alongside the report and can be returned on subsequent review requests. Provider failures, timeouts and quota errors preserve the underlying report, with retry available on the saved result.

AI-generated guidance may still contain inaccurate advice. Reviewers should inspect its cited sources and validate commands before execution. The release record establishes live Gemini demonstrations and mocked provider tests for OpenAI.

![AI report reader from a live sample](assets/screenshots/sample-ai-report.png)

*Figure 3. Actual AI report preview generated for the saved public Python repository scan.*

![Installation guide from the same sample](assets/screenshots/sample-installation-guide.png)

*Figure 4. Actual setup guide preview from the same saved audit.*

## 10. Security, privacy and reliability

RepoLens inspects untrusted repositories without executing their code, installing their dependencies, running their tests or following repository-provided external links. URL validation, fixed GitHub endpoints, disabled automatic redirects, byte and time limits and selected in-memory archive reads reduce exposure to arbitrary source acquisition. The optional GitHub token stays server-side, and the public archive client does not receive it.

The API assigns a cryptographically generated anonymous browser session token, stores its SHA-256 digest as the owner identifier, and checks ownership when returning, exporting, deleting or reviewing scans. The cookie is HttpOnly and SameSite=Strict with a configurable Secure setting. State-changing requests check the origin. Scan history has a 30-day retention period and is associated with the browser's session. User accounts and cross-device history are not currently implemented.

Submission controls include a per-session active scan restriction, session and IP request limits, queue-depth controls and optional AI review quotas. AI review permits four requests per browser session and 30 globally per fixed hour. Persisted queued scans can be recovered when enqueueing initially fails. Docker Compose exposes only the web port on localhost by default. Database and provider credentials are server configuration, and `.env.example` supplies placeholders while actual `.env` files are excluded from Git.

The release is intended for local execution. A publicly hosted deployment would require TLS, secure cookies, a trusted proxy configuration for rate limits, operational monitoring, demonstrated backup restoration, versioned database migrations and capacity evaluation.

## 11. Testing and evaluation

The evaluation covers software verification and live demonstrations. The figures below are from the source release record dated 19 December 2026 and the saved report artifacts. They describe recorded implementation checks rather than a newly conducted independent accuracy benchmark.

### 11.1 Implementation verification

| Recorded check | Release result |
| --- | --- |
| Backend tests on Windows (Python 3.13) | 105 passed. |
| Backend tests in newly built Linux API container | 104 passed, 1 skipped (platform-specific frontend source encoding check). |
| Backend tests under dummy and primary Gemini configurations | 104 passed, 1 skipped in each run. |
| TypeScript checking and production frontend build | Passed. |
| Chromium browser tests against existing and isolated Compose stacks | 20 passed in each run. |
| Clean Docker Compose installation | All six services started from a no-cache build with fresh storage and empty credentials. |
| Real browser no-key judge workflow | Sample submission, completion, matching JSON export, history and cleanup passed. |

The backend tests exercise scoring rules, unknown and inapplicable outcomes, dependency parsing, snapshot restrictions, session ownership, queue recovery, reports and installation guide behavior. Browser tests use controlled fixtures for predictable UI behavior, including progress, exports, methodology, the AI reader and responsive layouts. Separate live smoke checks exercise actual GitHub acquisition and optional provider calls. Test source is included in [backend/tests](src/backend/tests/) and [frontend/tests](src/frontend/tests/). Complete recorded results appear in the [release verification](assets/docs/STATUS.md#hackathon-release-verification--2026-12-19).

The reorganized submission was also verified on 19 December 2026. All 105 Windows backend tests passed, all six services started successfully following a separate Docker Compose build on localhost port 3101, and a live no-key Python audit completed with matching JSON and Markdown exports, session isolation, and successful cleanup. This test reproduced the saved sample's 32/100 score and 85% coverage at the same commit. The relocated runtime source and Compose configuration were checked against the original release snapshot.

### 11.2 Live repository demonstrations

| Repository | Deterministic score | Coverage | Recorded outcome |
| --- | ---: | ---: | --- |
| `pypa/sampleproject` (Python) | 32/100 | 85% | 18 rules; Gemini review supplied 12 explanations and four installation guide steps. |
| `sindresorhus/is` (TypeScript) | 39/100 | 39% | 18 rules; provisional; repeat Gemini review supplied 11 explanations and three guide steps. |

The Python sample was acquired at commit [`621e4974ca25ce531773def586ba3ed8e736b3fc`](https://github.com/pypa/sampleproject/tree/621e4974ca25ce531773def586ba3ed8e736b3fc). The preserved [JSON export](src/examples/sample-report.json) contains all 18 outcomes and selected evidence. It records 12 discovered paths, three inspected text files and a complete inventory. Six rules passed, nine failed and three were unknown. No rule was marked inapplicable. The score range was 32–47.

| Category | Score | Coverage |
| --- | ---: | ---: |
| Documentation | 50.0 | 100.0% |
| Environment | 25.0 | 100.0% |
| Execution | 40.0 | 100.0% |
| Data provenance | 0.0 | 0.0% |
| Verification | 33.3 | 100.0% |
| Traceability | 40.0 | 100.0% |

The report illustrates absence and uncertainty. Evidence for ENV02 includes dependency declarations in `pyproject.toml` lacking explicit constraints. The three data rules are unknown because dataset applicability was not established. Their combined weight is 15, so overall coverage is 85% and the possible upper score is 47. The saved AI review preserves these values.

For the TypeScript repository, the 39% coverage gave a provisional result. The release record documents an initial Gemini timeout, retention of the deterministic report and a successful repeat AI audit. The same deterministic score and coverage were preserved by the AI enrichment. The demonstrations establish feasibility for these examples and show recovery when an optional provider encounters problems. They do not establish general accuracy, sensitivity, specificity or comparative project quality.

The [saved Markdown report](src/examples/sample-report.md), [JSON export](src/examples/sample-report.json) and screenshots in Section 9 are inspectable evaluation artifacts.

## 12. Results and discussion

The recorded tests and two live demonstrations show that RepoLens can acquire a fixed repository version, evaluate its evidence using a versioned policy, produce structured findings, store reports and offer optional guidance. The result can be checked against the linked commit, which helps a reviewer investigate why a rule received its status.

The acquisition budget creates a tradeoff between coverage and resource use. Large repositories may require REST fallback and leave more criteria unresolved. A report with 85% coverage should be interpreted differently from a report with 39% coverage, even when both return numeric confirmed scores. The possible upper score makes the remaining uncertainty visible.

The saved sample also exposes a concrete opportunity for improvement. RUN01 passed using a pattern matched in `LICENSE.txt`. Generic command matching can interpret ordinary text as execution evidence. A more context-sensitive detector and a human-annotated corpus would help evaluate such false findings. Preserving evidence links and finding explanations enables scrutiny of these individual decisions.

The architecture allows web and worker responsibilities to scale independently when deployed appropriately. The demonstrated configuration is a local Compose stack. No cloud-hosting deployment, throughput benchmark, load-test claim or validated prediction of scientific reproducibility has been established in this release.

## 13. Limitations and future scope

- **Static evidence.** RepoLens does not independently install, run or test target repositories, obtain required datasets, or validate computed scientific results.
- **Pattern and parser limitations.** Documentation patterns can miss equivalent wording and match misleading contexts. Unsupported or dynamic manifests remain unknown. Lockfile presence does not establish freshness or dependency integrity.
- **Bounded acquisition.** Limits on archive size, files, requests and elapsed time constrain coverage. Binary data, symlinks, submodules and Git LFS targets are outside the inspected scope.
- **Numerical policy.** Rule weights, score bands and the provisional threshold are engineering choices. Future work should annotate a representative corpus, measure per-rule false positives/negatives and assess reviewer agreement.
- **AI reliability.** Generated guidance may contain inaccurate advice and depends on provider access, quota and availability. Future research should evaluate guide factuality and practical usefulness.
- **Operational maturity.** Public hosting requires monitoring, backup and restore verification, database migrations, deployment-specific security configuration and capacity validation.
- **Future functionality.** Comparing audits at two commits, identifying resolved and newly unknown criteria, expanding ecosystem parsers and introducing long-lived accounts are practical next steps. Historical reports retain their original policy versions for traceability.

## 14. Conclusion

RepoLens implements a practical, evidence-based assessment of repository reproducibility readiness. It uses a deterministic, versioned policy, recognizes multiple software ecosystems, connects findings to immutable source snapshots and exposes uncertainty through inspection coverage. Its optional language-model integration supplies actionable guidance and source-supported setup instructions without controlling the audit metrics. The application runs locally through Docker Compose without AI credentials and includes source, methodology, tests and recorded evaluation artifacts for independent review.

The project provides a transparent method for preparing software repositories for handover or research artifact evaluation. Future calibration and independent execution-based validation are needed to establish how well these static signals predict real installation and reproduction outcomes.

## References

1. National Academies of Sciences, Engineering, and Medicine. *Reproducibility and Replicability in Science.* Washington, DC: The National Academies Press, 2019. [DOI: 10.17226/25303](https://doi.org/10.17226/25303).
2. Barker, M., Chue Hong, N. P., Katz, D. S., et al. Introducing the FAIR Principles for research software. *Scientific Data*, 9, 622 (2022). [DOI: 10.1038/s41597-022-01710-x](https://doi.org/10.1038/s41597-022-01710-x).
3. Association for Computing Machinery. *Artifact Review and Badging.* [ACM Publications Policy](https://www.acm.org/publications/policies/artifact-review-and-badging-current).
4. Rust Project. *The Cargo Book: Specifying Dependencies.* [Reference](https://doc.rust-lang.org/cargo/reference/specifying-dependencies.html).
5. The Go Authors. *Go Modules Reference.* [Reference](https://go.dev/ref/mod).
6. Microsoft. *Package references (PackageReference) in project files.* [NuGet documentation](https://learn.microsoft.com/en-us/nuget/consume-packages/package-references-in-project-files).
7. RepoLens development team. *RepoLens Methodology 0.2.0.* [Versioned methodology](assets/docs/METHODOLOGY.md) and [rule implementation](src/backend/repolens/engine.py).
8. RepoLens development team. *Hackathon Release Verification*, 19 December 2026. [Release record](assets/docs/STATUS.md#hackathon-release-verification--2026-12-19), [live sample report](src/examples/sample-report.md) and [structured sample export](src/examples/sample-report.json).

## Appendix A. Reproduce the demonstration

Start Docker Desktop. From the root of the submission checkout, run:

```powershell
cd src
docker compose up --build -d --wait
```

Open [http://localhost:3000](http://localhost:3000), select **Use sample repository**, choose **Rule-based (AI-free)** and click **Audit repository**. Inspect the score, coverage, evidence and JSON export. A live default branch can change after the saved example, so compare commit SHAs before interpreting differences.

To run the backend suite from `src/`:

```powershell
docker compose exec -T api python -m pytest -q
```

To enable optional AI review, configure your own provider key in `src/.env` as described in the [implementation README](src/README.md#ai-review). A key is optional for the deterministic workflow.
