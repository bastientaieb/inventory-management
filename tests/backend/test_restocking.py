"""
Verifies restocking orders: prices and lead times are taken from server data,
invalid orders are rejected without being stored, and orders are listed back.
"""
from datetime import datetime, timedelta

import pytest

import main


@pytest.fixture(autouse=True)
def empty_restocking_orders():
    # Orders live in a module-level list shared by every test
    main.restocking_orders.clear()
    yield
    main.restocking_orders.clear()


def place(client, items, budget=10000):
    return client.post("/api/restocking-orders", json={"budget": budget, "items": items})


class TestDemandForecastPricing:
    def test_every_forecast_has_unit_cost_and_lead_time(self, client):
        forecasts = client.get("/api/demand").json()

        for forecast in forecasts:
            assert forecast["unit_cost"] > 0
            assert forecast["lead_time_days"] > 0


class TestCreateRestockingOrder:
    def test_totals_and_lead_time_come_from_server_data(self, client):
        response = place(client, [
            {"sku": "GSK-203", "quantity": 10},
            {"sku": "BRG-102", "quantity": 2},
        ])

        assert response.status_code == 200
        order = response.json()
        assert order["order_number"] == "RST-0001"
        assert order["status"] == "Submitted"
        assert [line["line_total"] for line in order["items"]] == [82.5, 90.0]
        assert order["total_cost"] == 172.5
        assert order["lead_time_days"] == 14

    def test_expected_delivery_is_created_date_plus_slowest_lead_time(self, client):
        order = place(client, [{"sku": "BRG-102", "quantity": 1}]).json()

        created = datetime.fromisoformat(order["created_date"])
        expected = datetime.fromisoformat(order["expected_delivery"])
        assert expected - created == timedelta(days=14)

    def test_total_equal_to_budget_is_accepted(self, client):
        response = place(client, [{"sku": "BRG-102", "quantity": 2}], budget=90)

        assert response.status_code == 200

    @pytest.mark.parametrize("items, budget", [
        ([{"sku": "BRG-102", "quantity": 3}], 90),
        ([{"sku": "UNKNOWN-1", "quantity": 1}], 10000),
        ([{"sku": "BRG-102", "quantity": 0}], 10000),
        ([{"sku": "BRG-102", "quantity": 1}, {"sku": "BRG-102", "quantity": 1}], 10000),
        ([], 10000),
    ], ids=["over-budget", "unknown-sku", "zero-quantity", "duplicate-sku", "no-items"])
    def test_invalid_order_is_rejected_and_not_stored(self, client, items, budget):
        response = place(client, items, budget=budget)

        assert response.status_code == 400
        assert client.get("/api/restocking-orders").json() == []


class TestListRestockingOrders:
    def test_empty_by_default(self, client):
        response = client.get("/api/restocking-orders")

        assert response.status_code == 200
        assert response.json() == []

    def test_lists_newest_first(self, client):
        place(client, [{"sku": "GSK-203", "quantity": 1}])
        place(client, [{"sku": "FLT-405", "quantity": 1}])

        orders = client.get("/api/restocking-orders").json()

        assert [o["order_number"] for o in orders] == ["RST-0002", "RST-0001"]
