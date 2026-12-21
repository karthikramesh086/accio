import os

from django.core.asgi import get_asgi_application

from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from channels.security.websocket import AllowedHostsOriginValidator


os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    'config.settings'
)

django_asgi_app = get_asgi_application()


from matches.routing import (
    websocket_urlpatterns as match_websocket_urls
)

from fanchat.routing import (
    websocket_urlpatterns as chat_websocket_urls
)


application = ProtocolTypeRouter({

    'http': django_asgi_app,

    'websocket': AllowedHostsOriginValidator(

        AuthMiddlewareStack(

            URLRouter(

                match_websocket_urls +
                chat_websocket_urls

            )

        )

    )

})