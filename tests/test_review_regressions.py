from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone
from pytest_django.asserts import assertTemplateUsed

from blog.models import Category, Post


@pytest.mark.django_db
@pytest.mark.parametrize(
    'visibility', ['hidden', 'future', 'hidden_category', 'no_category']
)
def test_author_can_open_and_comment_on_nonpublic_post(
    client, django_user_model, settings, visibility
):
    settings.DEBUG = False
    author = django_user_model.objects.create_user(username='writer')
    visitor = django_user_model.objects.create_user(username='visitor')
    category = Category.objects.create(
        title='Категория', description='Описание', slug='category',
        is_published=visibility != 'hidden_category',
    )
    now = timezone.now()
    post = Post.objects.create(
        title='Публикация', text='Текст', author=author, category=category,
        is_published=visibility != 'hidden',
        pub_date=now + timedelta(days=1) if visibility == 'future' else now,
    )
    if visibility == 'no_category':
        category.delete()

    detail_url = reverse('blog:post_detail', args=(post.pk,))
    comment_url = reverse('blog:add_comment', args=(post.pk,))
    response = client.get(detail_url)
    assert response.status_code == 404
    assertTemplateUsed(response, 'pages/404.html')

    client.force_login(visitor)
    assert client.get(detail_url).status_code == 404
    response = client.post(comment_url, {'text': 'Чужой комментарий'})
    assert response.status_code == 404
    assert not post.comments.exists()

    client.force_login(author)
    assert client.get(detail_url).status_code == 200
    profile_url = reverse('blog:profile', args=(author.username,))
    assert client.get(profile_url).status_code == 200
    response = client.post(
        comment_url, {'text': 'Мой комментарий'}, follow=True
    )
    assert response.status_code == 200
    assert response.redirect_chain == [(detail_url, 302)]
    assert str(author.comments.get(post=post)) == 'Мой комментарий'


@pytest.mark.django_db
def test_admin_counts_posts_and_keeps_user_permissions(
    admin_client, admin_user, django_user_model, django_assert_num_queries
):
    writer = django_user_model.objects.create_user(username='writer')
    Post.objects.create(
        title='Публикация', text='Текст', author=writer,
        pub_date=timezone.now(),
    )
    users_url = reverse('admin:auth_user_changelist')
    response = admin_client.get(users_url)
    assert response.status_code == 200
    columns = response.context['cl'].list_display
    posts_column = columns.index('posts_count')
    response = admin_client.get(users_url, {'o': f'-{posts_column}'})
    assert response.status_code == 200
    changelist = response.context['cl']
    user_admin = changelist.model_admin
    with django_assert_num_queries(1):
        users = list(changelist.queryset)
        counts = [(user.pk, user_admin.posts_count(user)) for user in users]
        assert counts == [(writer.pk, 1), (admin_user.pk, 0)]

    user_url = reverse('admin:auth_user_change', args=(writer.pk,))
    response = admin_client.get(user_url)
    assert response.status_code == 200
    assert {'is_active', 'is_staff', 'is_superuser', 'groups'} <= (
        response.context['adminform'].form.fields.keys()
    )
    groups_url = reverse('admin:auth_group_changelist')
    assert admin_client.get(groups_url).status_code == 200
