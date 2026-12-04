"""
URL configuration for coachy_backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from datetime import date
from functools import wraps
from inspect import iscoroutinefunction

from django.contrib import admin
from django.urls import URLPattern, URLResolver, include, path


def _add_coachy_footer(response):
    """Append the current-year footer once an HTML response is rendered."""
    if hasattr(response, "is_rendered") and not response.is_rendered:
        response.add_post_render_callback(_add_coachy_footer)
        return response

    content_type = response.get("Content-Type", "").split(";", 1)[0].lower()
    if (
        response.status_code != 200
        or response.streaming
        or content_type != "text/html"
    ):
        return response

    footer = f"<footer>© {date.today().year} Coachy</footer>".encode(
        response.charset
    )
    content = response.content
    body_end = content.lower().rfind(b"</body>")
    if body_end == -1:
        response.content = content + footer
    else:
        response.content = content[:body_end] + footer + content[body_end:]

    if response.has_header("Content-Length"):
        response["Content-Length"] = str(len(response.content))
    return response


def _with_coachy_footer(view):
    if iscoroutinefunction(view):

        @wraps(view)
        async def async_view(*args, **kwargs):
            return _add_coachy_footer(await view(*args, **kwargs))

        return async_view

    @wraps(view)
    def sync_view(*args, **kwargs):
        return _add_coachy_footer(view(*args, **kwargs))

    return sync_view


def _add_footer_to_patterns(patterns):
    for pattern in patterns:
        if isinstance(pattern, URLResolver):
            _add_footer_to_patterns(pattern.url_patterns)
        elif isinstance(pattern, URLPattern):
            pattern.callback = _with_coachy_footer(pattern.callback)


pages = path("", include("pages.urls"))
_add_footer_to_patterns(pages.url_patterns)

urlpatterns = [
    path("admin/", admin.site.urls),
    pages,
]
