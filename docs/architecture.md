# Codelesson Architecture

Codelesson converts a local directory or GitHub repository into a structured, beginner-friendly Markdown tutorial using a six-stage pipeline.

## Pipeline Overview

```mermaid
flowchart TD
    A[FetchRepoStage] --> B[IdentifyAbstractionsStage]
    B --> C[AnalyzeRelationshipsStage]
    C --> D[OrderChaptersStage]
    D --> E[WriteChaptersStage]
    E --> F[CombineTutorialStage]
```

## Stage Responsibilities

1. **FetchRepoStage**: Collects matching source files via GitHub API, SSH clone, or local crawl.
2. **IdentifyAbstractionsStage**: Extracts 5-10 core concepts and maps each to relevant file indices.
3. **AnalyzeRelationshipsStage**: Produces a project summary and directed interaction labels.
4. **OrderChaptersStage**: Determines the pedagogical sequence for explaining abstractions.
5. **WriteChaptersStage (`BatchStage`)**: Generates beginner-friendly Markdown chapters sequentially.
6. **CombineTutorialStage**: Builds the Mermaid overview diagram, `index.md`, and chapter files.

## Shared Context Keys

- Inputs: `repo_url`, `local_dir`, `project_name`, `github_token`, `output_dir`, `include_patterns`, `exclude_patterns`, `max_file_size`, `language`, `use_cache`, `max_abstraction_num`
- Outputs: `files`, `abstractions`, `relationships`, `chapter_order`, `chapters`, `final_output_dir`
