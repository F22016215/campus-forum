"""
校园论坛表单模块 - 所有用户输入场景使用Django Forms
"""
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Post, Comment, UserProfile


class RegisterForm(UserCreationForm):
    """用户注册表单 - 继承Django内置UserCreationForm"""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入邮箱地址'
        }),
        label='邮箱'
    )
    university = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入你的学校'
        }),
        label='学校'
    )
    major = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入你的专业'
        }),
        label='专业'
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'university', 'major', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': '请输入用户名'
        })
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': '请输入密码'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': '请确认密码'
        })

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            UserProfile.objects.create(
                user=user,
                university=self.cleaned_data.get('university', ''),
                major=self.cleaned_data.get('major', '')
            )
        return user


class LoginForm(AuthenticationForm):
    """登录表单 - 继承Django内置AuthenticationForm"""
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入用户名'
        }),
        label='用户名'
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入密码'
        }),
        label='密码'
    )


class PostForm(forms.ModelForm):
    """帖子发布/编辑表单"""
    class Meta:
        model = Post
        fields = ['title', 'category', 'content']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入帖子标题'
            }),
            'category': forms.Select(attrs={
                'class': 'form-select'
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 8,
                'placeholder': '请输入帖子内容，支持Markdown格式...'
            }),
        }
        labels = {
            'title': '标题',
            'category': '分类',
            'content': '内容',
        }


class CommentForm(forms.ModelForm):
    """评论表单"""
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '写下你的评论...'
            }),
        }
        labels = {
            'content': '',
        }


class UserProfileForm(forms.ModelForm):
    """用户资料编辑表单"""
    class Meta:
        model = UserProfile
        fields = ['avatar', 'bio', 'university', 'major']
        widgets = {
            'avatar': forms.FileInput(attrs={'class': 'form-control'}),
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '介绍一下自己...'
            }),
            'university': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '学校名称'
            }),
            'major': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '专业名称'
            }),
        }
        labels = {
            'avatar': '头像',
            'bio': '个人简介',
            'university': '学校',
            'major': '专业',
        }


class UserUpdateForm(forms.ModelForm):
    """用户基本信息更新表单"""
    class Meta:
        model = User
        fields = ['username', 'email']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '用户名'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': '邮箱地址'
            }),
        }
        labels = {
            'username': '用户名',
            'email': '邮箱',
        }
