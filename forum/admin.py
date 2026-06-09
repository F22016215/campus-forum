"""
Django Admin后台管理定制
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Post, Comment, Like, Notification, UserProfile


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """分类管理"""
    list_display = ['name', 'description', 'post_count', 'order', 'created_at']
    list_editable = ['order']
    search_fields = ['name']
    ordering = ['order', '-created_at']


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """帖子管理"""
    list_display = [
        'title', 'author', 'category', 'is_pinned',
        'view_count', 'like_count', 'comment_count', 'created_at'
    ]
    list_filter = ['category', 'is_pinned', 'created_at']
    search_fields = ['title', 'content', 'author__username']
    list_editable = ['is_pinned', 'category']
    date_hierarchy = 'created_at'
    list_per_page = 50

    actions = ['pin_posts', 'unpin_posts']

    @admin.action(description='置顶所选帖子')
    def pin_posts(self, request, queryset):
        queryset.update(is_pinned=True)
        self.message_user(request, '已置顶所选帖子。')

    @admin.action(description='取消置顶所选帖子')
    def unpin_posts(self, request, queryset):
        queryset.update(is_pinned=False)
        self.message_user(request, '已取消置顶。')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """评论管理"""
    list_display = [
        'id', 'post_link', 'author', 'content_preview',
        'like_count', 'created_at'
    ]
    list_filter = ['created_at']
    search_fields = ['content', 'author__username', 'post__title']
    date_hierarchy = 'created_at'

    def post_link(self, obj):
        return format_html(
            '<a href="/post/{}/">{}</a>',
            obj.post_id, obj.post.title[:30]
        )
    post_link.short_description = '所属帖子'

    def content_preview(self, obj):
        return obj.content[:50]
    content_preview.short_description = '内容预览'


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    """点赞管理"""
    list_display = ['user', 'target_type', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username']

    def target_type(self, obj):
        if obj.post:
            return f'帖子: {obj.post.title[:30]}'
        elif obj.comment:
            return f'评论: {obj.comment.content[:30]}'
        return '-'
    target_type.short_description = '点赞目标'


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """通知管理"""
    list_display = [
        'recipient', 'sender', 'notification_type',
        'is_read', 'created_at'
    ]
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['recipient__username', 'sender__username', 'message']
    date_hierarchy = 'created_at'


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """用户资料管理"""
    list_display = [
        'user', 'university', 'major', 'post_count', 'created_at'
    ]
    search_fields = ['user__username', 'university', 'major']
    list_filter = ['university', 'created_at']


# 自定义管理后台标题
admin.site.site_header = '校园论坛管理后台'
admin.site.site_title = '校园论坛'
admin.site.index_title = '管理面板'
