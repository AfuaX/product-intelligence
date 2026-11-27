# Product Intelligence

A local product analytics platform for investigating engagement, content discovery, retention and conversion from behavioral event data. It combines reproducible synthetic experiments with descriptive analysis of public recommendation and e-commerce datasets.

## Architecture

```mermaid
flowchart LR
    A[Airflow daily DAG] --> B[Synthetic event generator]
    B --> C[(PostgreSQL)]
    C --> D[dbt models and tests]
    D --> E[Streamlit dashboard]
    C --> F[Read-only SQL workbench]
    G[MIND / RetailRocket files] --> H[pandas adapters]
    H --> E
    E --> I[Python chart interpretations]
```

Docker Compose runs PostgreSQL, the ingestion service, Streamlit and Airflow. Airflow uses PostgreSQL metadata and LocalExecutor. Public datasets are loaded separately in the dashboard, not through the warehouse pipeline.

## Dashboard

Actual screenshots from the local version 2.4 installation.

![Engagement overview](screenshots/overview.png)
![Category engagement](screenshots/discovery.png)
![RetailRocket event distribution](screenshots/retailrocket.png)
![Simulated experiment](screenshots/experiments.png)
![Airflow execution summary](screenshots/airflow.png)

Additional evidence: [retention](screenshots/retention.png), [anomaly detection](screenshots/anomaly.png), [validation log](screenshots/validation.png).

## Data and metrics

| Dataset | Scope |
|---|---|
| Synthetic experiments | 100,000 seeded impression events with simulated assignments and saves |
| Microsoft MIND | News recommendation impressions and clicks |
| RetailRocket | E-commerce views, add-to-cart events and transactions |

See [data sources](DATA_SOURCES.md) for provenance and restrictions.

| Metric | Definition |
|---|---|
| CTR | Clicked impressions / impressions |
| Save rate | Saved impressions / impressions (synthetic only) |
| D7 retention | Exact day-seven returns / eligible first-observed cohort |
| Purchase conversion | Purchasing visitors / observed visitors (RetailRocket) |
| Experiment lift | Difference in mean user CTR between simulated groups |

## Observed findings

- A local MIND run (November 9–14, 2019) displayed 5,843,444 impressions, 50,000 distinct users and 236,344 clicks: approximately 4.04% CTR. This is descriptive, not evidence of recommendation quality or causal impact.
- Six observed days were insufficient for the anomaly detector's minimum seven prior observations. No valid threshold-based conclusion could be drawn.
- Music had the highest observed MIND category CTR (5.94%, 269,008 impressions); kids had the lowest (1.85%, 162 impressions). Unequal sample sizes and audience mix limit comparisons.
- RetailRocket (May 3–September 18, 2015) displayed 2,756,101 events from 1,407,580 visitors: 2,664,312 views, 69,332 add-to-cart events and 22,457 transaction events. These are event counts, not ordered journeys or unique purchasers.
- Synthetic data: 12,966 clicks across 100,000 impressions (12.97% CTR); zero of 53 evaluable days crossed the anomaly thresholds. This does not establish absence of anomalies.
- Three local Airflow runs completed all three stages successfully; observed mean run duration was eight seconds. The latest validation log reported 2.07 seconds. These timings describe the synthetic pipeline only.

## Engineering decisions and limitations

- PostgreSQL JSONB and dbt support reproducible SQL analysis and data validation; local pandas adapters simplify public dataset ingestion at the cost of a unified warehouse.
- Deterministic Python summaries interpret filtered chart data without requiring an LLM. Optional external AI providers receive aggregate metrics on explicit request.
- K-means segments sampled users using standardized activity features; clusters are descriptive. Retention starts at first observed activity, not necessarily signup.
- Public datasets have no randomized experiment assignments. RetailRocket visitor overlap is not an ordered funnel. Synthetic experiment results are not real business outcomes.
- Local development only; not production security or scale validated. Full independent metric audit and failure-recovery verification are not documented here.

## Testing

Version 2.4 build verification recorded 11 passing Python tests covering statistical calculations and contextual insights, plus Python syntax checks. Local 2.4 screenshots confirm rendering across all three datasets and three successful Airflow runs. They do not establish full integration coverage or independent metric correctness. Dark-mode chart contrast and animation-frame-specific explanations remain limitations.

## Run locally

Prerequisite: Docker Desktop running with Docker Compose.

```sh
docker compose up --build -d
docker compose ps
```

Open [dashboard](http://localhost:8501) or [Airflow](http://localhost:8080). Airflow username: `admin`. Retrieve the generated password:

```sh
docker compose exec airflow cat /opt/airflow/standalone_admin_password.txt
```

Start with synthetic data. Use Data Hub to download MIND after reviewing its terms, or supply RetailRocket `events.csv`. Files are stored in `datasets/`; MIND may require substantial RAM. Optional AI: copy `.env.example` to `.env` and configure a provider key. Never commit `.env` or downloaded datasets.

Run tests in a Python development environment:

```sh
pip install -r requirements.txt pytest
python -m pytest -q
```

Troubleshoot with `docker compose logs ingest`. Stop with `docker compose down` (omit `-v` to preserve volumes).
