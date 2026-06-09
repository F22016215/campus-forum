"""
论坛URL路由配置
"""
from django.urls import path
from . import views

urlpatterns = [
    # 欢迎页面（默认首页，未登录用户）
    path('', views.welcome, name='welcome'),
    
    # 论坛首页（已登录用户）
    path('forum/', views.index, name='index'),

    # 用户认证
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # 帖子
    path('post/<int:post_id>/', views.post_detail, name='post_detail'),
    path('post/create/', views.create_post, name='create_post'),
    path('post/<int:post_id>/edit/', views.edit_post, name='edit_post'),
    path('post/<int:post_id>/delete/', views.delete_post, name='delete_post'),

    # 分类
    path('category/<int:category_id>/', views.category_posts, name='category_posts'),

    # 用户 - 注意edit路由必须在username路由之前
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/<str:username>/', views.user_profile, name='user_profile'),

    # AJAX异步接口
    path('api/like/post/<int:post_id>/', views.like_post, name='like_post'),
    path('api/like/comment/<int:comment_id>/', views.like_comment, name='like_comment'),
    path('api/comment/<int:post_id>/', views.add_comment, name='add_comment'),

    # 通知
    path('notifications/', views.notifications, name='notifications'),
    path('api/unread-count/', views.unread_count, name='unread_count'),
]
