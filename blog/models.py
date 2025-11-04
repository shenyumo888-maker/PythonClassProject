# blog/models.py
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.text import slugify
from django.urls import reverse
import itertools

User = get_user_model()

class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # 你可以按需加 published / status 字段
    published = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title}"

    def get_absolute_url(self):
        return reverse('blog:post_detail', kwargs={'slug': self.slug})

    def _generate_unique_slug(self, base):
        """
        内部方法：生成唯一 slug（如果 base 已存在则附加 -1 -2 ...）
        """
        slug_candidate = slugify(base)[:200]
        # 如果短截后变空，用 id 或时间作后备（这里用 title 的 slug）
        if not slug_candidate:
            slug_candidate = slugify(str(self.title)) or 'post'
        original = slug_candidate
        for i in itertools.count(1):
            if not Post.objects.filter(slug=slug_candidate).exclude(pk=self.pk).exists():
                return slug_candidate
            slug_candidate = f"{original}-{i}"

    def save(self, *args, **kwargs):
        # 如果 slug 为空或和 title 不符时，自动生成（也保留手工 slug）
        if not self.slug:
            self.slug = self._generate_unique_slug(self.title)
        else:
            # 若提供了 slug，仍保证唯一（避免重复）
            self.slug = slugify(self.slug)[:255]
            if Post.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                # 保证唯一性
                base = self.slug
                self.slug = self._generate_unique_slug(base)
        super().save(*args, **kwargs)
