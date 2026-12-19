# 🚀 3SVK Season 4 Workspace — Team thalluritharun2036

Welcome to the official project repository for Team thalluritharun2036 in the 3SVK National Research & Innovation Challenge Season 4.

- **Team Roster & Details**
  - **Team Name / ID:** thalluritharun2036 (ID: 54)
  - **Team Leader:** Tharun Thalluri (SRM University, Amaravati) — [GitHub Profile](https://github.com/thalluritharun)
  - **Team Member:** Sahil Sakalabhakthula (SRM University, Amaravati)
  - **Team Member:** Shaik Ashrath (SRM University, Amaravati)

---

## 📦 Repository Structure & Submission Requirements

All project components must be committed inside this repository:

- `paper.md` — Technical Write-up / Research Paper submission
- `/src/` — Source Code, Jupyter Notebooks, and Implementation Scripts
- `/assets/` — Diagrams, Documentation, and Media Assets

---

# RepoLens — Team Early Risers (ID 54)

**Project:** RepoLens, an evidence-based repository reproducibility-readiness auditor.

Early Risers is the updated name of the team registered above. RepoLens was developed at SRM University, Amaravati for the 3SVK National Research & Innovation Challenge, Season 4.

RepoLens accepts a public GitHub repository URL, inspects a commit-pinned source snapshot with 18 weighted static checks, and produces an evidence-linked readiness report. Optional Gemini or OpenAI review explains the findings and generates a source-supported installation guide. The rule-based audit works without an API key.

## Start the application

Install Git and Docker Desktop (with Docker Compose), start Docker, then run from this submission repository:

```powershell
cd src
docker compose up --build -d --wait
```

Open [http://localhost:3000](http://localhost:3000). Choose **Use sample repository**, select **Rule-based (AI-free)**, and click **Audit repository**. For optional AI mode, follow the [implementation guide](src/README.md#ai-review). Ordinary audits require no credentials.

Stop the local application with `docker compose stop` while in `src/`.

## Submission contents

| Location | Contents |
| --- | --- |
| [paper.md](paper.md) | Technical research paper covering the problem, architecture, method, all 18 rules, scoring, security, implementation, results, and limitations. |
| [src/](src/) | Complete runnable implementation, dependency locks, configuration, source, tests, scripts, and live report examples. |
| [src/README.md](src/README.md) | Detailed installation, optional AI configuration, and verification instructions. |
| [assets/docs/](assets/docs/) | Methodology, release verification, technical decisions, and developer learning guide. |
| [assets/diagrams/](assets/diagrams/) | System architecture and audit workflow diagrams. |
| [assets/screenshots/](assets/screenshots/) | Actual screenshots rendered from the saved AI-assisted report. |

## Demonstration and evaluation

If you cannot run Docker, inspect the [saved audit report](src/examples/sample-report.md) and [JSON export](src/examples/sample-report.json) for `pypa/sampleproject`. The report was produced on 2026-12-19 from public repository commit `621e4974ca25ce531773def586ba3ed8e736b3fc`. The same report has an [AI reader preview](assets/screenshots/sample-ai-report.png) and [installation guide preview](assets/screenshots/sample-installation-guide.png).

The [release verification record](assets/docs/STATUS.md#hackathon-release-verification--2026-12-19) describes backend and browser tests, clean Docker installation, and live rule-based and Gemini-assisted scans. The score is a static readiness heuristic. It does not certify that a project executes or that its research results reproduce.

Development source snapshot: [`85d1b3a30256086314a0ad2502c6dc1d12e107d7`](https://github.com/thalluritharun/RepoLens/tree/85d1b3a30256086314a0ad2502c6dc1d12e107d7).
