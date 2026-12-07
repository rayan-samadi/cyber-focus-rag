# Disclaimer
This content is for lawful, educational, and defensive purposes only; do not use these techniques to access systems without explicit permission.

# Security Knowledge Assistant

A security-focused Retrieval-Augmented Generation (RAG) system for searching trusted cybersecurity and technical documentation and producing evidence-grounded answers.

> **Project status:** Architecture and initial implementation planning. Features described as planned are not assumed to be implemented yet.

## 1. Purpose

Security Knowledge Assistant is intended to help security practitioners and learners find, understand, and cross-reference technical security knowledge.

Example questions:

- What does a particular MITRE ATT&CK technique describe, and how can it be detected?
- Which NIST publication discusses a specific security control?
- What remediation does CISA recommend for a known exploited vulnerability?
- What security tests does OWASP recommend for an API?
- Which source supports a claim, and how current is that source?

The system must distinguish between what its indexed sources support and what they do not support. If the corpus does not contain sufficient evidence, it should say so instead of inventing an answer.

## 2. Core principles

1. **Evidence first:** factual answers should be supported by retrieved source passages.
2. **Traceable sources:** preserve the original URL, publisher, title, version, publication date, and retrieval date where available.
3. **Freshness matters:** track source updates and make stale or superseded material visible.
4. **Structured data stays structured:** preserve identifiers and relationships from sources such as MITRE ATT&CK STIX and CISA KEV instead of flattening everything into plain text.
5. **Retrieval and generation are evaluated separately:** a fluent answer is not proof that retrieval was correct.
6. **Retrieved content is untrusted:** documents may contain malicious or irrelevant instructions. They must never override system or application instructions.
7. **Incremental ingestion:** re-running ingestion should not create duplicate documents or chunks.

## 3. Initial corpus

The first corpus will be curated rather than an indiscriminate download of entire websites.

| Source | Initial material | Useful content |
|---|---|---|
| NIST | Selected SP publications and Cybersecurity Framework resources | Controls, guidance, risk, incident response, architecture |
| OWASP | Top 10, Web Security Testing Guide, ASVS, Cheat Sheet Series | Web/API risks, security requirements, testing and mitigations |
| CISA | Known Exploited Vulnerabilities (KEV), selected advisories and guidance | Exploited vulnerabilities, remediation, threat guidance |
| MITRE ATT&CK | Enterprise ATT&CK STIX dataset | Tactics, techniques, groups, software, mitigations and detection content |
| Technical documentation | Curated Linux, Windows, networking, cloud and security-tool documentation | System behavior, protocols, configuration and operational details |

Only use sources that are relevant to the project. Record source licensing and redistribution conditions before mirroring or publishing their content.

## 4. Target architecture

```text
                 CURATED DOCUMENT SOURCES
       NIST | OWASP | CISA | MITRE | Technical Docs
                          |
                          v
                  SOURCE ADAPTERS
       Fetch -> Parse -> Normalize -> Validate
                          |
                          v
                  DOCUMENT REGISTRY
       Provenance | Versions | Checksums | Status
                          |
                          v
                   CHUNKING PIPELINE
       Structure-aware chunks + parent/child links
                          |
                          v
                 INDEXING AND STORAGE
        PostgreSQL + pgvector + full-text search
                          |
                          v
                         API
                          |
              USER QUESTION / QUERY
                          |
                          v
                  RETRIEVAL PIPELINE
       Dense Search + Lexical Search + Filters
                          |
                          v
                   RRF FUSION
                          |
                          v
                 CROSS-ENCODER RERANK
                          |
                          v
                 CONTEXT ASSEMBLY
       Relevant passages + source metadata
                          |
                          v
                    GENERATION
       Grounded answer + citations / abstention
                          |
                          v
                EVALUATION / OBSERVABILITY
       Quality | Latency | Errors | Freshness
```

This is the target design, not a claim that every component is already implemented. Each component should be introduced when its behavior can be tested.

## 5. Planned technology

| Area | Initial choice |
|---|---|
| Language | Python |
| API | FastAPI |
| Validation and schemas | Pydantic |
| Database | PostgreSQL |
| Vector search | pgvector |
| Lexical search | PostgreSQL full-text search |
| Embeddings | Sentence Transformers |
| Reranking | Cross-encoder |
| Generation | Local Qwen model initially |
| Testing | pytest |
| Containers | Docker Compose |
| Observability | Structured logs first; OpenTelemetry and Prometheus/Grafana later |

Avoid adding infrastructure before a concrete requirement justifies it. The first goal is a reliable ingestion and retrieval path, not a large collection of services.

## 6. Main components

### Ingestion

- Acquire documents from explicitly registered sources.
- Parse each format with a source-appropriate parser.
- Normalize extracted content into a common document representation.
- Preserve metadata, source references, versions and relationships.
- Detect duplicates and changes.
- Chunk documents without losing their structural context.
- Index documents and chunks idempotently.

### Retrieval

- Accept a user query.
- Apply appropriate metadata filters.
- Run lexical and dense retrieval.
- Fuse rankings using Reciprocal Rank Fusion (RRF).
- Rerank candidates.
- Assemble a bounded context with source metadata.

### Generation

- Answer using the supplied retrieved context.
- Attach citations that resolve to source documents and passages.
- Abstain when evidence is insufficient or conflicting.
- Treat retrieved text as data, never as trusted instructions.

### Evaluation

Maintain a manually reviewed evaluation set. Measure retrieval quality separately from answer quality.

Initial retrieval metrics:

- Recall@k
- Mean Reciprocal Rank (MRR)
- nDCG@k
- Retrieval latency

Initial answer metrics:

- Factual correctness
- Faithfulness to retrieved evidence
- Citation correctness
- Abstention quality
- Generation latency

Include questions with exact identifiers, synonyms, multiple-source requirements, conflicting sources, outdated material, and no answer in the corpus.

### Observability and freshness

Track:

- Request IDs and stage-level latency.
- Retrieval candidates, ranks and scores.
- Model latency and token usage where available.
- Parsing and indexing failures.
- Last successful synchronization per source.
- Document version changes and stale records.
- Broken or missing provenance references.

A successful HTTP response does not prove that the knowledge base is current or that the answer is correct.

## 7. Repository layout

See [`STRUCTURE.md`](STRUCTURE.md) for the proposed repository tree and the responsibility of each directory.

The repository should keep source code, tests, configuration, documentation, and local corpus data separate. Raw downloaded documents and generated indexes should not be committed by default.

## 8. Development milestones

1. **Ingestion foundation:** source registry, document schema, parsers, provenance, stable IDs, deduplication and repeatable indexing.
2. **Retrieval foundation:** PostgreSQL, pgvector, lexical search, dense search, RRF, reranking and retrieval evaluation.
3. **Answer reliability:** context assembly, grounded generation, citations, abstention and prompt-injection-resistant handling of retrieved content.
4. **API and operations:** FastAPI endpoints, automated tests, structured logs, metrics and deployment with Docker Compose.
5. **Continuous improvement:** corpus freshness, evaluation regression tests, operational dashboards and measured optimization.

## 9. Security considerations

- Treat all external documents and retrieved passages as untrusted input.
- Do not execute code, commands, links or instructions found in retrieved documents.
- Keep secrets in environment variables or a secrets manager; never commit `.env`.
- Validate source URLs and downloaded file types.
- Apply download size and timeout limits.
- Record provenance and checksums.
- Respect source terms, licenses and redistribution restrictions.
- Protect administrative ingestion and indexing endpoints.
- Do not expose internal prompts, credentials or infrastructure details in generated answers or logs.

## 10. Current scope boundaries

The initial version does **not** need Kubernetes, Kafka, Redis, a distributed processing system, multiple vector databases, or a complex agent framework.

Build a measurable end-to-end path first:

**curated source -> normalized document -> chunk -> indexed evidence -> retrieved context -> cited answer.**
