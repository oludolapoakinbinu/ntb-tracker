from fastapi.testclient import TestClient

from app.main import create_app
from app.tbill import quote, settle


def test_quote_91_day_bill() -> None:
    assert quote(91, 10) == {
        "tenor": 91,
        "discount_rate": 10,
        "true_yield": 10.2557,
        "price": 97.5068,
    }


def test_quote_endpoint() -> None:
    client = TestClient(create_app())

    response = client.get("/tbills", params={"tenor": 91, "rate": 10})

    assert response.status_code == 200
    assert response.json() == quote(91, 10)


def test_quote_rejects_bad_tenor() -> None:
    client = TestClient(create_app())

    response = client.get("/tbills", params={"tenor": 0, "rate": 10})

    assert response.status_code == 422


def test_settle_scales_price_by_face() -> None:
    assert settle(91, 10, 1_000_000)["consideration"] == 975068.0
    assert settle(91, 10, 1_000_000)["discount"] == 24932.0


def test_current_quote_uses_latest_stop_rate(monkeypatch) -> None:
    monkeypatch.setattr(
        "app.api.tbills.fetch_auctions",
        lambda: [
            {
                "auction_date": "2026-10-28",
                "tenor": 91,
                "stop_rate": 10,
            }
        ],
    )
    client = TestClient(create_app())

    response = client.get("/tbills/current", params={"tenor": 91, "face": 1_000_000})

    assert response.status_code == 200
    body = response.json()
    assert body["auction_date"] == "2026-10-28"
    assert body["discount_rate"] == 10
    assert body["consideration"] == 975068.0


def test_current_quote_missing_tenor(monkeypatch) -> None:
    monkeypatch.setattr("app.api.tbills.fetch_auctions", lambda: [])
    client = TestClient(create_app())

    response = client.get("/tbills/current", params={"tenor": 91, "face": 100})

    assert response.status_code == 404
