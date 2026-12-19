# RepoLens

A local-first reproducibility-readiness auditor for public GitHub repositories of any language or type.
It inspects source files without installing dependencies or executing repository code.
The product name is **RepoLens**; the preserved original feature list uses ReproLens.

## Hackathon demo and quick start

**Try the live-generated [sample audit report](examples/sample-report.md)** if you cannot start the project. The accompanying [JSON export](examples/sample-report.json) contains the structured findings, linked evidence, AI notes, and installation guide. This is a real public-repository audit of `pypa/sampleproject`, generated with Gemini on 2026-12-19. See the [AI report preview](../assets/screenshots/sample-ai-report.png) and [installation guide preview](../assets/screenshots/sample-installation-guide.png) rendered from that saved report.

### Requirements

- Git (or download and extract the repository ZIP).
- Docker Desktop with the Docker Compose v2 command (Windows/macOS), or Docker Engine and the Compose plugin (Linux). On Windows, start Docker Desktop with its WSL 2 backend.
- Internet access for the first image build, GitHub acquisition, and optional AI reviews. Port 3000 must be available.

No separate Python, Node.js, PostgreSQL, Redis, or AI key is needed to start the rule-based website.

### Run RepoLens

Open a terminal **in this `src/` directory** (where `compose.yaml` is located). Start Docker first, then run:

```sh
docker compose up --build -d --wait
```

The first build may take several minutes. Open **http://localhost:3000**. Select **Use sample repository**, choose **Rule-based (AI-free)**, and click **Audit repository**. The report includes its readiness band, confidence/coverage, evidence, and JSON/Markdown export. The API reference is at http://localhost:3000/api/docs.

For the full AI experience, configure Gemini as described under [AI review](#ai-review) and choose **AI-assisted**. Open **View AI report** and **Open installation guide** in the finished report.

Check service availability with:

```sh
docker compose ps
docker compose logs --tail=80 worker
```

To stop or resume the application:

```sh
docker compose stop
docker compose start
```

Named Docker volumes hold PostgreSQL and Redis data. Stop preserves scan history. The web port binds only to localhost. Database, queue, and API ports are internal.

### Troubleshooting

- **Docker is unavailable:** start Docker Desktop or the Docker daemon and run `docker compose version`.
- **Port 3000 is already in use:** stop the application currently using it, then retry.
- **A container is unhealthy:** check `docker compose ps` and `docker compose logs --tail=80 api`.
- **GitHub fetch fails:** try the sample repository or check internet access. Set an optional GitHub token for the bounded REST fallback.
- **AI is disabled or Gemini returns an error:** see the AI configuration below. The rule-based workflow works without credentials.

## Learn the engine without Docker

To create an optional local development environment using Python 3.13:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

Run from the backend folder:

```powershell
cd backend
..\.venv\Scripts\python.exe -m repolens.cli --demo --format markdown
..\.venv\Scripts\python.exe -m pytest -q
```

`--demo` uses synthetic files and makes no network calls. `--path PATH` inspects local files;
`--url https://github.com/owner/repository` fetches a real public repository.
The demo deliberately leaves pandas unpinned. Change that entry in `repolens/cli.py`
to an exact version, rerun, and inspect ENV02 and ENV03. This is your first exercise.
Local/demo reports have no GitHub evidence links and explicitly identify this limitation.

## Architecture

Browser -> Next.js same-origin proxy -> FastAPI -> PostgreSQL scan record -> Redis/RQ queue
-> Python worker -> GitHub snapshot -> deterministic rules -> stored report -> browser.

- `backend/repolens/engine.py`: pure analysis, 18 rules, evidence, conservative scoring.
- `backend/repolens/github.py`: validated URLs, commit-pinned source acquisition, byte/time limits.
- `backend/repolens/api.py`: anonymous sessions, access control, submissions, exports, deletion.
- `backend/repolens/jobs.py`: job execution and guarded state changes.
- `backend/repolens/maintenance.py`: recovery, stale-job handling, 30-day retention.
- `frontend/app/`: responsive Next.js dashboard and styling.

Read [the learning guide](../assets/docs/LEARNING.md), [the methodology](../assets/docs/METHODOLOGY.md), and
[implementation status](../assets/docs/STATUS.md) before extending the product.

## Configuration

Defaults work locally without an `.env` file. The scanner resolves the public Git HEAD and downloads a commit-pinned source archive. Archives over 24 MiB or 100,000 entries use a bounded REST fallback. To raise the fallback REST quota, create `.env` from the template if needed, set an optional read-only `GITHUB_TOKEN` in it, and recreate the backend:

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
# Edit .env locally; never paste your token into chat or commit it.
docker compose up -d --force-recreate api worker maintenance
```

The token is server-side only. Repository redirects are rejected; submit the new URL instead.
Sessions use HttpOnly SameSite=Strict cookies, hashed ownership keys, and 30-day expiration.
History is limited to the current browser's cookie. Losing the cookie loses access.

## Verification

The production-image backend tests run without external AI calls:

```sh
docker compose exec -T api python -m pytest -q
```

For development and browser tests, install Node.js 24 and Python 3.13 locally. From the `src/` directory:

```sh
cd frontend
npm ci
npx playwright install chromium
npm run typecheck
npx playwright test
```

On PowerShell, use `npm.cmd` and `npx.cmd` if script execution is restricted. Run the browser tests while Docker is serving the website on localhost:3000. They mock API responses in the test browser and cover scan progress, ownership-facing flow, exports, the AI reader, installation guide, score and theme controls, and mobile layout.

With the optional Python environment created above, run the separate live integration script from the `src/` directory:

```powershell
.\.venv\Scripts\python.exe scripts\smoke.py
.\.venv\Scripts\python.exe scripts\smoke.py --mode ai
```

On Linux/macOS, use `.venv/bin/python scripts/smoke.py`. The AI smoke test consumes provider quota and requires a configured key. Each smoke test creates and removes its own private scan. Python and npm dependencies are locked in `backend/requirements.txt` and `frontend/package-lock.json`. See the [release verification results](../assets/docs/STATUS.md#hackathon-release-verification--2026-12-19).

## Limits and next milestones

This is a developmental readiness heuristic, not scientific reproducibility certification.
Auditing accepts software, scripts, static sites, datasets, documentation, and mixed repositories.
The universal baseline checks documentation and traceability. Ecosystem-specific checks recognize
nested manifests and parse bounded static declarations for Python, JavaScript/TypeScript, Rust,
Go, PHP, Dart/Flutter, Maven, and .NET. Other recognized or unknown formats use explicit unknown
results instead of Python-specific failures. See the methodology for exact coverage.
Documentation/assets-only profiles require complete inventory and readable selected docs;
checks that require executable code are then marked inapplicable. Unsupported/dynamic syntax,
ambiguous workspace lock coverage, and incomplete acquisition remain unknown.

Commit comparisons, report caching, accounts, and cloud hosting are future work.
Before public deployment, complete corpus calibration, HTTPS/secure cookies, deployment-specific
proxy/IP controls, queue abuse testing, monitoring, and a verified database backup/restore.
See `../assets/docs/STATUS.md` for the actual validation completed in this checkout.

## Version 0.2 changes

The Python-only input restriction is removed. New reports include an inferred repository profile
and use policy `multi-ecosystem-v2`. Historical reports retain their original score and policy;
run a new scan for updated analysis. The detailed in-app methodology loads the actual backend
rule catalog. UI strings are stored as UTF-8, with encoding regression tests and `.editorconfig`.

## Graphify knowledge map

`graphify-out/graph.html`, `graphify-out/graph.json`, and `graphify-out/GRAPH_REPORT.md` map this
application's code and documentation. They are development artifacts, not a runtime scan
dependency. The report records extraction provenance, graph-health warnings, and token-accounting
limitations. `scripts/build_graph.py` prepares/rebuilds the graph using the installed graphifyy
interpreter; changed documentation requires fresh semantic extraction before a full rebuild.
Generated graph outputs are excluded by the submission repository’s `.gitignore`. No scanned repository is modified and no GitHub write permission is requested.


## AI review

The AI-assisted audit adds tailored explanations and actionable suggestions to failed and unknown checks, alongside an evidence-linked installation guide. The rule engine produces the same readiness score in either mode.

### Configure Google Gemini (AI Studio)

Copy `.env.example` to `.env` if you do not already have one. In PowerShell use `Copy-Item .env.example .env`; on Linux/macOS use `cp .env.example .env`.

Edit the local **`.env`** file:

```dotenv
REPOLENS_AI_PROVIDER=gemini
GEMINI_API_KEY=<your Gemini AI Studio API key>
GEMINI_MODEL=gemini-3.5-flash
```

Use a model available to your Google AI Studio project. Replace the placeholder with a real key in your local file. The template deliberately contains empty credentials and `.env` is ignored by Git. Then recreate the services so that both the API and worker see the key:

```sh
docker compose up -d --force-recreate api worker
```

Refresh the website. AI-assisted mode becomes available when the server has a configured key. Gemini usage is subject to your project's quota and model availability. If a review receives HTTP 503, RepoLens makes a bounded automatic retry and preserves the deterministic report if the provider remains unavailable. If the response takes too long, the base report is also saved with an actionable error. You can retry either case from the saved report with **Generate AI review**. A 429 is a provider or app usage limit, as identified in the error message.

For OpenAI, set `REPOLENS_AI_PROVIDER=openai`, `OPENAI_API_KEY`, and optionally `REPOLENS_AI_MODEL` in `.env` and recreate the same services. Keys stay on the server; AI reviews send bounded findings and setup evidence to the configured provider.

### Installation guide and report library

New AI-assisted scans include setup instructions supported by README and configuration evidence at the audited commit. Each step links to its source. Inferred commands and details to confirm are identified separately. Reports can be viewed in a full-screen AI reader, exported as JSON or Markdown, found through the report library, or deleted from browser history.
