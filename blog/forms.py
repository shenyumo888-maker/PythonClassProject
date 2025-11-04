# blog/forms.py
from django import forms
from .models import Post

class PostForm(forms.ModelForm):
    # 可选择让用户自定义 slug（非必填）
    slug = forms.CharField(max_length=255, required=False, help_text='可选：自定义 URL 部分（英文字母、数字、-）')

    class Meta:
        model = Post
        fields = ['title', 'slug', 'content', 'published']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'slug': forms.TextInput(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 10}),
        }
