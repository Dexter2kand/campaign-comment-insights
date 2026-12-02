# Campaign Comment Insights

An AI-powered platform for analysing pharmaceutical social media comments, identifying potential adverse reactions, and generating actionable campaign insights.

Developed as a technical case study for the WEFRA LIFE Innovation Hub.

## 1. Project Overview

The platform transforms pharmaceutical campaign data into structured, actionable insights through an automated and repeatable data processing pipeline.

### Key Features

- CSV data ingestion and cleaning
- Relational SQLite database
- Incremental data processing
- Duplicate detection using unique IDs and content hashes
- Local LLM-based comment classification
- Sentiment analysis
- Safety-oriented adverse reaction screening
- openFDA API integration
- Interactive analytics dashboard
- Human review of potentially relevant safety comments
- Automated CSV reporting
- Workflow automation using FastAPI and n8n

## 2. Technology Stack

| Component               | Technology           |
| ----------------------- | -------------------- |
| Programming Language    | Python               |
| Data Processing         | Pandas               |
| Database                | SQLite               |
| Artificial Intelligence | Ollama / Qwen 2.5 3B |
| External Data Source    | openFDA API          |
| Dashboard               | Streamlit            |
| Visualisation           | Plotly               |
| REST API                | FastAPI              |
| Automation              | n8n                  |
| Version Control         | Git / GitHub         |

## 3. System Architecture

```mermaid
flowchart TD
    A[CSV Delivery] --> B[Data Cleaning]
    B --> C[SQLite Database]
    C --> D[Incremental AI Analysis]
    D --> E[Local LLM]
    E --> F[Safety Screening]
    F --> C
    G[openFDA API] --> C
    C --> H[Streamlit Dashboard]
    C --> I[CSV Export]
    J[n8n Scheduler] --> K[FastAPI]
    K --> A
```

## 4. Database Design

The database uses relational tables, primary keys and foreign keys to maintain structured relationships between pharmaceutical products, campaigns, posts and comments.

```mermaid
erDiagram
    PRODUCTS ||--o{ CAMPAIGNS : contains
    CAMPAIGNS ||--o{ POSTS : contains
    POSTS o|--o{ COMMENTS : receives
    COMMENTS ||--o| CLASSIFICATIONS : has

    PRODUCTS {
        string product_id PK
        string name
        string active_ingredient
    }

    CAMPAIGNS {
        string campaign_id PK
        string product_id FK
        string name
    }

    POSTS {
        string post_id PK
        string campaign_id FK
    }

    COMMENTS {
        string comment_id PK
        string post_id FK
        string text
        string edited_at
        string content_hash
    }

    CLASSIFICATIONS {
        string comment_id PK
        string topic
        string sentiment
        boolean side_effect_flag
        string reason
        string content_hash
        string classified_at
        string detected_reactions
    }

    FDA_REACTIONS {
        string active_ingredient PK
        string reaction PK
        integer report_count
        string fetched_at
    }
```

FDA reaction records are logically associated with products through their active ingredients.

## 5. Installation

### Prerequisites

- Python 3
- Git
- Ollama
- Internet connection for openFDA requests

### Clone the repository

```bash
git clone https://github.com/Dexter2kand/campaign-comment-insights.git
cd campaign-comment-insights
```

### Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Download the local AI model

```bash
ollama pull qwen2.5:3b
```

Ensure that the Ollama service is running before starting the pipeline.

## 6. Running the Pipeline

Process the first delivery:

```bash
python main.py --delivery tests/fixtures/delivery_1
```

Process the second delivery:

```bash
python main.py --delivery tests/fixtures/delivery_2
```

Each execution performs four stages:

1. Data cleaning and database import.
2. Incremental AI classification.
3. FDA data enrichment.
4. CSV report generation.

The database is initialised automatically.

## 7. Data Cleaning

The following data quality issues are handled:

| Issue                           | Handling Strategy                            |
| ------------------------------- | -------------------------------------------- |
| Exact duplicate rows            | Remove duplicate records                     |
| Leading and trailing whitespace | Strip whitespace                             |
| Missing required columns        | Reject invalid delivery                      |
| Previously imported comments    | Avoid duplicate insertion                    |
| Modified comment text           | Update and reclassify                        |
| Missing post references         | Preserve comments with a null post reference |

### Handling Orphan Comments

Comments referencing non-existent posts are preserved rather than deleted.

Their invalid post references are replaced with null values to maintain database integrity.

This decision prioritises patient safety. An orphan comment may still contain information about a potential adverse reaction and should remain available for AI classification and human review.

The original invalid post reference is not currently retained in the database. Preserving it for future relationship recovery is a planned improvement.

## 8. Incremental Processing

Each comment is identified by its unique comment ID.

A SHA-256 content hash is generated from the comment text.

- New comments are inserted and classified.
- Modified comments are updated and reclassified.
- Unchanged comments are not classified again.

This reduces unnecessary LLM requests and prevents duplicate comment records.

## 9. AI Classification

The local LLM analyses German and English comments.

### Supported Topics

- effect
- side_effect
- price_availability
- usage_question
- spam
- other

### Sentiment Categories

- positive
- neutral
- negative

Each classification includes a side-effect flag and a short explanation.

### Safety Screening

The system combines LLM classification with additional keyword-based safety screening.

Potential adverse reactions are prioritised, including ambiguous symptoms and comments containing both positive feedback and possible side effects.

The objective is to minimise missed potential adverse reactions, accepting additional false positives for human review.

This prototype does not guarantee complete detection and is not a validated pharmacovigilance system.

## 10. FDA Integration

The platform retrieves adverse event report counts from the public openFDA API:

[https://api.fda.gov/drug/event.json](https://api.fda.gov/drug/event.json)

The most frequently reported reactions for each active ingredient are stored in the database.

Detected reactions in campaign comments can be compared against the cached FDA reaction data.

FDA report counts do not establish causality or the actual frequency of adverse reactions. A missing match does not establish that a reaction has never been reported.

## 11. Analytics Dashboard

Start the dashboard:

```bash
streamlit run dashboard.py
```

Open:

[http://localhost:8501](http://localhost:8501)

Dashboard sections:

- Overview
- Campaign Analysis
- FDA Intelligence
- Reaction Matching
- Human Review

The dashboard provides campaign sentiment analysis, product-level safety insights and access to flagged comments requiring human review.

## 12. CSV Export

The pipeline automatically generates:

`output/classified_comments.csv`

The output contains the five required columns:

```csv
comment_id,topic,sentiment,side_effect_flag,reason
```

The export can also be generated independently:

```bash
python export_results.py
```

Only classifications matching the current comment content hash are exported.

## 13. Workflow Automation

An optional FastAPI and n8n integration supports automated delivery processing.

Start FastAPI:

```bash
uvicorn api:app --host 127.0.0.1 --port 8000
```

API documentation:

[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

Start n8n:

```bash
npx n8n
```

Import the workflow from:

`automation/workflow.json`

The workflow supports:

- Manual execution
- Hourly scheduling
- Automatic processing of complete delivery folders
- Success reporting
- No-new-data reporting
- Pipeline error reporting
- Connection error reporting

Successfully processed deliveries are moved to the `processed/` directory. Failed deliveries are moved to the `failed/` directory.

The exported workflow must be activated locally to enable scheduled execution.

## 14. Development Testing

The current implementation has been tested using synthetic development fixtures.

| Test Scenario                     | Result |
| --------------------------------- | ------ |
| Initial data import               | Passed |
| Duplicate removal                 | Passed |
| Orphan comment preservation       | Passed |
| New delivery processing           | Passed |
| Modified comment reclassification | Passed |
| Unchanged comment detection       | Passed |
| FDA data retrieval                | Passed |
| CSV export                        | Passed |
| Invalid CSV error handling        | Passed |
| API connection error handling     | Passed |

The current synthetic dataset contains 12 unique comments, including seven flagged for human review.

The original assessment dataset has not yet been received. Therefore, full dataset validation and independent classification accuracy evaluation remain pending.

## 15. Data Privacy

Comment classification is performed using a locally hosted LLM.

The openFDA integration sends active ingredient search terms rather than individual social media comments.

Local databases, generated reports and automation delivery directories are excluded from version control.

Production deployment would require additional privacy controls, secure logging, authentication and appropriate data retention policies.

## 16. Future Improvements

- Validation against the original assessment dataset
- Independent evaluation using labelled comments
- Automated unit and integration tests
- Improved multilingual reaction extraction
- Improved handling of negation and ambiguous symptoms
- FDA caching and retry mechanisms
- Preservation of original orphan references
- Timestamp-aware update handling
- Authentication and role-based access control
- Improved logging and monitoring
- Production deployment and scalability testing

## 17. AI Usage

AI-assisted development decisions, observed AI errors and corrective actions are documented in `AI_LOG.md`.

## Project Status

Functional prototype with synthetic-data validation.

Original assessment data and final evaluation pending.
