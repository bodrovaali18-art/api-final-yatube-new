"""Конфигурация приложения posts."""

from django.apps import AppConfig


class PostsConfig(AppConfig):
    """Настройки приложения posts."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'posts'
