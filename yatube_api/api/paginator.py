"""Пагинация публикаций."""

from rest_framework.pagination import LimitOffsetPagination


class PostPagination(LimitOffsetPagination):
    """Включает пагинацию при передаче limit или offset."""

    default_limit = 10

    def paginate_queryset(self, queryset, request, view=None):
        """Возвращает страницу только при наличии параметров."""
        if not any(
            param in request.query_params
            for param in ('limit', 'offset')
        ):
            return None
        return super().paginate_queryset(
            queryset, request, view
        )
