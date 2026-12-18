# Resume-to-Job Matcher
[![Docker CI/CD](https://github.com/overtides/resume-job-matcher/actions/workflows/docker.yml/badge.svg)](https://github.com/overtides/resume-job-matcher/actions/workflows/docker.yml)

A Python-based resume-to-job matching application that applies natural language processing techniques, text embeddings, and cosine similarity to identify and rank relevant job opportunities.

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

```mermaid
flowchart TB
    subgraph IN["Inputs"]
        R["Resume file<br/>.txt / .pdf / .docx"]
        CLI["CLI options<br/>--resume --top --what --where --real"]
        ENV[".env<br/>ADZUNA_APP_ID, ADZUNA_APP_KEY<br/>GOOGLE_PROJECT_ID (real mode)"]
    end

    M["main.py<br/>orchestrator (local or Docker)"]

    subgraph APP["Application modules"]
        subgraph RP["resume_processing"]
            RPR["ResumeProcessor"] --> RL["ResumeLoader"]
            RPR --> RPA["ResumeParser<br/>text, education, skills"]
        end
        subgraph JP["job_processing"]
            JF["JobFetcher<br/>Adzuna client, max 3 pages"]
            JS["JobStorage<br/>save() only"]
        end
        subgraph EM["embedding"]
            JM["JobMatcher"]
            IES["IEmbeddingService"]
            ES["EmbeddingService<br/>Vertex AI"]
            MES["MockEmbeddingService<br/>256-dim hashed word counts<br/>(default)"]
            SC["SimilarityCalculator<br/>cosine similarity"]
            TJS["TopJobSelector"]
            JM --> IES
            JM --> SC
            JM --> TJS
            ES -.implements.-> IES
            MES -.implements.-> IES
        end
    end

    subgraph EXT["External services"]
        ADZ["Adzuna Jobs API"]
        VTX["Google Vertex AI<br/>gemini-embedding-001<br/>(only with --real)"]
    end

    subgraph OUT["Outputs"]
        CON["Console: ranked top N<br/>title, company, location, similarity"]
        FILE["adzuna_jobs.json<br/>(written, never read back)"]
    end

    CLI --> M
    ENV --> M
    R --> M
    M -->|1. resume path| RPR
    M -->|2. fetch| JF
    M -->|3. save| JS
    M -->|4. resume text + jobs<br/>+ chosen embedding service| JM
    JF <-->|HTTPS| ADZ
    ES <-->|batches of 20| VTX
    JS --> FILE
    JM -->|top jobs| M
    M --> CON
```

### UML Class Diagram

Illustrates the application's key classes, interfaces, dependencies, and relationships, including the interchangeable mock and Google Vertex AI embedding implementations.

```mermaid
classDiagram
    direction TB

    class main {
        <<module>>
        +main(use_mock, resume_path, top_n, what, where)
        +display_name(value)
    }

    namespace resume_processing {
        class ResumeProcessor {
            +loader: ResumeLoader
            +parser: ResumeParser
            +process_resume(filepath: str) dict
        }
        class ResumeLoader {
            +load(filepath: str) Optional~str~
            -_read_txt(filepath) str
            -_read_pdf(filepath) str
            -_read_docx(filepath) str
        }
        class ResumeParser {
            +LIST_OF_SKILLS: list
            +normalize_text(text) str
            +section_extractor(text, start_headers, end_headers) list
            +extract_skills(text) list
            +extract_sections(text) dict
        }
    }

    namespace job_processing {
        class JobFetcher {
            +app_id: str
            +app_key: str
            +country: str
            +fetch_job_positions(what, where, results_per_page=50, max_pages=5, delay=1) list
        }
        class JobStorage {
            +save(data: list, filename: str)
            +merge(new_data, filename) list
            +save_and_merge(new_data, filename)
        }
    }

    namespace embedding {
        class JobMatcher {
            +embedding_service: IEmbeddingService
            +similarity_calculator: SimilarityCalculator
            +top_job_selector: TopJobSelector
            +find_top_jobs(resume_text, jobs_data, top_n=10) list
        }
        class IEmbeddingService {
            <<abstract>>
            +generate_embeddings(texts: List~str~) List~List~float~~
        }
        class EmbeddingService {
            -_client
            +EmbeddingService(project_id: str, location: str)
            +generate_embeddings(texts) List~List~float~~
        }
        class MockEmbeddingService {
            +dims: int = 256
            +generate_embeddings(texts) List~List~float~~
            -_embed(text: str) List~float~
        }
        class SimilarityCalculator {
            +INVALID = -1.0
            +cosine_similarity(resume_embedding, job_embeddings)$ list~tuple~
        }
        class TopJobSelector {
            +select_top_jobs(jobs, similarities, top_n=10)$ list~dict~
        }
    }

    main ..> ResumeProcessor
    main ..> JobFetcher
    main ..> JobStorage
    main ..> JobMatcher
    main ..> MockEmbeddingService : default
    main ..> EmbeddingService : --real
    ResumeProcessor *-- ResumeLoader
    ResumeProcessor *-- ResumeParser
    JobMatcher o-- IEmbeddingService : injected
    JobMatcher *-- SimilarityCalculator
    JobMatcher *-- TopJobSelector
    IEmbeddingService <|.. EmbeddingService
    IEmbeddingService <|.. MockEmbeddingService
```

### UML Sequence Diagram

Illustrates the application's execution flow, showing how the CLI, resume processing, job fetching, embedding service, similarity calculator, and top job selector interact to produce ranked job recommendations.

```mermaid
sequenceDiagram
    actor User
    participant M as main.py
    participant RP as ResumeProcessor
    participant RL as ResumeLoader
    participant PA as ResumeParser
    participant ES as IEmbeddingService<br/>(Mock or Vertex AI)
    participant JF as JobFetcher
    participant AZ as Adzuna API
    participant JS as JobStorage
    participant JM as JobMatcher
    participant SC as SimilarityCalculator
    participant TS as TopJobSelector

    User->>M: python main.py [--resume --top --what --where --real]
    M->>M: check ADZUNA_APP_ID / ADZUNA_APP_KEY
    M->>RP: process_resume(resume_path)
    RP->>RL: load(filepath)
    RL-->>RP: raw text or None
    RP->>PA: extract_sections(text)
    PA-->>RP: {text, education, skills}
    RP-->>M: resume_data or None
    opt resume failed to load
        M-->>User: "Failed to parse resume." (return None)
    end
    alt default (mock)
        M->>ES: MockEmbeddingService()
    else --real
        M->>ES: EmbeddingService(project_id, "us-central1")
    end
    M->>JF: fetch_job_positions(what, where, max_pages=3)
    loop each page until empty or error
        JF->>AZ: GET /jobs/us/search/{page}
        AZ-->>JF: results
    end
    JF-->>M: jobs
    opt no jobs
        M-->>User: message (return [])
    end
    M->>JS: save(jobs, "adzuna_jobs.json")
    M->>JM: JobMatcher(embedding_service).find_top_jobs(resume_text, jobs, top_n)
    JM->>ES: generate_embeddings([resume_text])
    ES-->>JM: resume embedding
    JM->>ES: generate_embeddings(job_descriptions)
    ES-->>JM: job embeddings
    JM->>SC: cosine_similarity(resume_embedding, job_embeddings)
    SC-->>JM: [(index, score), ...]
    JM->>TS: select_top_jobs(jobs, similarities, top_n)
    TS-->>JM: [{title, company, location, similarity}]
    JM-->>M: top_jobs
    M-->>User: numbered list with similarity scores
```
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