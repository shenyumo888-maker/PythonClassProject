# blog/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.urls import reverse
from .models import Post
from .forms import PostForm

# 如果 comments app 有 Comment, Like 模型，我们尝试导入以在详情页显示计数
try:
    from comments.models import Comment, Like
except Exception:
    Comment = None
    Like = None


def post_list(request):
    """博客首页：已发布文章列表（分页）"""
    posts_qs = Post.objects.filter(status='published').order_by('-created_at')
    paginator = Paginator(posts_qs, 10)  # 每页10篇
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    return render(request, 'blog/post_list.html', {'page_obj': page_obj})


def post_detail(request, slug):
    """文章详情页：显示文章、评论、点赞数"""
    post = get_object_or_404(Post, slug=slug)
    comments = Comment.objects.filter(post=post).order_by('created_at') if Comment else []
    likes_count = post.likes.count() if hasattr(post, 'likes') else (Like.objects.filter(post=post).count() if Like else 0)
    user_liked = False
    if request.user.is_authenticated and Like:
        user_liked = Like.objects.filter(post=post, user=request.user).exists()
    context = {
        'post': post,
        'comments': comments,
        'likes_count': likes_count,
        'user_liked': user_liked,
    }
    return render(request, 'blog/post_detail.html', context)


@login_required
def post_create(request):
    """创建文章（登录用户）"""
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES or None)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect('blog:post_detail', slug=post.slug)
    else:
        form = PostForm()
    return render(request, 'blog/post_create.html', {'form': form})


@login_required
def post_edit(request, slug):
    """编辑文章（仅作者或 superuser）"""
    post = get_object_or_404(Post, slug=slug)
    if post.author != request.user and not request.user.is_superuser:
        return HttpResponseForbidden("你没有权限编辑此文章。")
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES or None, instance=post)
        if form.is_valid():
            form.save()
            return redirect('blog:post_detail', slug=post.slug)
    else:
        form = PostForm(instance=post)
    return render(request, 'blog/post_edit.html', {'form': form, 'post': post})


@login_required
def post_delete(request, slug):
    """删除文章（仅作者或 superuser）"""
    post = get_object_or_404(Post, slug=slug)
    if post.author != request.user and not request.user.is_superuser:
        return HttpResponseForbidden("你没有权限删除此文章。")
    if request.method == 'POST':
        post.delete()
        return redirect('blog:post_list')
    return render(request, 'blog/post_delete_confirm.html', {'post': post})