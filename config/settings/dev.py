from .base import *  # noqa: F403

DEBUG = True

# Add WhiteNoise for serving static files in Docker containers
MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")  # noqa: F405
