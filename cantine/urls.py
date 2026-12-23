"""
Le plan des adresses du site.

/api/...  : les adresses techniques, qui répondent en JSON (back-end)
/...      : les pages vues par les utilisateurs (front-end)
/admin/   : la salle des machines, réservée au professeur
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("cantine.urls_api")),
    path("compte/", include("comptes.urls")),
    path("", include("pages.urls")),
]

if settings.DEBUG:
    # Sur nos ordinateurs, Django montre lui-même les photos des plats.
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
