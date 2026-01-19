import os

# Django
from django.core.asgi import get_asgi_application

# Third Party
from channels.routing import ProtocolTypeRouter, URLRouter

# Local
from crm.routing import websocket_urlpatterns
from crm.middleware import JWTAuthMiddleware

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "crm_project.settings")

django_asgi_app = get_asgi_application()

application = ProtocolTypeRouter(
    {
        "http": django_asgi_app,
        "websocket": JWTAuthMiddleware(URLRouter(websocket_urlpatterns)),
    }
)
