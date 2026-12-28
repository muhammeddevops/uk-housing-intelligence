# UK Housing Intelligence

An end-to-end data engineering project for analysing the UK housing market using official house price, private rental and earnings statistics.

The project integrates data from the UK House Price Index (HPI), the ONS Price Index of Private Rents (PIPR) and the Annual Survey of Hours and Earnings (ASHE). It aims to create a reliable, structured data platform that can support analysis of house prices, rental markets and housing affordability across the UK.

## Architecture

```mermaid
flowchart TD
    A["Official data sources<br/>UK HPI · ONS PIPR · ONS ASHE"]
    B["Python ingestion"]
    C["Bronze<br/>Original Excel files"]
    D["Python transformation<br/>Cleaning · Standardisation · Validation"]
    E["Silver<br/>HPI · PIPR · ASHE<br/>Parquet"]
    F["Gold<br/>Housing market dataset<br/>Parquet"]
    G["Future analytical use<br/>PostgreSQL · dbt · Power BI"]

    A --> B --> C --> D --> E
    E --> F
    F --> G
```

## Project objectives

- Ingest housing and economic data from official UK statistical sources.
- Preserve original source files for traceability.
- Clean, standardise and validate datasets.
- Harmonise geographical identifiers to support reliable joins.
- Combine related datasets into analytical-ready outputs.
- Build a foundation for future housing affordability analysis.

## Data architecture

The project follows a Medallion Architecture, separating data processing into three layers.

### Bronze – Raw data

Stores original source files in their ingested form.

- Retains the original Excel workbooks.
- Organises files by data source.
- Provides a record of the source data used in the pipeline.

### Silver – Cleaned and standardised data

Transforms raw source files into structured datasets.

- Extracts relevant data from Excel workbooks.
- Standardises column names and geographical identifiers.
- Handles unavailable and unreliable observations.
- Preserves source observation statuses.
- Validates data quality before storage.
- Stores transformed datasets in Parquet format.

### Gold – Analytical datasets

Combines related Silver datasets into analytical-ready outputs.

The current Gold dataset combines UK HPI and PIPR data using geographical area codes and reference dates.

It includes:

- House price indices.
- Rental price indices.
- Rental prices.
- Monthly rental changes.
- Annual rental changes.
- Observation status fields.

The resulting dataset provides a consistent monthly view of house prices and private rents across 15 geographical areas.

## Data sources

| Dataset                                    | Source                         | Purpose                                             | Link                                                                                                                                                      |
| ------------------------------------------ | ------------------------------ | --------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| UK House Price Index (HPI)                 | HM Land Registry               | Tracks changes in residential property prices.      | [View Dataset](https://www.gov.uk/government/collections/uk-house-price-index-reports)                                                                    |
| Price Index of Private Rents (PIPR)        | Office for National Statistics | Measures changes in private rental prices.          | [View Dataset](https://www.ons.gov.uk/economy/inflationandpriceindices/datasets/priceindexofprivaterentsukmonthlypricestatistics)                         |
| Annual Survey of Hours and Earnings (ASHE) | Office for National Statistics | Provides earnings estimates for geographical areas. | [View Dataset](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/earningsandworkinghours/datasets/placeofresidencebylocalauthorityashetable8) |

ASHE data currently sits in the Silver layer and provides weekly gross earnings estimates. It will support future affordability analysis.

## Technology stack

| Technology | Purpose                                  |
| ---------- | ---------------------------------------- |
| Python     | Pipeline development and data processing |
| Pandas     | Data extraction and transformation       |
| Parquet    | Columnar data storage                    |
| Pytest     | Automated testing                        |
| pytest-cov | Test coverage                            |
| Ruff       | Linting and code quality                 |
| Git        | Version control                          |

## Project structure

```text
uk-housing-intelligence/
│
├── data/
│   ├── bronze/
│   ├── silver/
│   └── gold/
│
├── src/
│   └── housing/
│       ├── ingestion/
│       ├── transformation/
│       ├── validation/
│       ├── storage/
│       ├── gold/
│       ├── config.py
│       └── pipeline.py
│
├── tests/
│
├── .env
├── .gitignore
├── pyproject.toml
└── README.md
```

## Data quality and validation

Data quality checks are integrated into the processing pipelines.

Current checks include:

- Required column validation.
- Missing geographical identifier checks.
- Duplicate geography and reference date detection.
- Validation of observation statuses.
- Validation of numerical values.
- Preservation of unavailable observations rather than treating them as valid zero values.

Geographical area codes are used as the primary identifiers when combining datasets, avoiding reliance on potentially inconsistent geographical names.

## Current progress

- [x] UK HPI ingestion and Silver transformation.
- [x] PIPR ingestion and Silver transformation.
- [x] ASHE ingestion and Silver transformation.
- [x] Geographical standardisation across datasets.
- [x] Dataset-specific validation.
- [x] Gold housing market transformation.
- [x] Gold dataset validation.
- [x] Gold pipeline integration.
- [x] Automated tests for ingestion, transformation, validation and pipeline execution.

## Future development

Planned improvements include:

- Integrating PostgreSQL as a structured data warehouse.
- Introducing dbt for analytical transformations.
- Orchestrating pipelines with Apache Airflow.
- Deploying data storage and processing infrastructure using Microsoft Azure.
- Expanding Gold datasets to incorporate earnings and housing affordability metrics.
- Building analytical dashboards to explore UK housing market trends.

---

_This project is under active development._
