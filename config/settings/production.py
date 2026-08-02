from .base import *  # noqa: F403
from .base import env

DEBUG = False

# TLS is the default and the only thing that should be used on a real domain.
#
# It is configurable because a staging box reachable only by IP cannot hold a
# certificate: with the redirect forced on, every request there answers 301 to
# an https:// URL that does not resolve, and the API is unusable. Set
# DJANGO_SECURE_SSL_REDIRECT=False *only* for such a deployment.
SECURE_SSL_REDIRECT = env.bool("DJANGO_SECURE_SSL_REDIRECT", default=True)
SESSION_COOKIE_SECURE = env.bool("DJANGO_SESSION_COOKIE_SECURE", default=True)
CSRF_COOKIE_SECURE = env.bool("DJANGO_CSRF_COOKIE_SECURE", default=True)

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
