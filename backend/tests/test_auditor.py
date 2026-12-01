"""Automated sanity tests verifying EN & KN deterministic mutation detection."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.extractor import extract_fields  # noqa: E402
from app.main import app  # noqa: E402
from app.seed_data import seed_database  # noqa: E402


@pytest.fixture(scope="module")
def client(tmp_path_factory: pytest.TempPathFactory):
    db_file = tmp_path_factory.mktemp("fg_test_db") / "test_forwardgraph.db"
    os.environ["FORWARDGRAPH_DB_PATH"] = str(db_file)
    # Rebind settings.db_path for isolated test DB
    from app import config

    object.__setattr__(config.settings, "db_path", db_file)
    seed_database(force_reset=True)
    with TestClient(app) as test_client:
        yield test_client


def test_deterministic_extractor_english_and_kannada():
    kn_text = (
        "ಕರ್ನಾಟಕ ಸರ್ಕಾರದ ಸಮಾಜ ಕಲ್ಯಾಣ ಇಲಾಖೆ ವಿದ್ಯಾರ್ಥಿವೇತನ ರೂ. ೧೨,೫೦೦. "
        "ಕೊನೆಯ ದಿನಾಂಕ 10 ಡಿಸೆಂಬರ್ 2026. ಲಿಂಕ್: https://karnataka-scholarship-free.in"
    )
    fields = extract_fields(kn_text)
    assert fields["language"] in ("KN", "MIXED")
    assert fields["amount_inr"] == 12500
    assert fields["deadline_iso"] == "2026-12-10"
    assert fields["official_domain"] == "karnataka-scholarship-free.in"
    assert fields["authority"] == "Department of Social Welfare, Govt of Karnataka"


def test_seeded_notices_and_lineage_graph(client: TestClient):
    res = client.get("/api/notices")
    assert res.status_code == 200
    notices = res.json()["notices"]
    assert len(notices) == 4
    notice_ids = {n["notice_id"] for n in notices}
    assert notice_ids == {
        "KAR-SSP-2026",
        "KPSC-FDA-2026",
        "VTU-EXAM-2026",
        "PM-KISAN-KAR-2026",
    }

    graph_res = client.get("/api/graph/KAR-SSP-2026")
    assert graph_res.status_code == 200
    graph = graph_res.json()
    assert graph["nodes"][0]["id"] == "ROOT"
    assert len(graph["nodes"]) >= 5
    assert len(graph["edges"]) >= 4


def test_analyze_english_ssp_mutation(client: TestClient):
    demo_chip_1 = (
        "URGENT!! Karnataka SSP Post-Matric Scholarship 2026 increased to Rs 15,000! "
        "Last date is 08 December 2026. Apply immediately at https://ssp-karnataka-verify.in"
    )
    res = client.post("/api/analyze", json={"text": demo_chip_1})
    assert res.status_code == 200
    data = res.json()

    assert data["matched_notice"]["notice_id"] == "KAR-SSP-2026"
    assert data["overall_verdict"] == "CONTRADICTS SOURCE"
    assert data["similarity_score"] >= 0.42
    assert "Amount +₹10,000" in data["mutation_tags"]
    assert "Deadline -12d" in data["mutation_tags"]
    assert "Fake Domain" in data["mutation_tags"]
    assert "ssp.postmatric.karnataka.gov.in" in data["reply_cards"]["english"]
    assert "ssp.postmatric.karnataka.gov.in" in data["reply_cards"]["kannada"]


def test_analyze_kannada_ssp_mutation(client: TestClient):
    demo_chip_2 = (
        "ಕರ್ನಾಟಕ ಸರ್ಕಾರದ ಪೋಸ್ಟ್ ಮೆಟ್ರಿಕ್ ವಿದ್ಯಾರ್ಥಿವೇತನ 2026 ಅರ್ಜಿ ಆಹ್ವಾನಿಸಲಾಗಿದೆ. "
        "ವಿದ್ಯಾರ್ಥಿಗಳಿಗೆ ₹12,500 ಸಹಾಯಧನ ಸಿಗಲಿದೆ. ಕೊನೆಯ ದಿನಾಂಕ 10 December 2026. "
        "ಲಿಂಕ್: https://karnataka-scholarship-free.in"
    )
    res = client.post("/api/analyze", json={"text": demo_chip_2})
    assert res.status_code == 200
    data = res.json()

    assert data["matched_notice"]["notice_id"] == "KAR-SSP-2026"
    assert data["language"] in ("KN", "MIXED")
    assert data["overall_verdict"] == "CONTRADICTS SOURCE"
    assert "Amount +₹7,500" in data["mutation_tags"]
    assert "Deadline -10d" in data["mutation_tags"]
    assert "Fake Domain" in data["mutation_tags"]


def test_analyze_unverified_rumor_never_labeled_false(client: TestClient):
    demo_chip_3 = (
        "Free electric scooters announced for all engineering students in Mandya "
        "starting next week! Forward to 10 groups to register."
    )
    res = client.post("/api/analyze", json={"text": demo_chip_3})
    assert res.status_code == 200
    data = res.json()

    assert data["matched_notice"] is None
    assert data["overall_verdict"] == "UNVERIFIED"
    assert data["similarity_score"] < 0.42
    assert "No matching official notice" in data["reason"]


def test_analyze_accurate_forward_matches_source(client: TestClient):
    accurate = (
        "Official reminder: Department of Social Welfare, Govt of Karnataka SSP Post-Matric "
        "Scholarship 2026 provides ₹5,000. Last date is 20 December 2026. "
        "Apply at https://ssp.postmatric.karnataka.gov.in"
    )
    res = client.post("/api/analyze", json={"text": accurate})
    assert res.status_code == 200
    data = res.json()

    assert data["matched_notice"]["notice_id"] == "KAR-SSP-2026"
    assert data["overall_verdict"] == "MATCHES SOURCE"
    assert data["mutation_tags"] == []


def test_variant_lookup_and_reset(client: TestClient):
    v_res = client.get("/api/variants/SSP-V3-KN")
    assert v_res.status_code == 200
    assert v_res.json()["overall_verdict"] == "CONTRADICTS SOURCE"

    reset_res = client.post("/api/reset")
    assert reset_res.status_code == 200
    assert reset_res.json()["notices"] == 4
    assert reset_res.json()["variants"] == 14
