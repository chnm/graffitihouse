from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.http import JsonResponse

# Migrations ship with the image, so once applied they stay applied for this
# process; skip rebuilding the migration graph on every probe.
_migrated = False


def health_check(request):
    """Report whether the database is reachable and fully migrated."""
    global _migrated
    try:
        connection.ensure_connection()
        if not _migrated:
            executor = MigrationExecutor(connection)
            if executor.migration_plan(executor.loader.graph.leaf_nodes()):
                return JsonResponse(
                    {"status": "error", "detail": "migrations pending"}, status=503
                )
            _migrated = True
    except Exception:
        return JsonResponse({"status": "error"}, status=503)
    return JsonResponse({"status": "ok"})
