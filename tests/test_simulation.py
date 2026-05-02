"""Tests for the simulation engine business logic."""
import pytest

from app.services.simulator import run_simulation


@pytest.fixture
def sample_hotel_data():
    return {
        "report_generated_at": "Test Source",
        "rooms": {
            "Standard Double": {
                "stock": {
                    "2025-06-01": 5,
                    "2025-06-02": 3,
                    "2025-06-03": 0,
                },
                "plans": {
                    "BAR": {
                        "2025-06-01": 100.0,
                        "2025-06-02": 120.0,
                        "2025-06-03": 150.0,
                    },
                    "PROMO-SUMMER": {
                        "2025-06-01": 80.0,
                        "2025-06-02": 90.0,
                        "2025-06-03": 110.0,
                    },
                },
            }
        },
    }


@pytest.fixture
def sample_config():
    return {
        "partners": {
            "Booking.com": {
                "commission": 15,
                "codes": ["BAR"],
                "defaultDiscount": {
                    "percentage": 10,
                    "excludePlansContaining": ["PROMO"],
                },
            }
        }
    }


class TestSimulationEngine:
    def test_basic_simulation_no_discounts(self, sample_hotel_data, sample_config):
        result = run_simulation(
            hotel_data_full=sample_hotel_data,
            hotel_config=sample_config,
            room_name="Standard Double",
            plan_name="BAR",
            start="2025-06-01",
            end="2025-06-03",
            partner_name=None,
            apply_commission=False,
            apply_partner_discount=False,
            promo_discount=0,
        )

        assert "error" not in result
        assert len(result["results"]) == 2
        assert result["summary"]["subtotal_brut"] == 220.0
        assert result["summary"]["total_net"] == 220.0

    def test_commission_applied(self, sample_hotel_data, sample_config):
        result = run_simulation(
            hotel_data_full=sample_hotel_data,
            hotel_config=sample_config,
            room_name="Standard Double",
            plan_name="BAR",
            start="2025-06-01",
            end="2025-06-02",
            partner_name="Booking.com",
            apply_commission=True,
            apply_partner_discount=False,
            promo_discount=0,
        )

        assert "error" not in result
        day = result["results"][0]
        assert day["gross_price"] == 100.0
        assert day["commission"] == pytest.approx(100.0 * 0.15)
        assert day["net_price"] == pytest.approx(100.0 - 15.0)

    def test_partner_discount_applied(self, sample_hotel_data, sample_config):
        result = run_simulation(
            hotel_data_full=sample_hotel_data,
            hotel_config=sample_config,
            room_name="Standard Double",
            plan_name="BAR",
            start="2025-06-01",
            end="2025-06-02",
            partner_name="Booking.com",
            apply_commission=False,
            apply_partner_discount=True,
            promo_discount=0,
        )

        assert "error" not in result
        day = result["results"][0]
        assert day["price_after_partner_discount"] == pytest.approx(90.0)

    def test_partner_discount_excluded_for_promo_plans(self, sample_hotel_data, sample_config):
        result = run_simulation(
            hotel_data_full=sample_hotel_data,
            hotel_config=sample_config,
            room_name="Standard Double",
            plan_name="PROMO-SUMMER",
            start="2025-06-01",
            end="2025-06-02",
            partner_name="Booking.com",
            apply_commission=False,
            apply_partner_discount=True,
            promo_discount=0,
        )

        assert "error" not in result
        day = result["results"][0]
        # Partner discount should NOT be applied because plan contains "PROMO"
        assert day["price_after_partner_discount"] == 80.0
        assert result["simulation_info"]["apply_partner_discount"] is False

    def test_promo_discount_cascades_after_partner(self, sample_hotel_data, sample_config):
        result = run_simulation(
            hotel_data_full=sample_hotel_data,
            hotel_config=sample_config,
            room_name="Standard Double",
            plan_name="BAR",
            start="2025-06-01",
            end="2025-06-02",
            partner_name="Booking.com",
            apply_commission=True,
            apply_partner_discount=True,
            promo_discount=5.0,
        )

        assert "error" not in result
        day = result["results"][0]
        # 100 * 0.9 (partner) = 90
        # 90 * 0.95 (promo) = 85.5
        # commission: 85.5 * 0.15 = 12.825
        # net: 85.5 - 12.825 = 72.675
        assert day["price_after_partner_discount"] == pytest.approx(90.0)
        assert day["price_after_promo"] == pytest.approx(85.5)
        assert day["commission"] == pytest.approx(12.825)
        assert day["net_price"] == pytest.approx(72.675)

    def test_availability_status(self, sample_hotel_data, sample_config):
        result = run_simulation(
            hotel_data_full=sample_hotel_data,
            hotel_config=sample_config,
            room_name="Standard Double",
            plan_name="BAR",
            start="2025-06-01",
            end="2025-06-04",
            partner_name=None,
            apply_commission=False,
            apply_partner_discount=False,
            promo_discount=0,
        )

        assert result["results"][0]["availability"] == "Disponible"
        assert result["results"][1]["availability"] == "Disponible"
        assert result["results"][2]["availability"] == "Complet"

    def test_room_not_found(self, sample_hotel_data, sample_config):
        result = run_simulation(
            hotel_data_full=sample_hotel_data,
            hotel_config=sample_config,
            room_name="Nonexistent Room",
            plan_name="BAR",
            start="2025-06-01",
            end="2025-06-02",
            partner_name=None,
            apply_commission=False,
            apply_partner_discount=False,
            promo_discount=0,
        )

        assert "error" in result
        assert result["status"] == 404

    def test_plan_not_found(self, sample_hotel_data, sample_config):
        result = run_simulation(
            hotel_data_full=sample_hotel_data,
            hotel_config=sample_config,
            room_name="Standard Double",
            plan_name="NONEXISTENT",
            start="2025-06-01",
            end="2025-06-02",
            partner_name=None,
            apply_commission=False,
            apply_partner_discount=False,
            promo_discount=0,
        )

        assert "error" in result
        assert result["status"] == 404

    def test_date_display_format(self, sample_hotel_data, sample_config):
        result = run_simulation(
            hotel_data_full=sample_hotel_data,
            hotel_config=sample_config,
            room_name="Standard Double",
            plan_name="BAR",
            start="2025-06-01",
            end="2025-06-02",
            partner_name=None,
            apply_commission=False,
            apply_partner_discount=False,
            promo_discount=0,
        )

        day = result["results"][0]
        assert "date_display" in day
        assert "/" in day["date_display"]


class TestSimulationEndpoint:
    def test_simulate_endpoint_date_validation(self, client):
        r = client.post("/simulate", json={
            "hotel_id": "test-hotel",
            "room": "Standard",
            "plan": "BAR",
            "start": "2025-06-05",
            "end": "2025-06-01",
        })
        assert r.status_code == 400
        assert "date" in r.json()["detail"].lower()

    def test_simulate_endpoint_missing_hotel(self, client):
        r = client.post("/simulate", json={
            "hotel_id": "nonexistent-hotel",
            "room": "Standard",
            "plan": "BAR",
            "start": "2025-06-01",
            "end": "2025-06-05",
        })
        assert r.status_code == 404
