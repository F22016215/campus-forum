"""
上下文处理器 - 提供全局模板变量
"""
from .models import Category


def global_categories(request):
    """为所有模板提供分类列表和未读通知数"""
    categories = Category.objects.all()
    context = {
        'categories': categories,
    }
    if request.user.is_authenticated:
        from .models import Notification
        context['unread_count'] = Notification.objects.filter(
            recipient=request.user, is_read=False
        ).count()
    return context
