from unittest.mock import patch
from django.db import connections
from django.db.utils import OperationalError
from django.test import TestCase
from rest_framework.test import APIClient


class ApiEndpointsTest(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_home_endpoint_preserves_existing_response(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json(), {"status": "Vachesanu ra Bulloda "})

    def test_health_endpoint_healthy(self):
        resp = self.client.get("/health/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(
            resp.json(),
            {"status": "healthy", "database": "connected"},
        )

    def test_health_endpoint_db_failure_returns_503(self):
        with patch.object(connections["default"], "cursor", side_effect=OperationalError("down")):
            resp = self.client.get("/health/")
        self.assertEqual(resp.status_code, 503)
        self.assertEqual(
            resp.json(),
            {"status": "unhealthy", "database": "disconnected"},
        )

    def test_database_connectivity(self):
        with connections["default"].cursor() as cursor:
            cursor.execute("SELECT 1")
            row = cursor.fetchone()
        self.assertEqual(row[0], 1)
