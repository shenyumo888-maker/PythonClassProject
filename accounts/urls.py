

from django.urls import path
from . import views
from django.contrib.auth import views as auth_views  # 复用Django自带登录/登出视图

urlpatterns = [
    # 登录（复用Django自带视图，指定模板）
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    # 登出（复用自带视图，登出后跳首页）
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
    # 新增：用户注册
    path('register/', views.register_view, name='register'),
    # 新增：个人资料编辑
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    # 新增：个人主页（按用户名访问）
    path('user/<str:username>/', views.user_profile, name='user_profile'),
    path('profile/', views.current_user_profile, name='current_profile'),
]