"""Tests for the HTTP API: auth, authorization, validation, headers."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from api import create_app

READ = {"X-API-Key": "test-read"}
ADMIN = {"X-API-Key": "test-admin"}
GRID = [
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
]


@pytest.fixture()
def client():
    app = create_app(read_key="test-read", admin_key="test-admin")
    app.config.update(TESTING=True)
    return app.test_client()


def test_health_is_public(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_solve_astar_and_dijkstra_agree_on_optimal_length(client):
    lengths = []
    for algorithm in ("astar", "dijkstra"):
        response = client.post(
            "/solve", headers=READ,
            json={"algorithm": algorithm, "grid": GRID})
        assert response.status_code == 200
        body = response.get_json()
        assert body["success"] is True
        assert body["path"][0] == [0, 0]
        assert body["path"][-1] == [4, 4]
        lengths.append(body["path_length"])
    assert lengths == [8, 8]


def test_solve_generated_maze(client):
    response = client.post(
        "/solve", headers=READ,
        json={"algorithm": "astar", "size": 10, "density": 0.2, "seed": 7})
    assert response.status_code == 200
    assert response.get_json()["success"] is True


def test_solve_qlearning_on_open_maze(client):
    grid = [[0] * 5 for _ in range(5)]
    response = client.post(
        "/solve", headers=READ,
        json={"algorithm": "qlearning", "grid": grid, "episodes": 2000})
    assert response.status_code == 200
    body = response.get_json()
    assert body["success"] is True
    assert body["path_length"] == body["optimal_path_length"] == 8


def test_missing_and_wrong_key_get_401(client):
    payload = {"algorithm": "astar", "grid": GRID}
    assert client.post("/solve", json=payload).status_code == 401
    wrong = {"X-API-Key": "nope"}
    assert client.post("/solve", headers=wrong,
                       json=payload).status_code == 401


def test_read_key_blocked_from_benchmark_admin_allowed(client):
    payload = {"sizes": [10], "densities": [0.2], "trials": 1}
    assert client.post("/benchmark", headers=READ,
                       json=payload).status_code == 403
    response = client.post("/benchmark", headers=ADMIN, json=payload)
    assert response.status_code == 200
    body = response.get_json()
    assert body["runs"] == 2
    assert body["path_length_mismatches"] == 0


def test_validation_firewall_rejects_bad_requests(client):
    bad_payloads = [
        {"algorithm": "astar", "size": 101},               # oversized
        {"algorithm": "astar", "size": 10, "density": 1.5},  # bad density
        {"algorithm": "astar", "size": 10, "density": -0.1},
        {"algorithm": "astar", "grid": GRID, "start": [0, 2]},  # wall
        {"algorithm": "astar", "grid": GRID, "goal": [0, 0]},   # same cell
        {"algorithm": "astar", "grid": GRID, "goal": [9, 9]},   # outside
        {"algorithm": "greedy", "grid": GRID},             # not whitelisted
        {"algorithm": "astar", "grid": [[0, 2], [0, 0]]},  # bad cell value
        {"algorithm": "astar", "grid": [[0, 0], [0]]},     # not square
        {"algorithm": "astar", "size": "10"},              # wrong type
        {"algorithm": "astar", "size": True},              # bool is not int
        {"algorithm": "qlearning", "size": 30},            # too big to train
        {"algorithm": "astar", "grid": GRID, "extra": 1},  # unknown field
    ]
    for payload in bad_payloads:
        response = client.post("/solve", headers=READ, json=payload)
        assert response.status_code == 400, payload


def test_malformed_json_rejected(client):
    response = client.post("/solve", headers=READ, data="{not json",
                           content_type="application/json")
    assert response.status_code == 400
    assert b"Traceback" not in response.data


def test_oversized_body_rejected(client):
    response = client.post("/solve", headers=READ,
                           data="x" * (300 * 1024),
                           content_type="application/json")
    assert response.status_code == 413


def test_security_headers_present(client):
    response = client.get("/health")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Cache-Control"] == "no-store"
    assert "default-src 'none'" in response.headers["Content-Security-Policy"]


def test_rate_limit_returns_429():
    app = create_app(read_key="test-read", admin_key="test-admin",
                     rate_limit=2)
    app.config.update(TESTING=True)
    limited = app.test_client()
    payload = {"algorithm": "astar", "grid": GRID}
    assert limited.post("/solve", headers=READ,
                        json=payload).status_code == 200
    assert limited.post("/solve", headers=READ,
                        json=payload).status_code == 200
    assert limited.post("/solve", headers=READ,
                        json=payload).status_code == 429
