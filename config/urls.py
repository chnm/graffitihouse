from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.generic import RedirectView
from django.views.static import serve

from .views import health_check

urlpatterns = [
    path("graffiti/", include("graffiti.urls")),
    path(
        "admin/login/",
        RedirectView.as_view(pattern_name="account_login", query_string=True),
    ),
    path("admin/", admin.site.urls),
    path("accounts/", include("allauth.urls")),
    path("health/", health_check, name="health"),
    path("api/v1/", include("api.urls")),
    path("", include("pages.urls")),
    path("people/", include("people.urls")),
    path("prose/", include("prose.urls")),
    re_path(r"^taggit/", include("taggit_selectize.urls")),
    # `static()` is a no-op without DEBUG; media on a volume is served by
    # Django in production too.
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
]

if settings.DEV_TOOLS:
    urlpatterns += [path("__reload__", include("django_browser_reload.urls"))]
    urlpatterns += [path("__debug__/", include("debug_toolbar.urls"))]

handler404 = "pages.views.handler404"
