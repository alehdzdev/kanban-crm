# Django
from django.urls import re_path

# Local
from crm.consumers import KanbanConsumer

websocket_urlpatterns = [
    re_path(r"^/?kanban/?$", KanbanConsumer.as_asgi()),
]
