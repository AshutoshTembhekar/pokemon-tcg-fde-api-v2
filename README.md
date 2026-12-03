# Pokémon TCG Market & Combat Intelligence API (v2.0)

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)](https://fastapi.tiangolo.com/)
[![Pydantic](https://img.shields.io/badge/Pydantic-v2-e92063.svg)](https://docs.pydantic.dev/)
[![Storage](https://img.shields.io/badge/Storage-Apache%20Parquet-orange.svg)](https://parquet.apache.org/)
[![CI](https://github.com/AshutoshTembhekar/pokemon-tcg-fde-api-v2/actions/workflows/ci.yaml/badge.svg)](https://github.com/AshutoshTembhekar/pokemon-tcg-fde-api-v2/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

🌐 **[Launch Live Market & Combat Analytics Explorer](https://ashutoshtembhekar.github.io/pokemon-tcg-fde-api-v2/)**

A **Forward-Deployed Data Engineering (FDE)** microservice built with **FastAPI**, **Pydantic v2**, and **Apache Parquet** that transforms raw Pokémon Trading Card Game (TCG) expansion data into dual-domain **secondary-market valuation** and **competitive combat efficiency** intelligence.

---

## System Architecture

```mermaid
flowchart LR
    A["🌐 TCGdex REST API\n(api.tcgdex.net/v2/en)"] -->|Async HTTPX + Concurrency Guard| B["⚙️ Ingestion Connector\n(src/connector.py)"]
    B -->|Offline Fallback Cache| C["📄 Raw JSON Snapshots\n(data/raw/*.json)"]
    B -->|Raw Card + Pricing Payloads| D["🛡️ Pydantic v2 Domain Validator\n& Quarantine Gate\n(src/validator.py)"]
    D -->|Pricing Normalization\n& Combat Ratios| E["📦 Apache Parquet Store\n(data/processed/*.parquet)"]
    D -->|Corrupt HP, Pricing,\nor Typing| F["🚨 Quarantine Audit Log\n(quarantine_log.json)"]
    E -->|Sub-250ms Columnar Queries| G["🚀 FastAPI Analytics Layer\n(X-API-Key Protected)\n(src/api.py)"]
    F -->|Audit Inspection| G
    G -->|JSON Intelligence| H["🧪 Postman Suite &\nClient Apps"]
```

---

## What Changed from v1.0 to v2.0

| Dimension | v1.0 Baseline (`pokemon-tcg-fde-api`) | v2.0 Market & Combat Intelligence (`pokemon-tcg-fde-api-v2`) |
| :--- | :--- | :--- |
| **Target Era** | Classic Wizards of the Coast (`base1`) | Modern Scarlet & Violet expansions (`sv03` Obsidian Flames) |
| **Financial Layer** | None | Extracts USD/EUR market prices (`TCGplayer` holofoil/normal + `Cardmarket` fallback) & `price_per_hp_usd` |
| **Combat Analytics** | Basic `damage_per_hp_ratio` | Extracts energy cost arrays, primary attack names, and `damage_per_energy_ratio` |
| **Card Taxonomy** | Basic category & rarity | Automated `mechanic_tier` detection (`ex`, `VMAX`, `VSTAR`, `GX`, `Standard`) |
| **Serving Endpoints** | `/v1/cards`, `/analytics`, `/quarantine` | Adds `/v1/sets/{set_id}/market-leaders` and `/v1/sets/{set_id}/combat-leaders` |

---

## Repository Structure

| Path | Layer | Description |
| :--- | :--- | :--- |
| `.github/workflows/ci.yaml` | **CI/CD** | Automated Ruff static analysis and Pytest execution on every push and pull request |
| `docs/index.html` | **Live Demo** | Interactive GitHub Pages explorer for Obsidian Flames (`sv03`) valuation & rulebox queries |
| `src/connector.py` | **Ingestion** | Asynchronous TCGdex REST client with semaphore concurrency limiting and raw JSON fallback |
| `src/validator.py` | **Quality** | Pydantic v2 pricing normalizer, combat ratio engine, rulebox classifier, and quarantine gate |
| `src/api.py` | **Serving** | FastAPI REST service with `X-API-Key` security and columnar Parquet leaderboards |
| `tests/` | **Testing** | Automated unit & integration suite (`test_api.py` + `test_serving_routes.py`) |
| `postman/` | **API Suite** | Portable Postman v2.1 collection (`Pokemon_TCG_FDE_v2.postman_collection.json`) & environment |
| `Dockerfile` & `docker-compose.yml` | **Container** | One-command containerized deployment with persistent `./data` volume mount |
| `data/raw/` | **Bronze Layer** | Raw upstream JSON snapshots (`{set_id}.json`) |
| `data/processed/` | **Silver/Gold Layer** | Clean columnar Apache Parquet files (`{set_id}.parquet`) and `quarantine_log.json` |

---

## API Reference

All `/v1/*` endpoints require the header: `X-API-Key: fde-tcg-dev-key-2026` (configurable via `FDE_API_KEY`).

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Public | Liveness and service version check (`v2.0.0`) |
| `POST` | `/v1/sync/set/{set_id}?limit=40` | Required | Ingests expansion cards, normalizes pricing & combat metrics, and writes `{set_id}.parquet` |
| `GET` | `/v1/cards` | Required | Filters Parquet store by `set_id`, `primary_type`, `mechanic_tier`, `min_hp`, and `min_price_usd` |
| `GET` | `/v1/sets/{set_id}/analytics` | Required | Aggregates rarity counts, mean HP, and average USD valuation by elemental type and rulebox tier |
| `GET` | `/v1/sets/{set_id}/market-leaders` | Required | Ranks top cards by secondary-market USD valuation and `price_per_hp_usd` |
| `GET` | `/v1/sets/{set_id}/combat-leaders` | Required | Ranks top attackers by raw damage ceiling and `damage_per_energy_ratio` |
| `GET` | `/v1/quarantine` | Required | Returns rejected card payloads alongside exact Pydantic validation failure reasons |

---

## Live Benchmark Results — Scarlet & Violet: Obsidian Flames (`sv03`)

Syncing `sv03` (`POST /v1/sync/set/sv03?limit=150`) produces real secondary-market and competitive metrics:

```json
{
  "set_id": "sv03",
  "market_leaders": [
    {
      "card_id": "sv03-125",
      "name": "Charizard ex",
      "rarity": "Double rare",
      "mechanic_tier": "ex",
      "hp": 330,
      "market_price_usd": 5.22,
      "price_source": "tcgplayer:holofoil",
      "price_per_hp_usd": 0.0158
    }
  ],
  "combat_leaders": [
    {
      "card_id": "sv03-124",
      "name": "Koraidon ex",
      "primary_attack_name": "Gaia Press",
      "max_attack_damage": 230,
      "primary_attack_energy_cost": 3,
      "damage_per_energy_ratio": 76.67
    }
  ]
}
```

---

## Getting Started

### Option A — One-Command Docker Compose (Recommended)
```bash
git clone [https://github.com/AshutoshTembhekar/pokemon-tcg-fde-api-v2.git](https://github.com/AshutoshTembhekar/pokemon-tcg-fde-api-v2.git)
cd pokemon-tcg-fde-api-v2
docker compose up --build
```

### Option B — Local Setup & Execution
```bash
# 1. Install dependencies
py -m pip install -r requirements.txt

# 2. Run static linter and automated test suite
py -m ruff check src/ tests/
py -m pytest tests/ -v

# 3. Launch the FastAPI v2.0 server (Swagger UI at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs))
py -m uvicorn src.api:app --reload --port 8000
```

---

## License
Released under the [MIT License](LICENSE).

## Author
**Ashutosh Tembhekar**  
Data & Analytics Professional  
[GitHub](https://github.com/AshutoshTembhekar) | [LinkedIn](https://www.linkedin.com/in/ashutoshtembhekar/)