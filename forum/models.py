"""
校园论坛数据模型
- UserProfile: 用户扩展资料（一对一 User）
- Category: 论坛分类
- Post: 帖子
- Comment: 评论
- Like: 点赞
- Notification: 通知
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class UserProfile(models.Model):
    """用户扩展资料 - 与Django User一对一关联"""
    user = models.OneToOneField(
        User, on_delete=models.CASCADE,
        related_name='profile', verbose_name='用户'
    )
    avatar = models.ImageField(
        upload_to='avatars/', default='avatars/default.png',
        verbose_name='头像', blank=True
    )
    bio = models.TextField(
        max_length=500, blank=True, verbose_name='个人简介'
    )
    university = models.CharField(
        max_length=100, blank=True, verbose_name='学校'
    )
    major = models.CharField(
        max_length=100, blank=True, verbose_name='专业'
    )
    post_count = models.IntegerField(default=0, verbose_name='发帖数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='注册时间')

    class Meta:
        verbose_name = '用户资料'
        verbose_name_plural = '用户资料'

    def __str__(self):
        return f"{self.user.username}的资料"


class Category(models.Model):
    """论坛分类"""
    name = models.CharField(max_length=50, unique=True, verbose_name='分类名称')
    description = models.TextField(max_length=200, verbose_name='分类描述')
    icon = models.CharField(
        max_length=30, default='bi-folder',
        verbose_name='图标类名'
    )
    post_count = models.IntegerField(default=0, verbose_name='帖子数量')
    order = models.IntegerField(default=0, verbose_name='排序')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '论坛分类'
        verbose_name_plural = '论坛分类'
        ordering = ['order', '-created_at']

    def __str__(self):
        return self.name


class Post(models.Model):
    """帖子 - 多对一关联User和Category"""
    title = models.CharField(max_length=200, verbose_name='标题')
    content = models.TextField(verbose_name='内容')
    author = models.ForeignKey(
        User, on_delete=models.CASCADE,
        related_name='posts', verbose_name='作者'
    )
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE,
        related_name='posts', verbose_name='分类'
    )
    is_pinned = models.BooleanField(default=False, verbose_name='置顶')
    view_count = models.IntegerField(default=0, verbose_name='浏览数')
    like_count = models.IntegerField(default=0, verbose_name='点赞数')
    comment_count = models.IntegerField(default=0, verbose_name='评论数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='发布时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '帖子'
        verbose_name_plural = '帖子'
        ordering = ['-is_pinned', '-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            # 更新分类帖子计数
            self.category.post_count = Post.objects.filter(
                category=self.category
            ).count()
            self.category.save(update_fields=['post_count'])
            # 更新用户发帖计数
            profile, _ = UserProfile.objects.get_or_create(user=self.author)
            profile.post_count = Post.objects.filter(
                author=self.author
            ).count()
            profile.save(update_fields=['post_count'])


class Comment(models.Model):
    """评论 - 多对一关联User和Post，自引用实现嵌套回复"""
    post = models.ForeignKey(
        Post, on_delete=models.CASCADE,
        related_name='comments', verbose_name='帖子'
    )
    author = models.ForeignKey(
        User, on_delete=models.CASCADE,
        related_name='comments', verbose_name='评论者'
    )
    parent = models.ForeignKey(
        'self', on_delete=models.CASCADE,
        null=True, blank=True,
        related_name='replies', verbose_name='父评论'
    )
    content = models.TextField(verbose_name='评论内容')
    like_count = models.IntegerField(default=0, verbose_name='点赞数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='评论时间')

    class Meta:
        verbose_name = '评论'
        verbose_name_plural = '评论'
        ordering = ['created_at']

    def __str__(self):
        return f"{self.author.username}的评论"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            self.post.comment_count = Comment.objects.filter(
                post=self.post
            ).count()
            self.post.save(update_fields=['comment_count'])


class Like(models.Model):
    """点赞 - 多对一关联User、Post和Comment"""
    user = models.ForeignKey(
        User, on_delete=models.CASCADE,
        related_name='likes', verbose_name='用户'
    )
    post = models.ForeignKey(
        Post, on_delete=models.CASCADE,
        null=True, blank=True,
        related_name='likes', verbose_name='帖子'
    )
    comment = models.ForeignKey(
        Comment, on_delete=models.CASCADE,
        null=True, blank=True,
        related_name='likes', verbose_name='评论'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='点赞时间')

    class Meta:
        verbose_name = '点赞'
        verbose_name_plural = '点赞'
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'post'],
                name='unique_user_post_like'
            ),
            models.UniqueConstraint(
                fields=['user', 'comment'],
                name='unique_user_comment_like'
            ),
        ]

    def __str__(self):
        target = self.post.title if self.post else f"评论{self.comment_id}"
        return f"{self.user.username} 赞了 {target}"


class Notification(models.Model):
    """通知系统"""
    NOTIFICATION_TYPES = (
        ('like_post', '点赞了你的帖子'),
        ('like_comment', '点赞了你的评论'),
        ('comment', '评论了你的帖子'),
        ('reply', '回复了你的评论'),
    )

    recipient = models.ForeignKey(
        User, on_delete=models.CASCADE,
        related_name='notifications', verbose_name='接收者'
    )
    sender = models.ForeignKey(
        User, on_delete=models.CASCADE,
        related_name='sent_notifications', verbose_name='发送者'
    )
    notification_type = models.CharField(
        max_length=20, choices=NOTIFICATION_TYPES,
        verbose_name='通知类型'
    )
    post = models.ForeignKey(
        Post, on_delete=models.CASCADE,
        null=True, blank=True, verbose_name='相关帖子'
    )
    comment = models.ForeignKey(
        Comment, on_delete=models.CASCADE,
        null=True, blank=True, verbose_name='相关评论'
    )
    message = models.CharField(max_length=300, verbose_name='通知内容')
    is_read = models.BooleanField(default=False, verbose_name='是否已读')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='通知时间')

    class Meta:
        verbose_name = '通知'
        verbose_name_plural = '通知'
        ordering = ['-created_at']

    def __str__(self):
        return f"通知：{self.message[:30]}"
