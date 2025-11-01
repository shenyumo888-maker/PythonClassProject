# blog/forms.py
from django import forms
from .models import Post

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'content', 'status']  # 如果你有 cover_image, 可把它加入
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '文章标题'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 12, 'placeholder': '在这里写文章内容...'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }