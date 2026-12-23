"""Serve recipe photos for the temporary demo; not a production media store."""
from django.conf import settings
from django.urls import re_path
from django.views.static import serve

from .urls import urlpatterns as project_patterns

# Only expose recipe image paths, never the entire media directory.
urlpatterns = [
    re_path(
        r"^media/(?P<path>recipes/.+\.(?i:jpg|jpeg|png|gif|webp|bmp|avif))$",
        serve,
        {"document_root": settings.MEDIA_ROOT},
    ),
    *project_patterns,
]
