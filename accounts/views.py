from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required  # 登录保护装饰器
from django.contrib.auth.models import User
from .forms import UserRegistrationForm, ProfileEditForm, UserEditForm
from blog.models import Post  # 用于个人主页展示用户发布的文章
from django.urls import reverse


# 1. 用户注册视图
def register_view(request):
    if request.method == 'POST':
        # 直接使用修改后的 UserRegistrationForm
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()  # 自动加密密码并保存用户
            return redirect('accounts:login')  # 保存后跳登录页
    else:
        form = UserRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})



# 2. 个人资料编辑视图（需登录）
@login_required
def current_user_profile(request):
    # 获取当前登录用户的用户名，拼接个人主页URL并跳转
    return redirect('accounts:user_profile', username=request.user.username)
def profile_edit(request):
    if request.method == 'POST':
        # 分别处理用户基本信息和Profile信息
        user_form = UserEditForm(request.POST, instance=request.user)
        profile_form = ProfileEditForm(
            request.POST,
            request.FILES,  # 接收文件（头像）
            instance=request.user.profile
        )
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect('accounts:user_profile', username=request.user.username)  # 编辑后跳个人主页
    else:
        user_form = UserEditForm(instance=request.user)
        profile_form = ProfileEditForm(instance=request.user.profile)
    return render(
        request,
        'accounts/profile_edit.html',
        {'user_form': user_form, 'profile_form': profile_form}
    )

# 3. 个人主页视图（展示用户信息和发布的文章）
def user_profile(request, username):
    # 获取当前访问的用户
    user = get_object_or_404(User, username=username)
    # 获取该用户发布的所有文章，按创建时间倒序，添加分页（每页10篇）
    posts = Post.objects.filter(author=user).order_by('-created_at')
    
    # 分页逻辑（Django内置Paginator）
    from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
    paginator = Paginator(posts, 10)  # 每页10篇
    page = request.GET.get('page')
    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)  # 若page不是整数，显示第1页
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)  # 若page超出范围，显示最后一页
    
    return render(
        request,
        'accounts/user_profile.html',
        {'user': user, 'posts': posts}
    )