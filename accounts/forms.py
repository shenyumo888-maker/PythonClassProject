from django import forms
from django.contrib.auth.models import User
from .models import Profile
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.password_validation import validate_password, NumericPasswordValidator
from django.core.exceptions import ValidationError

# 用户注册表单
class UserRegistrationForm(UserCreationForm):
     email = forms.EmailField(label='邮箱', required=True)
     first_name = forms.CharField(label='姓名', max_length=30, required=False)

     class Meta:
        model = User
        # 字段顺序：用户名、邮箱、姓名、密码1、密码2（Django 自带密码字段）
        fields = ['username', 'email', 'first_name', 'password1', 'password2']

     def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 中文标签
        self.fields['password1'].label = '密码'
        self.fields['password2'].label = '重复密码'

     def clean_password1(self):
        password1 = self.cleaned_data.get('password1')
        if len(password1) < 6:
            raise ValidationError('密码长度不能少于6位')
        if len(password1) > 20:
            raise ValidationError('密码长度不能超过20位')
        
        try:
            validate_password(password1, self.instance)
        except ValidationError as e:
            raise ValidationError(e) 
        
        return password1 

# 2. 个人资料编辑表单（含用户基本信息+头像）
class ProfileEditForm(forms.ModelForm):
     # 给每个字段自定义中文label
     avatar = forms.ImageField(label='头像', required=False)  # required=False 表示可选上传
     bio = forms.CharField(label='个人简介', widget=forms.Textarea(attrs={'rows': 3}), required=False)

     class Meta:
        model = Profile
        fields = ['avatar', 'bio']  # avatar是头像（ImageField），bio是个人简介（TextField）

# 3. 用户信息编辑表单
class UserEditForm(forms.ModelForm):
     class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']