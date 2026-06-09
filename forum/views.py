"""
论坛视图模块 - 包含所有核心业务逻辑
使用类视图(CBV)和函数视图实现
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.db.models import Q, Count
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator
from django.utils import timezone

from .models import Category, Post, Comment, Like, Notification, UserProfile
from django.contrib.auth.models import User
from .forms import (
    RegisterForm, LoginForm, PostForm, CommentForm,
    UserProfileForm, UserUpdateForm
)


# ==================== 首页 ====================

def index(request):
    """首页：展示帖子列表和分类
    未登录用户显示欢迎页面
    """
    posts = Post.objects.select_related('author', 'category').all()
    categories = Category.objects.annotate(
        post_count_real=Count('posts')
    ).all()

    # 搜索
    query = request.GET.get('q', '')
    category_id = request.GET.get('category', '')

    if query:
        posts = posts.filter(
            Q(title__icontains=query) | Q(content__icontains=query)
        )
    if category_id:
        posts = posts.filter(category_id=category_id)

    # 分页
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    # 查询当前用户点赞的帖子ID列表
    liked_post_ids = []
    if request.user.is_authenticated:
        liked_post_ids = Like.objects.filter(
            user=request.user, post__isnull=False
        ).values_list('post_id', flat=True)

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'liked_post_ids': liked_post_ids,
        'query': query,
        'current_category': category_id,
    }
    return render(request, 'forum/index.html', context)


def welcome(request):
    """欢迎页面 - 未登录用户首页"""
    if request.user.is_authenticated:
        return redirect('index')
    return render(request, 'welcome.html')


# ==================== 用户认证 ====================

def register_view(request):
    """用户注册"""
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'欢迎加入校园论坛，{user.username}！')
            return redirect('index')
        else:
            messages.error(request, '注册失败，请检查输入信息。')
    else:
        form = RegisterForm()

    return render(request, 'forum/register.html', {'form': form})


def login_view(request):
    """用户登录"""
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':
        form = LoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'欢迎回来，{user.username}！')
            next_url = request.GET.get('next', 'index')
            return redirect(next_url)
        else:
            messages.error(request, '用户名或密码错误。')
    else:
        form = LoginForm()

    return render(request, 'welcome.html', {'form': form, 'show_login': True})


def logout_view(request):
    """用户注销"""
    logout(request)
    messages.info(request, '您已成功退出登录。')
    return redirect('welcome')


# ==================== 帖子相关 ====================

def post_detail(request, post_id):
    """帖子详情页"""
    post = get_object_or_404(
        Post.objects.select_related('author', 'category'),
        pk=post_id
    )
    # 增加浏览量
    post.view_count += 1
    post.save(update_fields=['view_count'])

    # 获取评论
    comments = post.comments.select_related(
        'author', 'author__profile', 'parent'
    ).all()

    # 查询当前用户点赞
    user_liked_post = False
    liked_comment_ids = []
    if request.user.is_authenticated:
        user_liked_post = Like.objects.filter(
            user=request.user, post=post
        ).exists()
        liked_comment_ids = Like.objects.filter(
            user=request.user, comment__in=comments
        ).values_list('comment_id', flat=True)

    comment_form = CommentForm()

    context = {
        'post': post,
        'comments': comments,
        'user_liked_post': user_liked_post,
        'liked_comment_ids': list(liked_comment_ids),
        'comment_form': comment_form,
    }
    return render(request, 'forum/post_detail.html', context)


@login_required
def create_post(request):
    """发布帖子"""
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, '帖子发布成功！')
            return redirect('post_detail', post_id=post.pk)
    else:
        form = PostForm()

    return render(request, 'forum/create_post.html', {'form': form})


@login_required
def edit_post(request, post_id):
    """编辑帖子"""
    post = get_object_or_404(Post, pk=post_id)
    if post.author != request.user:
        messages.error(request, '您没有权限编辑此帖子。')
        return redirect('post_detail', post_id=post_id)

    if request.method == 'POST':
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, '帖子已更新。')
            return redirect('post_detail', post_id=post_id)
    else:
        form = PostForm(instance=post)

    return render(request, 'forum/create_post.html', {
        'form': form, 'editing': True
    })


@login_required
def delete_post(request, post_id):
    """删除帖子"""
    post = get_object_or_404(Post, pk=post_id)
    if post.author != request.user:
        messages.error(request, '您没有权限删除此帖子。')
        return redirect('post_detail', post_id=post_id)

    if request.method == 'POST':
        post.delete()
        messages.success(request, '帖子已删除。')
        return redirect('index')

    return render(request, 'forum/delete_confirm.html', {'post': post})


# ==================== 分类页面 ====================

def category_posts(request, category_id):
    """按分类查看帖子"""
    category = get_object_or_404(Category, pk=category_id)
    posts = Post.objects.filter(
        category=category
    ).select_related('author').all()

    categories = Category.objects.annotate(
        post_count_real=Count('posts')
    ).all()

    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    liked_post_ids = []
    if request.user.is_authenticated:
        liked_post_ids = Like.objects.filter(
            user=request.user, post__in=page_obj
        ).values_list('post_id', flat=True)

    context = {
        'category': category,
        'page_obj': page_obj,
        'liked_post_ids': liked_post_ids,
        'categories': categories,
    }
    return render(request, 'forum/category_posts.html', context)


# ==================== 用户主页 ====================

def user_profile(request, username):
    """查看用户主页"""
    profile_user = get_object_or_404(
        User.objects.select_related('profile'),
        username=username
    )
    
    # 确保用户有profile
    profile, created = UserProfile.objects.get_or_create(user=profile_user)
    
    posts = Post.objects.filter(
        author=profile_user
    ).select_related('category').order_by('-created_at')

    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    context = {
        'profile_user': profile_user,
        'page_obj': page_obj,
    }
    return render(request, 'forum/profile.html', context)


@login_required
def edit_profile(request):
    """编辑个人资料"""
    # 确保用户有profile，如果不存在则创建
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = UserProfileForm(
            request.POST, request.FILES,
            instance=profile
        )
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, '个人资料已更新。')
            return redirect('user_profile', username=request.user.username)
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = UserProfileForm(instance=profile)

    return render(request, 'forum/edit_profile.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })


# ==================== AJAX 异步交互 ====================

@login_required
@require_POST
def like_post(request, post_id):
    """AJAX点赞帖子 - 异步交互，无需刷新页面"""
    post = get_object_or_404(Post, pk=post_id)
    like_obj = Like.objects.filter(user=request.user, post=post).first()

    if like_obj:
        like_obj.delete()
        post.like_count -= 1
        post.save(update_fields=['like_count'])
        liked = False
    else:
        Like.objects.create(user=request.user, post=post)
        post.like_count += 1
        post.save(update_fields=['like_count'])
        liked = True

        # 通知帖子作者
        if post.author != request.user:
            Notification.objects.create(
                recipient=post.author,
                sender=request.user,
                notification_type='like_post',
                post=post,
                message=f'{request.user.username} 点赞了你的帖子《{post.title}》'
            )

    return JsonResponse({
        'success': True,
        'liked': liked,
        'like_count': post.like_count,
    })


@login_required
@require_POST
def like_comment(request, comment_id):
    """AJAX点赞评论"""
    comment = get_object_or_404(Comment, pk=comment_id)
    like_obj = Like.objects.filter(user=request.user, comment=comment).first()

    if like_obj:
        like_obj.delete()
        comment.like_count -= 1
        comment.save(update_fields=['like_count'])
        liked = False
    else:
        Like.objects.create(user=request.user, comment=comment)
        comment.like_count += 1
        comment.save(update_fields=['like_count'])
        liked = True

        # 通知评论作者
        if comment.author != request.user:
            Notification.objects.create(
                recipient=comment.author,
                sender=request.user,
                notification_type='like_comment',
                post=comment.post,
                comment=comment,
                message=f'{request.user.username} 点赞了你的评论'
            )

    return JsonResponse({
        'success': True,
        'liked': liked,
        'like_count': comment.like_count,
    })


@login_required
@require_POST
def add_comment(request, post_id):
    """AJAX添加评论"""
    post = get_object_or_404(Post, pk=post_id)
    form = CommentForm(request.POST)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user

        # 处理回复
        parent_id = request.POST.get('parent_id')
        if parent_id:
            try:
                parent = Comment.objects.get(pk=parent_id)
                comment.parent = parent
            except Comment.DoesNotExist:
                pass

        comment.save()

        # 通知帖子作者
        if post.author != request.user:
            notif_type = 'reply' if comment.parent else 'comment'
            Notification.objects.create(
                recipient=post.author,
                sender=request.user,
                notification_type=notif_type,
                post=post,
                comment=comment,
                message=f'{request.user.username} {"回复了评论" if comment.parent else "评论了你的帖子"}《{post.title}》'
            )

        # 如果回复了别人，通知被回复者
        if comment.parent and comment.parent.author != request.user:
            Notification.objects.create(
                recipient=comment.parent.author,
                sender=request.user,
                notification_type='reply',
                post=post,
                comment=comment,
                message=f'{request.user.username} 回复了你的评论'
            )

        return JsonResponse({
            'success': True,
            'comment_id': comment.id,
            'author': comment.author.username,
            'content': comment.content,
            'created_at': comment.created_at.strftime('%Y-%m-%d %H:%M'),
            'parent_username': comment.parent.author.username if comment.parent else None,
            'comment_count': post.comments.count(),
        })

    return JsonResponse({'success': False, 'error': '评论内容不能为空。'})


# ==================== 通知系统 ====================

@login_required
def notifications(request):
    """查看通知列表"""
    notifs = Notification.objects.filter(
        recipient=request.user
    ).select_related('sender', 'post').order_by('-created_at')

    # 标记为已读
    unread = notifs.filter(is_read=False)
    unread.update(is_read=True)

    paginator = Paginator(notifs, 20)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    return render(request, 'forum/notifications.html', {'page_obj': page_obj})


@login_required
def unread_count(request):
    """获取未读通知数量"""
    count = Notification.objects.filter(
        recipient=request.user, is_read=False
    ).count()
    return JsonResponse({'count': count})
