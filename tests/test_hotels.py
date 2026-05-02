"""Tests for hotel CRUD endpoints."""


class TestHotelCRUD:
    def test_create_hotel(self, client):
        r = client.post("/hotels?hotel_id=test-hotel-1")
        assert r.status_code == 200
        assert r.json()["hotel_id"] == "test-hotel-1"

    def test_create_duplicate_hotel(self, client):
        client.post("/hotels?hotel_id=duplicate-hotel")
        r = client.post("/hotels?hotel_id=duplicate-hotel")
        assert r.status_code == 409

    def test_list_hotels(self, client):
        client.post("/hotels?hotel_id=hotel-a")
        client.post("/hotels?hotel_id=hotel-b")
        r = client.get("/hotels")
        assert r.status_code == 200
        hotels = r.json()
        assert "hotel-a" in hotels
        assert "hotel-b" in hotels

    def test_delete_hotel(self, client):
        client.post("/hotels?hotel_id=to-delete")
        r = client.delete("/hotels/to-delete")
        assert r.status_code == 200

        r = client.get("/hotels")
        assert "to-delete" not in r.json()

    def test_delete_nonexistent_hotel(self, client):
        r = client.delete("/hotels/nonexistent")
        assert r.status_code == 404

    def test_hotel_id_case_normalization(self, client):
        r = client.post("/hotels?hotel_id=MyHotel")
        assert r.status_code == 200
        assert r.json()["hotel_id"] == "myhotel"


class TestHealthEndpoint:
    def test_health_returns_ok(self, client):
        r = client.get("/health")
        assert r.status_code == 200
        data = r.json()
        assert data["status"] == "ok"
        assert data["database"] == "healthy"
        assert "version" in data

    def test_root_returns_status(self, client):
        r = client.get("/")
        assert r.status_code == 200
        assert "running" in r.json()["status"].lower()
