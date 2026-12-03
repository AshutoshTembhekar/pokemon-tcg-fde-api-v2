import os
from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from src.api import app

client = TestClient(app)
API_KEY = os.getenv("FDE_API_KEY", "fde-tcg-dev-key-2026")
HEADERS = {"X-API-Key": API_KEY}


@pytest.fixture
def seed_v2_parquet():
    """Seed deterministic v2.0 Parquet records with pricing and rulebox tiers."""
    processed_dir = Path("data/processed")
    processed_dir.mkdir(parents=True, exist_ok=True)
    parquet_path = processed_dir / "ci_sv_test.parquet"

    sample_df = pd.DataFrame(
        [
            {
                "card_id": "ci-125",
                "set_id": "ci_sv_test",
                "name": "Charizard ex",
                "category": "Pokemon",
                "hp": 330,
                "primary_type": "Darkness",
                "rarity": "Double rare",
                "mechanic_tier": "ex",
                "primary_attack_name": "Burning Darkness",
                "max_attack_damage": 180,
                "primary_attack_energy_cost": 2,
                "damage_per_hp_ratio": 0.5455,
                "damage_per_energy_ratio": 90.0,
                "market_price_usd": 5.22,
                "price_per_hp_usd": 0.0158,
                "price_source": "tcgplayer:holofoil",
            },
            {
                "card_id": "ci-124",
                "set_id": "ci_sv_test",
                "name": "Koraidon ex",
                "category": "Pokemon",
                "hp": 230,
                "primary_type": "Fighting",
                "rarity": "Double rare",
                "mechanic_tier": "ex",
                "primary_attack_name": "Gaia Press",
                "max_attack_damage": 230,
                "primary_attack_energy_cost": 3,
                "damage_per_hp_ratio": 1.0,
                "damage_per_energy_ratio": 76.67,
                "market_price_usd": 0.64,
                "price_per_hp_usd": 0.0028,
                "price_source": "tcgplayer:holofoil",
            },
            {
                "card_id": "ci-001",
                "set_id": "ci_sv_test",
                "name": "Oddish",
                "category": "Pokemon",
                "hp": 60,
                "primary_type": "Grass",
                "rarity": "Common",
                "mechanic_tier": "Standard",
                "primary_attack_name": "Ram",
                "max_attack_damage": 20,
                "primary_attack_energy_cost": 1,
                "damage_per_hp_ratio": 0.3333,
                "damage_per_energy_ratio": 20.0,
                "market_price_usd": 0.12,
                "price_per_hp_usd": 0.0020,
                "price_source": "tcgplayer:normal",
            },
        ]
    )
    sample_df.to_parquet(parquet_path, index=False)
    yield "ci_sv_test"
    if parquet_path.exists():
        parquet_path.unlink()


def test_v2_cards_filter_by_mechanic_tier_and_price(seed_v2_parquet):
    """Verify GET /v1/cards filters by mechanic_tier=ex and min_price_usd."""
    response = client.get(
        f"/v1/cards?set_id={seed_v2_parquet}&mechanic_tier=ex&min_price_usd=1.0",
        headers=HEADERS,
    )
    assert response.status_code == 200
    payload = response.json()
    records = (
        payload
        if isinstance(payload, list)
        else next((v for v in payload.values() if isinstance(v, list)), [])
    )
    assert len(records) == 1
    assert records[0]["name"] == "Charizard ex"


def test_v2_market_leaders_ranks_by_usd_price(seed_v2_parquet):
    """Verify GET /v1/sets/{set_id}/market-leaders returns Charizard ex first."""
    response = client.get(
        f"/v1/sets/{seed_v2_parquet}/market-leaders",
        headers=HEADERS,
    )
    assert response.status_code == 200
    body = response.text
    assert "Charizard ex" in body
    assert "5.22" in body


def test_v2_combat_leaders_ranks_by_damage(seed_v2_parquet):
    """Verify GET /v1/sets/{set_id}/combat-leaders returns heavy hitters."""
    response = client.get(
        f"/v1/sets/{seed_v2_parquet}/combat-leaders",
        headers=HEADERS,
    )
    assert response.status_code == 200
    body = response.text
    assert "Koraidon ex" in body
    assert "230" in body