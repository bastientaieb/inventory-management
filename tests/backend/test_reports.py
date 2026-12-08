"""
Vérifie que les rapports trimestriels et mensuels suivent les filtres globaux
(entrepôt, catégorie, statut, période) comme le reste de l'API.
"""
import pytest


class TestReportsEndpoints:
    """Test suite for reports endpoints."""

    def test_quarterly_report_shape(self, client):
        """Each quarter has its totals and a fulfillment rate."""
        response = client.get("/api/reports/quarterly")
        assert response.status_code == 200

        data = response.json()
        assert [q["quarter"] for q in data] == sorted(q["quarter"] for q in data)
        for quarter in data:
            for field in ["quarter", "total_orders", "total_revenue", "avg_order_value", "fulfillment_rate"]:
                assert field in quarter, f"Missing field: {field}"

    def test_monthly_trends_shape(self, client):
        """Each month has its order count and revenue, sorted by month."""
        response = client.get("/api/reports/monthly-trends")
        assert response.status_code == 200

        data = response.json()
        assert [m["month"] for m in data] == sorted(m["month"] for m in data)
        for month in data:
            for field in ["month", "order_count", "revenue"]:
                assert field in month, f"Missing field: {field}"

    def test_reports_totals_match_filtered_orders(self, client):
        """Both reports count the same orders as /api/orders for one warehouse."""
        orders = client.get("/api/orders", params={"warehouse": "Tokyo"}).json()
        assert orders, "Test needs orders in the Tokyo warehouse"

        quarterly = client.get("/api/reports/quarterly", params={"warehouse": "Tokyo"}).json()
        monthly = client.get("/api/reports/monthly-trends", params={"warehouse": "Tokyo"}).json()

        assert sum(q["total_orders"] for q in quarterly) == len(orders)
        assert sum(m["order_count"] for m in monthly) == len(orders)
        assert sum(m["revenue"] for m in monthly) == pytest.approx(sum(o["total_value"] for o in orders))

    def test_reports_follow_category_and_status(self, client):
        """Category and status filters narrow both reports."""
        params = {"category": "sensors", "status": "Delivered"}
        orders = client.get("/api/orders", params=params).json()

        quarterly = client.get("/api/reports/quarterly", params=params).json()
        monthly = client.get("/api/reports/monthly-trends", params=params).json()

        assert sum(q["total_orders"] for q in quarterly) == len(orders)
        assert sum(m["order_count"] for m in monthly) == len(orders)
        # Seules des commandes livrées restent : le taux de livraison vaut 100 %
        assert all(q["fulfillment_rate"] == 100.0 for q in quarterly)

    def test_reports_follow_period(self, client):
        """A quarter period keeps only that quarter and its three months."""
        quarterly = client.get("/api/reports/quarterly", params={"month": "Q2-2025"}).json()
        monthly = client.get("/api/reports/monthly-trends", params={"month": "Q2-2025"}).json()

        assert [q["quarter"] for q in quarterly] == ["Q2-2025"]
        assert {m["month"] for m in monthly} <= {"2025-04", "2025-05", "2025-06"}
