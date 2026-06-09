from django.apps import AppConfig


class ForumConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'forum'
    verbose_name = '校园论坛'

    def ready(self):
        # 导入signals模块以注册信号处理器
        import forum.signals
