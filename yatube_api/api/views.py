"""Представления API для публикаций, комментариев, групп и подписок."""

from django.shortcuts import get_object_or_404

from rest_framework import viewsets
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.permissions import (
    IsAuthenticatedOrReadOnly,
    BasePermission,
    IsAuthenticated,
)
from rest_framework.filters import SearchFilter
from rest_framework.mixins import (
    CreateModelMixin,
    ListModelMixin,
)

from posts.models import Post, Comment, Group, Follow
from .serializers import (
    PostSerializer,
    CommentSerializer,
    GroupSerializer,
    FollowSerializer,
)


class IsAuthorOrReadOnly(BasePermission):
    """Разрешает изменять объект только его автору."""

    def has_object_permission(self, request, view, obj):
        """Проверяет права пользователя на объект."""
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        return obj.author == request.user


class PostPagination(LimitOffsetPagination):
    """Включает пагинацию публикаций при передаче limit или offset."""

    default_limit = 10

    def paginate_queryset(self, queryset, request, view=None):
        """Возвращает страницу только при наличии параметров пагинации."""
        if not any(
            param in request.query_params
            for param in ('limit', 'offset')
        ):
            return None

        return super().paginate_queryset(
            queryset, request, view
        )


class PostViewSet(viewsets.ModelViewSet):
    """Обрабатывает запросы к публикациям."""

    queryset = Post.objects.all()
    serializer_class = PostSerializer
    pagination_class = PostPagination
    permission_classes = (
        IsAuthenticatedOrReadOnly,
        IsAuthorOrReadOnly,
    )

    def perform_create(self, serializer):
        """Сохраняет публикацию с автором из текущего запроса."""
        serializer.save(author=self.request.user)


class CommentViewSet(viewsets.ModelViewSet):
    """Обрабатывает запросы к комментариям публикаций."""

    serializer_class = CommentSerializer
    permission_classes = (
        IsAuthenticatedOrReadOnly,
        IsAuthorOrReadOnly,
    )

    def get_queryset(self):
        """Возвращает комментарии выбранной публикации."""
        post_id = self.kwargs.get('post_id')
        get_object_or_404(Post, pk=post_id)
        return Comment.objects.filter(post_id=post_id)

    def perform_create(self, serializer):
        """Создаёт комментарий от имени текущего пользователя."""
        post_id = self.kwargs.get('post_id')
        post = get_object_or_404(Post, pk=post_id)
        serializer.save(
            author=self.request.user,
            post=post
        )


class GroupViewSet(viewsets.ReadOnlyModelViewSet):
    """Предоставляет доступ только для чтения групп."""

    queryset = Group.objects.all()
    serializer_class = GroupSerializer


class FollowViewSet(
    ListModelMixin,
    CreateModelMixin,
    viewsets.GenericViewSet
):
    """Обрабатывает создание и просмотр подписок."""

    serializer_class = FollowSerializer
    permission_classes = (IsAuthenticated,)
    filter_backends = (SearchFilter,)
    search_fields = ('following__username',)

    def get_queryset(self):
        """Возвращает подписки текущего пользователя."""
        return Follow.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        """Создаёт подписку от имени текущего пользователя."""
        serializer.save(user=self.request.user)
