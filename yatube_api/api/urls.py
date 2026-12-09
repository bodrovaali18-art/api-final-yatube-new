"""Маршруты API приложения."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)

from .views import (
    PostViewSet,
    CommentViewSet,
    GroupViewSet,
    FollowViewSet,
)

router = DefaultRouter()

router.register(
    r'v1/posts',
    PostViewSet,
    basename='posts'
)

router.register(
    r'v1/groups',
    GroupViewSet,
    basename='groups'
)

router.register(
    r'v1/follow',
    FollowViewSet,
    basename='follow'
)

urlpatterns = [
    path('', include(router.urls)),

    # Комментарии
    path(
        'v1/posts/<int:post_id>/comments/',
        CommentViewSet.as_view({
            'get': 'list',
            'post': 'create',
        }),
        name='comments-list'
    ),

    path(
        'v1/posts/<int:post_id>/comments/<int:pk>/',
        CommentViewSet.as_view({
            'get': 'retrieve',
            'put': 'update',
            'patch': 'partial_update',
            'delete': 'destroy',
        }),
        name='comments-detail'
    ),

    # JWT-аутентификация
    path(
        'v1/jwt/create/',
        TokenObtainPairView.as_view(),
        name='token_obtain_pair'
    ),

    path(
        'v1/jwt/refresh/',
        TokenRefreshView.as_view(),
        name='token_refresh'
    ),

    path(
        'v1/jwt/verify/',
        TokenVerifyView.as_view(),
        name='token_verify'
    ),
]
