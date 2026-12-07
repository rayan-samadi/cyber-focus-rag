# Repository Structure

This document defines the proposed layout for **Security Knowledge Assistant**. It is an architectural target: create directories as their implementation milestones begin rather than creating empty modules for every future feature.

## 1. Proposed tree

```text
security-knowledge-assistant/
├── README.md
├── STRUCTURE.md
├── pyproject.toml
├── uv.lock
├── .python-version
├── .gitignore
├── .env.example
├── docker-compose.yml
├── Dockerfile
│
├── config/
│   ├── app.toml
│   ├── sources.yaml
│   └── logging.yaml
│
├── data/                         # Local data; do not commit corpus by default
│   ├── raw/                       # Original downloaded files
│   │   ├── nist/
│   │   ├── owasp/
│   │   ├── cisa/
│   │   ├── mitre/
│   │   └── technical/
│   ├── extracted/                 # Parser output before normalization
│   ├── processed/
│   │   ├── documents/              # Normalized documents
│   │   └── chunks/                 # Chunk records / exports
│   ├── indexes/                    # Local exports or development indexes
│   └── manifests/
│       ├── sources.json            # Registered source state
│       └── ingestion_history.json  # Ingestion run records
│
├── src/
│   └── security_knowledge_assistant/
│       ├── __init__.py
│       ├── main.py                 # Application entry point
│       │
│       ├── api/
│       │   ├── __init__.py
│       │   ├── app.py              # FastAPI application construction
│       │   ├── dependencies.py     # Dependency wiring
│       │   └── routes/
│       │       ├── __init__.py
│       │       ├── health.py
│       │       ├── query.py
│       │       └── admin.py
│       │
│       ├── core/
│       │   ├── __init__.py
│       │   ├── config.py           # Typed application settings
│       │   ├── logging.py
│       │   └── exceptions.py
│       │
│       ├── ingestion/
│       │   ├── __init__.py
│       │   ├── pipeline.py         # Orchestrates ingestion stages
│       │   ├── registry.py         # Source registry and sync state
│       │   ├── acquisition/
│       │   │   ├── base.py
│       │   │   └── downloader.py
│       │   ├── adapters/
│       │   │   ├── base.py
│       │   │   ├── nist.py
│       │   │   ├── owasp.py
│       │   │   ├── cisa.py
│       │   │   ├── mitre_attack.py
│       │   │   └── technical_docs.py
│       │   ├── parsers/
│       │   │   ├── pdf.py
│       │   │   ├── html.py
│       │   │   ├── markdown.py
│       │   │   ├── json.py
│       │   │   └── stix.py
│       │   ├── normalization.py
│       │   ├── deduplication.py
│       │   ├── versioning.py
│       │   └── chunking/
│       │       ├── base.py
│       │       ├── structural.py
│       │       └── strategies.py
│       │
│       ├── domain/
│       │   ├── __init__.py
│       │   ├── document.py         # Canonical document model
│       │   ├── chunk.py            # Canonical chunk model
│       │   ├── source.py           # Source and provenance models
│       │   └── security_entities.py # Optional typed security entities
│       │
│       ├── storage/
│       │   ├── __init__.py
│       │   ├── database.py         # Database connection/session setup
│       │   ├── models.py           # Persistence models
│       │   ├── repositories/
│       │   │   ├── documents.py
│       │   │   ├── chunks.py
│       │   │   └── sources.py
│       │   └── migrations/
│       │
│       ├── indexing/
│       │   ├── __init__.py
│       │   ├── embeddings.py
│       │   ├── lexical.py
│       │   └── indexer.py
│       │
│       ├── retrieval/
│       │   ├── __init__.py
│       │   ├── query_processing.py
│       │   ├── dense.py
│       │   ├── lexical.py
│       │   ├── fusion.py           # RRF
│       │   ├── reranking.py
│       │   └── context.py
│       │
│       ├── generation/
│       │   ├── __init__.py
│       │   ├── llm.py
│       │   ├── prompts.py
│       │   ├── answer.py
│       │   ├── citations.py
│       │   └── abstention.py
│       │
│       ├── evaluation/
│       │   ├── __init__.py
│       │   ├── dataset.py
│       │   ├── retrieval_metrics.py
│       │   ├── answer_metrics.py
│       │   └── runner.py
│       │
│       └── observability/
│           ├── __init__.py
│           ├── events.py
│           ├── metrics.py
│           └── tracing.py
│
├── tests/
│   ├── unit/
│   │   ├── ingestion/
│   │   ├── retrieval/
│   │   └── generation/
│   ├── integration/
│   │   ├── test_ingestion_pipeline.py
│   │   ├── test_retrieval_pipeline.py
│   │   └── test_query_api.py
│   ├── evaluation/
│   │   └── golden_questions.jsonl
│   └── fixtures/
│
├── scripts/
│   ├── ingest.py
│   ├── reindex.py
│   └── evaluate.py
│
└── docs/
    ├── architecture/
    │   ├── overview.md
    │   └── decisions/
    ├── data/
    │   └── document-schema.md
    └── operations/
        └── ingestion-runbook.md
```

## 2. Responsibility boundaries

| Area | Owns | Should not own |
|---|---|---|
| `ingestion/` | Acquiring, parsing, normalizing and chunking source material | HTTP query handling or answer generation |
| `domain/` | Canonical business objects and validation rules | Database-specific query logic |
| `storage/` | Persistence, database sessions and repositories | Chunking or retrieval ranking |
| `indexing/` | Embedding generation and writing searchable representations | Source downloading |
| `retrieval/` | Candidate search, fusion, reranking and context selection | Calling source websites |
| `generation/` | Model invocation, prompt construction, citations and abstention | Choosing or silently inventing evidence |
| `evaluation/` | Reproducible quality measurements | Changing production retrieval behavior during a test |
| `observability/` | Logs, metrics and traces | Becoming part of the retrieval decision logic |
| `api/` | Request/response boundary and dependency wiring | Implementing the internal RAG algorithms |

## 3. Important data flow

### Ingestion flow

```text
Source configuration
       |
       v
Acquisition adapter
       |
       v
Original file + checksum + source metadata
       |
       v
Format-specific parser
       |
       v
Canonical Document
       |
       v
Structure-aware chunker
       |
       v
Canonical Chunk records
       |
       v
Database + lexical/vector indexes
```

### Query flow

```text
API request
    |
    v
Query validation
    |
    v
Query processing
    |
    +------> Lexical retrieval
    |
    +------> Dense retrieval
                 |
                 v
             RRF fusion
                 |
                 v
              Reranker
                 |
                 v
           Context assembly
                 |
                 v
          Grounded generation
                 |
                 v
      Citation validation + response
```

## 4. Canonical data models

Keep a clear distinction between a **source**, a **document**, and a **chunk**.

- **Source:** where material comes from (for example, a NIST publication catalog or the MITRE ATT&CK STIX repository).
- **Document:** one identifiable source item with its title, publisher, version, dates, URL and content.
- **Chunk:** a retrievable segment of a document, with a stable ID, text, location/offsets, metadata and a link to its parent document.

Recommended metadata fields:

### Source

- `source_id`
- `name`
- `provider`
- `source_type`
- `base_url`
- `license`
- `sync_policy`
- `last_checked_at`
- `last_successful_sync_at`

### Document

- `document_id`
- `source_id`
- `external_id`
- `title`
- `document_type`
- `canonical_url`
- `version`
- `published_at`
- `updated_at`
- `retrieved_at`
- `content_hash`
- `status`
- `metadata`

### Chunk

- `chunk_id`
- `document_id`
- `parent_chunk_id` (nullable)
- `text`
- `chunk_index`
- `start_offset`
- `end_offset`
- `section_path`
- `token_count`
- `metadata`

For structured security sources, preserve domain identifiers and relationships as typed metadata or relational records. Examples include ATT&CK technique IDs, NIST control IDs, CVE IDs, CWE IDs and OWASP requirement/test IDs.

## 5. Repository and data hygiene

Suggested `.gitignore` entries:

```gitignore
# Secrets and local configuration
.env
.env.*
!.env.example

# Python
__pycache__/
*.py[cod]
.venv/
.pytest_cache/
.mypy_cache/
.ruff_cache/

# Local corpus and generated artifacts
/data/raw/
/data/extracted/
/data/processed/
/data/indexes/
/data/manifests/ingestion_history.json

# Runtime output
logs/
*.log
```

Keep small synthetic fixtures and explicitly licensed test samples in `tests/fixtures/`. Do not commit large downloaded corpora, private documents, model weights, embeddings, or database volumes.

## 6. Build order

Do not implement the whole tree at once. Start with the smallest vertical slice:

1. `domain/`: define and test `Source`, `Document` and `Chunk`.
2. `ingestion/`: ingest one Markdown source end-to-end.
3. `storage/`: persist documents and chunks with stable IDs.
4. `indexing/`: add embeddings and lexical indexing.
5. `retrieval/`: implement lexical and dense search, then RRF.
6. `generation/`: add grounded answers and citations.
7. `evaluation/`: create a small golden question set before tuning.
8. `api/` and `observability/`: expose and instrument the working pipeline.

The first milestone is not a dashboard or a large corpus. It is one repeatable, tested ingestion-to-retrieval path with source provenance intact.
