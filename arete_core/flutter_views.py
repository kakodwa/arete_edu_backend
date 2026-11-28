import mimetypes
from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404


FLUTTER_WEB_DIR = (
    Path(settings.BASE_DIR) / "flutter_web"
).resolve()


def flutter_web(request, path=""):
    requested_file = (FLUTTER_WEB_DIR / path).resolve()

    # Prevent access outside the Flutter web directory
    try:
        requested_file.relative_to(FLUTTER_WEB_DIR)
    except ValueError:
        raise Http404("File not found")

    # Flutter SPA fallback:
    # Unknown routes should load index.html
    if not requested_file.is_file():
        requested_file = FLUTTER_WEB_DIR / "index.html"

    if not requested_file.is_file():
        raise Http404("Flutter web app not found")

    content_type, _ = mimetypes.guess_type(
        str(requested_file)
    )

    return FileResponse(
        open(requested_file, "rb"),
        content_type=content_type or "application/octet-stream",
    )