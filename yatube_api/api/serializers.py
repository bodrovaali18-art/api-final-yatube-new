"""Сериализаторы моделей приложения posts."""

from django.contrib.auth import get_user_model

from rest_framework import serializers
from rest_framework.relations import SlugRelatedField

from posts.models import Comment, Post, Group, Follow

User = get_user_model()


class PostSerializer(serializers.ModelSerializer):
    """Сериализатор публикаций."""

    author = SlugRelatedField(
        slug_field='username',
        read_only=True
    )

    class Meta:
        """Настройки сериализатора публикаций."""

        model = Post
        fields = (
            'id',
            'author',
            'text',
            'pub_date',
            'image',
            'group',
        )


class CommentSerializer(serializers.ModelSerializer):
    """Сериализатор комментариев."""

    author = SlugRelatedField(
        slug_field='username',
        read_only=True
    )
    post = serializers.PrimaryKeyRelatedField(
        read_only=True
    )

    class Meta:
        """Настройки сериализатора комментариев."""

        model = Comment
        fields = (
            'id',
            'author',
            'text',
            'created',
            'post',
        )


class GroupSerializer(serializers.ModelSerializer):
    """Сериализатор сообществ."""

    class Meta:
        """Настройки сериализатора сообществ."""

        model = Group
        fields = (
            'id',
            'title',
            'slug',
            'description',
        )


class FollowSerializer(serializers.ModelSerializer):
    """Сериализатор подписок пользователей."""

    user = SlugRelatedField(
        slug_field='username',
        read_only=True
    )

    following = SlugRelatedField(
        slug_field='username',
        queryset=User.objects.all()
    )

    class Meta:
        """Настройки сериализатора подписок."""

        model = Follow
        fields = ('user', 'following')

    def validate_following(self, value):
        """Проверяет корректность создания подписки."""
        user = self.context['request'].user

        if user == value:
            raise serializers.ValidationError(
                'Нельзя подписаться на самого себя.'
            )

        if Follow.objects.filter(
            user=user,
            following=value
        ).exists():
            raise serializers.ValidationError(
                'Вы уже подписаны на этого пользователя.'
            )

        return value
