# Resume-to-Job Matcher
[![Docker CI/CD](https://github.com/overtides/resume-job-matcher/actions/workflows/docker.yml/badge.svg)](https://github.com/overtides/resume-job-matcher/actions/workflows/docker.yml)

A Python-based resume-to-job matching application that applies natural language processing techniques, text embeddings, and cosine similarity to identify and rank relevant job opportunities.

![Resume-to-Job Matcher Demo](docs/demo.png)

## Features

- **Resume parsing:** reads `.txt`, `.pdf`, and `.docx` files.
- **Live job search:** retrieves job postings through the Adzuna API.
- **Relevance ranking:** creates resume and job-description embeddings and ranks results using cosine similarity.
- **Two embedding modes:**
  - **Mock mode (default):** works offline and is useful for development and tests. It uses word-overlap-style features; it is not a substitute for semantic embeddings.
  - **Real mode:** uses Google Vertex AI embeddings with `gemini-embedding-001`.
- **Configurable search:** choose the job title, location, resume path, and number of results from the command line.
- **Automated testing:** 64 passing tests with 97% line coverage, covering individual components and interactions between application components.
- **Multi-platform container publishing:** GitHub Actions builds and publishes Docker images for AMD64 and ARM64 to GitHub Container Registry (GHCR).

## Requirements

- Python 3.11
- An Adzuna API account and credentials for live job searches
- Google Cloud project access and Application Default Credentials for real embedding mode
- Docker, if you want to run the container

## Setup

Clone the repository and enter its directory:

```bash
git clone https://github.com/overtides/resume-job-matcher.git
cd resume-job-matcher
```

Create and activate a virtual environment:

```bash
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Create your local environment file from the example:

```bash
cp .env.example .env
```

On Windows Command Prompt, use:

```bat
copy .env.example .env
```

Add your Adzuna credentials to `.env`, using the variable names shown in `.env.example`. Keep `.env` private; it should not be committed to Git.

## Run the application

The default mode uses the mock embedder:

```bash
python main.py
```

Choose a resume, job title, location, and result count:

```bash
python main.py --resume Resume.txt --top 10 --what "Software Engineer" --where "Chicago, IL"
```

The command-line options are:

| Option | Default | Description |
|---|---|---|
| `--resume PATH` | `Resume.txt` | Path to a `.txt`, `.pdf`, or `.docx` resume |
| `--top N` | `10` | Maximum number of ranked jobs to display |
| `--what TEXT` | `Software Engineer` | Job title or search phrase |
| `--where TEXT` | `Chicago, IL` | Job-search location |
| `--real` | Off | Use real Google Vertex AI embeddings instead of the mock embedder |

The application needs valid Adzuna credentials to retrieve live postings. The mock embedding mode does not mean that job search data is mocked: it changes the embedding/ranking representation, not the source of the job listings.

## Real embeddings with Google Vertex AI

Real embedding mode uses the Vertex AI model `gemini-embedding-001`.

1. Set up or select a Google Cloud project with Vertex AI access.
2. Set `GOOGLE_PROJECT_ID` in your environment to that project ID.
3. Authenticate with Application Default Credentials:

   ```bash
   gcloud auth application-default login
   ```

4. Run the application with `--real`:

   ```bash
   python main.py --resume Resume.txt --top 10 --what "Software Engineer" --where "Chicago, IL" --real
   ```

A service account can also be used in environments where Application Default Credentials are configured from a service-account key. Do not commit service-account keys or other credentials to the repository.

## Run tests

Run the complete test suite from the project root:

```bash
python -m pytest -v
```

To generate a coverage report:

```bash
python -m pytest --cov --cov-report=term-missing
```

The test suite currently contains **64 passing tests** and achieves **97% line coverage**.

### Test Modules

The project includes automated tests built with `unittest` and executed through `pytest`.

| Test File | Description |
|---|---|
| `test_job_fetcher.py` | Tests API request construction, pagination, response handling, error handling, and credential protection. |
| `test_job_matcher.py` | Tests the job-matching coordinator and matching workflow. |
| `test_job_storage.py` | Tests JSON storage, merging, duplicate prevention, and file handling. |
| `test_main.py` | Tests command-line argument handling, application configuration, and execution behavior. |
| `test_resume_loader.py` | Tests loading `.txt`, `.pdf`, and `.docx` resumes, including invalid file handling. |
| `test_similarity_calculator.py` | Tests cosine similarity calculations and invalid embedding handling. |
| `test_top_job_selector.py` | Tests job ranking, selection, and boundary cases. |

### Testing Strategy

The test suite focuses on:

- **Component validation:** Verifying individual modules produce expected results.
- **Input validation:** Testing valid, invalid, and unexpected inputs.
- **Edge cases:** Handling empty files, missing data, and invalid embeddings.
- **Integration testing:** Verifying that multiple application components work together correctly.
- **Offline execution:** Running tests without requiring live Google Cloud credentials or external API calls.

The test suite is designed to run without live Google Cloud credentials. External services are mocked where appropriate so tests remain repeatable and do not require committing secrets.

### Continuous Integration

GitHub Actions automatically runs the test suite on pushes and pull requests targeting `main`. Docker image publishing occurs only after the test stage succeeds.


## Docker

Build the image from the repository root:

```bash
docker build -t jobmatcher:latest .
```

Run it with your local environment file and a resume mounted into the container:

```bash
docker run --rm \
  --env-file .env \
  -v "$(pwd)/Resume.txt:/app/Resume.txt:ro" \
  jobmatcher:latest \
  python main.py --resume /app/Resume.txt --top 10 --what "Software Engineer" --where "Chicago, IL"
```

For Windows PowerShell:

```powershell
docker run --rm --env-file .env -v "${PWD}/Resume.txt:/app/Resume.txt:ro" jobmatcher:latest python main.py --resume /app/Resume.txt --top 10 --what "Software Engineer" --where "Chicago, IL"
```

### Using Real Google Vertex AI Embeddings in Docker

To use real embeddings, configure Google Cloud Application Default Credentials (ADC) on your host machine:

```bash
gcloud auth application-default login
```

Mount your ADC credentials into the container at runtime:

```bash
docker run --rm \
  --env-file .env \
  -e GOOGLE_APPLICATION_CREDENTIALS=/root/.config/gcloud/application_default_credentials.json \
  -v "$HOME/.config/gcloud:/root/.config/gcloud:ro" \
  -v "$(pwd)/Resume.txt:/app/Resume.txt:ro" \
  jobmatcher:latest \
  python main.py --resume /app/Resume.txt --top 10 --what "Software Engineer" --where "Chicago, IL" --real
```

Ensure your `.env` file contains your Google Cloud project ID:

```env
GOOGLE_PROJECT_ID=your-google-cloud-project-id
```

**Security:** Never commit Google Cloud credentials, include them in your Docker image, or expose them in GitHub. Mount credentials at runtime instead.

## GitHub Actions and published Docker image

The workflow at `.github/workflows/docker.yml`:

1. Runs the automated test suite on pushes and pull requests targeting `main`.
2. Builds the Docker image after tests pass.
3. Publishes the image to GitHub Container Registry (GHCR) on pushes to the main branch.
4. Builds and publishes multi-platform images for both linux/amd64 and linux/arm64.

The published image is named:

```text
ghcr.io/overtides/resume-job-matcher:latest
```

A commit-specific tag is also published.

### Supported Platforms

- `linux/amd64` — Intel/AMD processors.
- `linux/arm64` — Apple Silicon Macs and other ARM64 systems.

Docker automatically selects the appropriate image for the host architecture when pulling the published image. No manual `--platform` argument is necessary on supported systems.

### Pull and Run the Published Image

Pull the latest image:

```bash
docker pull ghcr.io/overtides/resume-job-matcher:latest
```

Before running the container, create a local `.env` file containing your valid Adzuna API credentials.

Run the application with your local environment file and a resume mounted into the container:

```bash
docker run --rm --env-file .env \
  -v "$(pwd)/Resume.txt:/app/Resume.txt:ro" \
  ghcr.io/overtides/resume-job-matcher:latest \
  python main.py --resume /app/Resume.txt
```

The workflow uses the repository-provided `GITHUB_TOKEN`; no personal access token is required for publishing when the workflow has `packages: write` permission. 

## Project structure

```text
resume-job-matcher/
├── .github/
│   └── workflows/
│       └── docker.yml              GitHub Actions: tests, multi-platform Docker build, GHCR publishing
├── embedding/
│   ├── coordinator.py              JobMatcher: coordinates the matching workflow
│   ├── iembedding_service.py       Abstract interface for embedding backends
│   ├── embedding_service.py        Google Vertex AI backend
│   ├── mock_embedding_service.py   Offline backend for development and tests
│   ├── similarity_calculator.py    Cosine similarity
│   └── top_job_selector.py         Selects the top N matching jobs
├── job_processing/
│   ├── job_fetcher.py              Adzuna API client
│   └── job_storage.py              Saves and merges job data
├── resume_processing/
│   ├── resume_loader.py            Reads .txt, .pdf, and .docx files
│   ├── resume_parser.py            Extracts education and skills
│   └── resume_processor.py         Combines resume loading and parsing
├── tests/                          Unit and integration tests
│   ├── test_job_fetcher.py
│   ├── test_job_matcher.py
│   ├── test_job_storage.py
│   ├── test_main.py
│   ├── test_resume_loader.py
│   ├── test_similarity_calculator.py
│   └── test_top_job_selector.py
├── docs/
│   ├── demo.png                    Application screenshot
│   ├── architecture-diagram.png    Architecture diagram
│   ├── class-diagram.png           UML class diagram
│   └── sequence-diagram.png        UML sequence diagram
├── .dockerignore                   Files excluded from Docker builds
├── .env.example                    Environment variable template
├── .gitignore                      Files excluded from Git
├── Resume.sample.txt               Sample text resume
├── Resume.sample.docx              Sample Word resume
├── Resume.sample.pdf               Sample PDF resume
├── Dockerfile                      Docker image configuration
├── requirements.txt                Python dependencies
├── main.py                         Application entry point and CLI
└── README.md                       Project documentation
```

The application uses separate components for resume processing, job retrieval, embedding generation, and relevance ranking. This organization supports focused responsibilities and allows different embedding implementations to be used without changing the overall matching workflow.

## Architecture & UML Diagrams

The diagrams below illustrate the application's architecture, component organization, object-oriented design, and execution workflow.

### Architecture Diagram

Provides a high-level overview of the application's modules and how resume processing, job retrieval, embedding generation, similarity scoring, and job ranking work together.

![Application Architecture](docs/architecture-diagram.png)

### UML Class Diagram

Illustrates the application's key classes, interfaces, dependencies, and relationships, including the interchangeable mock and Google Vertex AI embedding implementations.

![UML Class Diagram](docs/class-diagram.png)

### UML Sequence Diagram

Illustrates the application's execution flow, showing how the CLI, resume processing, job fetching, embedding service, similarity calculator, and top job selector interact to produce ranked job recommendations.

![UML Sequence Diagram](docs/sequence-diagram.png)

## Design notes

The project is organized around common object-oriented design principles:

- **Single Responsibility Principle (SRP):** components have focused responsibilities, such as parsing resumes, retrieving job postings, creating embeddings, and coordinating the workflow.
- **Dependency Inversion Principle (DIP):** higher-level workflow code should depend on abstractions rather than concrete embedding implementations.
- **Open/Closed Principle (OCP):** embedding implementations can be extended without rewriting the ranking workflow.

## Limitations and considerations

- Job availability, descriptions, and application links come from the external Adzuna service and may change.
- The mock embedder is intended for offline development and tests. Its word-overlap representation is not equivalent to a trained semantic embedding model.
- Real embedding mode requires Google Cloud configuration, network access, and applicable Vertex AI permissions and billing.
- Similarity scores are ranking signals, not guarantees of candidate suitability or hiring outcomes.
- A resume contains personal information. Keep personal resumes, API credentials, and cloud keys out of public commits and container images.

## Security

- Store local secrets in `.env`; do not commit that file.
- Keep `.env.example` limited to placeholder values and variable names.
- Never commit service-account JSON keys, access tokens, or personal resumes.
- Review `.gitignore` and `.dockerignore` before building or publishing images.