/**
 * 校园论坛 - 前端交互脚本
 * 使用原生JavaScript + Fetch API 实现AJAX异步交互
 */

// 获取CSRF Token
function getCsrfToken() {
    const cookies = document.cookie.split(';');
    for (let cookie of cookies) {
        cookie = cookie.trim();
        if (cookie.startsWith('csrftoken=')) {
            return cookie.substring('csrftoken='.length);
        }
    }
    // 备用方法：从meta标签获取
    const meta = document.querySelector('meta[name="csrf-token"]');
    if (meta) return meta.content;
    // 再尝试从隐藏input获取
    const input = document.querySelector('input[name="csrfmiddlewaretoken"]');
    if (input) return input.value;
    return '';
}

/**
 * 帖子点赞/取消点赞 (AJAX)
 * @param {number} postId - 帖子ID
 */
function togglePostLike(postId) {
    const btn = document.getElementById('like-post-btn');
    if (!btn) return;

    const originalText = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span>处理中...';

    fetch(`/api/like/post/${postId}/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCsrfToken(),
            'Content-Type': 'application/json',
        },
    })
    .then(response => {
        if (!response.ok) throw new Error('网络错误');
        return response.json();
    })
    .then(data => {
        if (data.success) {
            const countSpan = document.getElementById('like-count');
            const textSpan = document.getElementById('like-text');

            if (countSpan) countSpan.textContent = data.like_count;
            if (textSpan) textSpan.textContent = data.liked ? '已点赞' : '点赞';

            if (data.liked) {
                btn.classList.remove('btn-outline-primary');
                btn.classList.add('btn-primary');
            } else {
                btn.classList.remove('btn-primary');
                btn.classList.add('btn-outline-primary');
            }
        }
    })
    .catch(error => {
        console.error('点赞失败:', error);
    })
    .finally(() => {
        btn.disabled = false;
        btn.innerHTML = originalText;
    });
}

/**
 * 评论点赞/取消点赞 (AJAX)
 * @param {number} commentId - 评论ID
 */
function toggleCommentLike(commentId) {
    fetch(`/api/like/comment/${commentId}/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCsrfToken(),
            'Content-Type': 'application/json',
        },
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            const countSpan = document.getElementById(`comment-like-count-${commentId}`);
            const icon = document.getElementById(`comment-like-icon-${commentId}`);

            if (countSpan) countSpan.textContent = data.like_count;
            if (icon) {
                if (data.liked) {
                    icon.classList.add('text-primary');
                } else {
                    icon.classList.remove('text-primary');
                }
            }
        }
    })
    .catch(error => console.error('评论点赞失败:', error));
}

/**
 * 提交评论 (AJAX) - 无需刷新页面
 * @param {Event} event - 表单提交事件
 * @param {number} postId - 帖子ID
 */
function submitComment(event, postId) {
    event.preventDefault();

    const form = document.getElementById('comment-form');
    const textarea = document.getElementById('comment-content');
    const submitBtn = form.querySelector('button[type="submit"]');

    if (!textarea.value.trim()) {
        textarea.classList.add('is-invalid');
        return;
    }
    textarea.classList.remove('is-invalid');

    const formData = new FormData(form);
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span>发表中...';

    fetch(`/api/comment/${postId}/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCsrfToken(),
        },
        body: formData,
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // 刷新页面以显示新评论
            location.reload();
        } else {
            alert(data.error || '评论发表失败');
        }
    })
    .catch(error => {
        console.error('评论失败:', error);
        alert('评论发表失败，请稍后重试。');
    })
    .finally(() => {
        submitBtn.disabled = false;
        submitBtn.innerHTML = '<i class="bi bi-send me-1"></i>发表评论';
    });
}

/**
 * 回复评论
 * @param {number} commentId - 被回复的评论ID
 * @param {string} username - 被回复的用户名
 */
function replyToComment(commentId, username) {
    const parentInput = document.getElementById('parent-id');
    const hint = document.getElementById('reply-hint');
    const cancelBtn = document.getElementById('cancel-reply');
    const textarea = document.getElementById('comment-content');

    if (parentInput) parentInput.value = commentId;
    if (hint) hint.textContent = `回复 @${username}`;
    if (cancelBtn) cancelBtn.style.display = 'inline';
    if (textarea) {
        textarea.focus();
        textarea.placeholder = `回复 @${username}...`;
    }

    // 滚动到评论框
    if (textarea) {
        textarea.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
}

/**
 * 取消回复
 */
function cancelReply() {
    const parentInput = document.getElementById('parent-id');
    const hint = document.getElementById('reply-hint');
    const cancelBtn = document.getElementById('cancel-reply');
    const textarea = document.getElementById('comment-content');

    if (parentInput) parentInput.value = '';
    if (hint) hint.textContent = '发表评论';
    if (cancelBtn) cancelBtn.style.display = 'none';
    if (textarea) {
        textarea.placeholder = '写下你的评论...';
        textarea.value = '';
    }
}

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    // 自动隐藏alert
    setTimeout(() => {
        document.querySelectorAll('.alert-dismissible').forEach(alert => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);

    // 为当前页面导航添加active样式
    const currentPath = window.location.pathname;
    document.querySelectorAll('.navbar-nav .nav-link').forEach(link => {
        const href = link.getAttribute('href');
        if (href && currentPath.startsWith(href) && href !== '/') {
            link.classList.add('active');
        }
    });
});
