"""
种子数据管理命令 - 初始化分类、示例用户和帖子数据
用法: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from forum.models import Category, Post, Comment, UserProfile


class Command(BaseCommand):
    help = '初始化论坛种子数据（分类、示例帖子等）'

    def handle(self, *args, **kwargs):
        self.stdout.write('开始初始化种子数据...\n')

        # 1. 创建分类
        categories_data = [
            {'name': '学习交流', 'description': '课程学习、考试经验、学术讨论',
             'icon': 'bi-book', 'order': 1},
            {'name': '校园生活', 'description': '校园活动、社团招新、校园趣事',
             'icon': 'bi-building', 'order': 2},
            {'name': '技术分享', 'description': '编程技术、开源项目、IT资讯',
             'icon': 'bi-code-slash', 'order': 3},
            {'name': '求职就业', 'description': '实习招聘、面试经验、职业规划',
             'icon': 'bi-briefcase', 'order': 4},
            {'name': '跳蚤市场', 'description': '二手交易、闲置物品、求购信息',
             'icon': 'bi-cart', 'order': 5},
            {'name': '灌水闲聊', 'description': '轻松一刻、分享日常、兴趣交流',
             'icon': 'bi-chat-dots', 'order': 6},
        ]

        categories = {}
        for cat_data in categories_data:
            cat, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults=cat_data
            )
            categories[cat.name] = cat
            if created:
                self.stdout.write(f'  [+] 创建分类: {cat.name}')
            else:
                self.stdout.write(f'  [~] 分类已存在: {cat.name}')

        # 2. 创建示例用户
        users_data = [
            {'username': 'admin', 'email': 'admin@campus.edu', 'password': 'admin123',
             'university': '清华大学', 'major': '计算机科学', 'bio': '系统管理员'},
            {'username': 'zhangsan', 'email': 'zhangsan@campus.edu', 'password': 'test123',
             'university': '北京大学', 'major': '软件工程', 'bio': '热爱编程，喜欢开源'},
            {'username': 'lisi', 'email': 'lisi@campus.edu', 'password': 'test123',
             'university': '上海交通大学', 'major': '人工智能', 'bio': 'AI研究者，深度学习爱好者'},
            {'username': 'wangwu', 'email': 'wangwu@campus.edu', 'password': 'test123',
             'university': '浙江大学', 'major': '电子信息', 'bio': '嵌入式开发，物联网技术'},
            {'username': 'xiaoming', 'email': 'xiaoming@campus.edu', 'password': 'test123',
             'university': '华中科技大学', 'major': '网络工程', 'bio': '全栈开发，Python爱好者'},
        ]

        users = {}
        for user_data in users_data:
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults={
                    'email': user_data['email'],
                }
            )
            if created:
                user.set_password(user_data['password'])
                user.save()
            # 确保profile存在（处理已存在用户但没有profile的情况）
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.university = user_data['university']
            profile.major = user_data['major']
            profile.bio = user_data['bio']
            profile.save()
            if created:
                self.stdout.write(f'  [+] 创建用户: {user.username}')
            else:
                self.stdout.write(f'  [~] 更新用户: {user.username}')
            users[user.username] = user

        # 3. 创建示例帖子
        if Post.objects.count() == 0:
            sample_posts = [
                {
                    'title': 'Django框架入门教程 - 从零搭建Web应用',
                    'content': (
                        '大家好！我最近在学习Django框架，整理了一份入门教程分享给大家。\n\n'
                        '## 1. 环境准备\n'
                        '首先安装Python 3.x，然后使用pip安装Django：\n'
                        '```bash\npip install django\n```\n\n'
                        '## 2. 创建项目\n'
                        '使用django-admin创建项目：\n'
                        '```bash\ndjango-admin startproject myproject\n```\n\n'
                        '## 3. 创建应用\n'
                        'Django采用MTV架构，每个功能模块称为一个应用(app)：\n'
                        '```bash\npython manage.py startapp blog\n```\n\n'
                        '大家有什么问题可以在评论区交流！'
                    ),
                    'author': 'zhangsan',
                    'category': '技术分享',
                },
                {
                    'title': '期末考试复习资料汇总（持续更新）',
                    'content': (
                        '给大二的学弟学妹们分享一些期末复习资料：\n\n'
                        '1. **高等数学** - 重点复习微分方程和级数\n'
                        '2. **线性代数** - 重点看特征值和特征向量\n'
                        '3. **数据结构** - 树、图、排序算法是重点\n'
                        '4. **计算机网络** - TCP/IP协议栈必须掌握\n\n'
                        '有需要的同学可以私信我获取完整的复习笔记。\n'
                        '也欢迎大家在评论区分享自己的复习经验！'
                    ),
                    'author': 'lisi',
                    'category': '学习交流',
                },
                {
                    'title': '校园二手书交易帖（经济实惠）',
                    'content': (
                        '出售以下教材，都保存得很好：\n\n'
                        '- 《算法导论》原版 - 20元\n'
                        '- 《计算机网络：自顶向下方法》 - 15元\n'
                        '- 《深入理解计算机系统》 - 25元\n'
                        '- 《Python编程：从入门到实践》 - 10元\n'
                        '- 《数据库系统概念》 - 15元\n\n'
                        '全部打包80元！联系方式：微信 same_as_username'
                    ),
                    'author': 'wangwu',
                    'category': '跳蚤市场',
                },
                {
                    'title': '2024互联网大厂秋招经验分享',
                    'content': (
                        '刚刚结束秋招，分享一些经验：\n\n'
                        '**前期准备**\n'
                        '- 刷LeetCode至少150题，重点：二叉树、动态规划、贪心\n'
                        '- 复习操作系统、计算机网络、数据库基础\n'
                        '- 准备一个拿得出手的项目（建议用Django/Spring Boot）\n\n'
                        '**面试过程**\n'
                        '一共参加了字节、腾讯、阿里、美团的面试：\n'
                        '- 字节：3轮技术 + 1轮HR\n'
                        '- 腾讯：4轮技术 + 1轮HR\n'
                        '- 阿里：2轮技术 + 1轮交叉 + 1轮HR\n'
                        '- 美团：3轮技术 + 1轮HR\n\n'
                        '最终拿到了字节和腾讯的offer！大家有什么问题可以问我~'
                    ),
                    'author': 'zhangsan',
                    'category': '求职就业',
                },
                {
                    'title': 'Python vs Java - 哪个更适合Web后端开发？',
                    'content': (
                        '最近在技术选型，想和大家讨论一下：\n\n'
                        '## Python (Django/Flask)\n'
                        '- 优点：开发效率高，语法简洁，生态丰富（AI相关尤其强）\n'
                        '- 缺点：性能相对较低，GIL限制\n\n'
                        '## Java (Spring Boot)\n'
                        '- 优点：性能好，类型安全，企业级应用首选\n'
                        '- 缺点：开发效率较低，配置繁琐\n\n'
                        '个人认为对于中小型项目和学习用途，Python+Django是最佳选择。\n'
                        '大家怎么看？欢迎讨论！'
                    ),
                    'author': 'xiaoming',
                    'category': '技术分享',
                },
                {
                    'title': '本周六篮球赛报名！',
                    'content': (
                        '计算机学院 vs 电子信息学院\n\n'
                        '时间：本周六下午2:00\n'
                        '地点：综合体育馆\n\n'
                        '欢迎同学们来观战加油！💪🏀\n\n'
                        '参赛同学请在此帖下回复报名，自带球鞋和运动服。'
                    ),
                    'author': 'lisi',
                    'category': '校园生活',
                },
            ]

            for post_data in sample_posts:
                post = Post.objects.create(
                    title=post_data['title'],
                    content=post_data['content'],
                    author=users[post_data['author']],
                    category=categories[post_data['category']],
                )
                self.stdout.write(f'  [+] 创建帖子: {post.title}')

        # 4. 更新分类帖子计数
        for cat in categories.values():
            cat.post_count = Post.objects.filter(category=cat).count()
            cat.save()

        # 5. 更新用户帖子计数
        for user in users.values():
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.post_count = Post.objects.filter(author=user).count()
            profile.save()

        self.stdout.write('\n[OK] 种子数据初始化完成！')
        self.stdout.write('\n测试账号：')
        self.stdout.write('  管理员: admin / admin123')
        self.stdout.write('  普通用户: zhangsan / test123')
        self.stdout.write('  普通用户: lisi / test123')
