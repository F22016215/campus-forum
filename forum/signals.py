"""
信号处理器 - 自动创建用户扩展资料
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import UserProfile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """当用户创建时，自动创建用户资料"""
    if created:
        UserProfile.objects.create(user=instance)
