"""Security tests: path traversal, authentication, upload limits."""


class TestPathTraversal:
    def test_path_traversal_in_create_hotel(self, client):
        r = client.post("/hotels?hotel_id=../../../etc/passwd")
        assert r.status_code == 400
        assert "invalide" in r.json()["detail"].lower()

    def test_path_traversal_encoded(self, client):
        r = client.post("/hotels?hotel_id=%2e%2e%2f%2e%2e%2fetc%2fpasswd")
        assert r.status_code == 400

    def test_path_traversal_in_delete(self, client):
        r = client.delete("/hotels/%2e%2e%2f%2e%2e%2fetc%2fpasswd")
        assert r.status_code in (400, 404)

    def test_path_traversal_in_data(self, client):
        r = client.get("/data?hotel_id=../../etc/passwd")
        assert r.status_code == 400

    def test_valid_hotel_id_accepted(self, client):
        r = client.post("/hotels?hotel_id=my-hotel-123")
        assert r.status_code == 200

    def test_hotel_id_with_spaces_rejected(self, client):
        r = client.post("/hotels?hotel_id=my%20hotel")
        assert r.status_code == 400

    def test_hotel_id_with_dots_rejected(self, client):
        r = client.post("/hotels?hotel_id=hotel.test")
        assert r.status_code == 400

    def test_hotel_id_with_slash_rejected(self, client):
        r = client.post("/hotels?hotel_id=hotel%2Ftest")
        assert r.status_code == 400

    def test_hotel_id_too_short_rejected(self, client):
        r = client.post("/hotels?hotel_id=ab")
        assert r.status_code in (400, 422)


class TestAuthentication:
    def test_create_hotel_requires_auth(self, auth_client):
        r = auth_client.post("/hotels?hotel_id=test-hotel")
        assert r.status_code == 401

    def test_create_hotel_with_valid_key(self, auth_client, auth_headers):
        r = auth_client.post("/hotels?hotel_id=test-hotel", headers=auth_headers)
        assert r.status_code == 200

    def test_delete_hotel_requires_auth(self, auth_client):
        r = auth_client.delete("/hotels/test-hotel")
        assert r.status_code == 401

    def test_upload_excel_requires_auth(self, auth_client):
        r = auth_client.post("/upload/excel?hotel_id=test")
        assert r.status_code in (401, 422)

    def test_upload_config_requires_auth(self, auth_client):
        r = auth_client.post("/upload/config?hotel_id=test")
        assert r.status_code in (401, 422)

    def test_read_endpoints_no_auth_needed(self, auth_client):
        r = auth_client.get("/hotels")
        assert r.status_code == 200

    def test_invalid_key_rejected(self, auth_client):
        r = auth_client.post(
            "/hotels?hotel_id=test-hotel",
            headers={"Authorization": "Bearer wrong-key"},
        )
        assert r.status_code == 401


class TestUploadLimits:
    def test_excel_upload_too_large(self, client):
        import app.config
        app.config.MAX_UPLOAD_SIZE = 1024  # 1 KB for test

        large_content = b"x" * 2048
        r = client.post(
            "/upload/excel?hotel_id=test-hotel",
            files={"file": ("test.csv", large_content, "text/csv")},
        )
        assert r.status_code == 413

        app.config.MAX_UPLOAD_SIZE = 10 * 1024 * 1024

    def test_config_upload_too_large(self, client):
        import app.config
        app.config.MAX_UPLOAD_SIZE = 1024

        large_content = b'{"key": "' + b"x" * 2048 + b'"}'
        r = client.post(
            "/upload/config?hotel_id=test-hotel",
            files={"file": ("config.json", large_content, "application/json")},
        )
        assert r.status_code == 413

        app.config.MAX_UPLOAD_SIZE = 10 * 1024 * 1024

    def test_invalid_file_format_rejected(self, client):
        r = client.post(
            "/upload/excel?hotel_id=test-hotel",
            files={"file": ("test.txt", b"hello", "text/plain")},
        )
        assert r.status_code == 400


class TestCORS:
    def test_no_wildcard_origin_in_responses(self, client):
        r = client.get("/", headers={"Origin": "https://evil.com"})
        assert r.headers.get("access-control-allow-origin") != "*"

    def test_allowed_origin_reflected(self, client):
        r = client.get(
            "/",
            headers={"Origin": "https://folkestone.e-hotelmanager.com"},
        )
        origin = r.headers.get("access-control-allow-origin", "")
        assert origin in ("https://folkestone.e-hotelmanager.com", "")


class TestErrorMessages:
    def test_internal_error_hides_details(self, client):
        r = client.get("/data?hotel_id=nonexistent-hotel")
        assert r.status_code == 404
        assert "traceback" not in r.text.lower()
        assert "exception" not in r.text.lower()
