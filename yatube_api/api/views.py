"""Представления API для публикаций, комментариев, групп и подписок."""

from django.shortcuts import get_object_or_404

from rest_framework import viewsets
from rest_framework.permissions import (
    IsAuthenticatedOrReadOnly,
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
from .permissions import IsAuthorOrReadOnly
from .paginator import PostPagination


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

    def get_post(self):
        """Возвращает публикацию по идентификатору из URL."""
        return get_object_or_404(
            Post,
            pk=self.kwargs.get('post_id')
        )

    def get_queryset(self):
        """Возвращает комментарии выбранной публикации."""
        post = self.get_post()
        return Comment.objects.filter(post=post)

    def perform_create(self, serializer):
        """Создаёт комментарий от имени текущего пользователя."""
        serializer.save(
            author=self.request.user,
            post=self.get_post()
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
