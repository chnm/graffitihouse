from unittest import mock

from django.test import TestCase
from django.urls import resolve, reverse
from django.views.static import serve


class HealthCheckTests(TestCase):
    def test_health_check_reports_database_status(self):
        response = self.client.get(reverse("health"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_health_check_fails_while_migrations_are_pending(self):
        with (
            mock.patch("config.views._migrated", False),
            mock.patch(
                "config.views.MigrationExecutor.migration_plan",
                return_value=[("pending", False)],
            ),
        ):
            response = self.client.get(reverse("health"))

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["detail"], "migrations pending")

    def test_media_route_exists_without_debug(self):
        # `static()` adds the route only under DEBUG; production needs it too.
        self.assertIs(resolve("/media/images/wall.jpg").func, serve)
