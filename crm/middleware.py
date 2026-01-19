import logging
import time

# Django
from django.utils.deprecation import MiddlewareMixin
from django.utils.module_loading import import_string

# Third Party
from channels.db import database_sync_to_async
from channels.middleware import BaseMiddleware


logger = logging.getLogger("request_logger")


def get_user_model():
    return import_string("django.contrib.auth.get_user_model")()


def get_anonymous_user():
    return import_string("django.contrib.auth.models.AnonymousUser")


def get_access_token_class():
    return import_string("rest_framework_simplejwt.tokens.AccessToken")


@database_sync_to_async
def get_user_from_token(token_key):
    try:
        AccessToken = get_access_token_class()
        access_token = AccessToken(token_key)

        user_id = access_token["user_id"]

        User = get_user_model()
        return User.objects.get(id=user_id)

    except Exception:
        return get_anonymous_user()()


class JWTAuthMiddleware(BaseMiddleware):
    async def __call__(self, scope, receive, send):
        query = scope.get("query_string", b"").decode()
        token = None

        for param in query.split("&"):
            if param.startswith("token="):
                token = param.split("=")[1]
                break

        if token:
            scope["user"] = await get_user_from_token(token)
        else:
            scope["user"] = get_anonymous_user()()

        return await super().__call__(scope, receive, send)


class RequestLoggingMiddleware(MiddlewareMixin):
    def process_request(self, request):
        request.start_time = time.time()

    def process_response(self, request, response):
        duration = time.time() - getattr(request, "start_time", time.time())
        user = getattr(request, "user", None)
        username = user.username if user and user.is_authenticated else "Anonymous"

        logger.info(
            f"[HTTP] {request.method} {request.get_full_path()} "
            f"Status: {response.status_code} "
            f"User: {username} "
            f"Time: {duration:.3f}s"
        )

        return response
