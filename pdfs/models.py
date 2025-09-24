"""
PDF搜索项目的数据模型
"""
from django.db import models
from django.urls import reverse
from django.utils import timezone
import os


class PDFDocument(models.Model):
    """PDF文档模型"""
    title = models.CharField('标题', max_length=255)
    file = models.FileField('PDF文件', upload_to='pdfs/')
    description = models.TextField('描述', blank=True, null=True)
    total_pages = models.IntegerField('总页数', default=0)
    file_size = models.BigIntegerField('文件大小(字节)', default=0)
    uploaded_at = models.DateTimeField('上传时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    is_processed = models.BooleanField('是否已处理', default=False)
    
    class Meta:
        verbose_name = 'PDF文档'
        verbose_name_plural = 'PDF文档'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        """获取PDF详情页URL"""
        return reverse('pdf_detail', kwargs={'pk': self.pk})
    
    def get_file_size_display(self):
        """格式化显示文件大小"""
        if self.file_size < 1024:
            return f"{self.file_size} B"
        elif self.file_size < 1024 * 1024:
            return f"{self.file_size / 1024:.1f} KB"
        else:
            return f"{self.file_size / (1024 * 1024):.1f} MB"
    
    def save(self, *args, **kwargs):
        """保存时自动获取文件大小和标题"""
        if self.file:
            self.file_size = self.file.size
            if not self.title:
                # 从文件名提取标题
                filename = os.path.basename(self.file.name)
                self.title = os.path.splitext(filename)[0]
        super().save(*args, **kwargs)


class PDFPage(models.Model):
    """PDF页面模型，存储每页的文本内容"""
    document = models.ForeignKey(PDFDocument, on_delete=models.CASCADE, related_name='pages')
    page_number = models.IntegerField('页码')
    text_content = models.TextField('文本内容')
    # 存储文本类型信息，用于相关度排序
    text_metadata = models.JSONField('文本元数据', default=dict, blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        verbose_name = 'PDF页面'
        verbose_name_plural = 'PDF页面'
        unique_together = ['document', 'page_number']
        ordering = ['document', 'page_number']
    
    def __str__(self):
        return f"{self.document.title} - 第{self.page_number}页"


class SearchResult(models.Model):
    """搜索结果模型，存储搜索历史和相关度"""
    page = models.ForeignKey(PDFPage, on_delete=models.CASCADE)
    query = models.CharField('搜索关键词', max_length=255)
    relevance_score = models.FloatField('相关度分数')
    match_positions = models.JSONField('匹配位置信息', default=list)
    search_date = models.DateTimeField('搜索时间', auto_now_add=True)
    
    class Meta:
        verbose_name = '搜索结果'
        verbose_name_plural = '搜索结果'
        ordering = ['-relevance_score', '-search_date']
    
    def __str__(self):
        return f"'{self.query}' 在 {self.page}"


class SynonymGroup(models.Model):
    """同义词组模型"""
    name = models.CharField('同义词组名称', max_length=100)
    words = models.JSONField('同义词列表', default=list)
    category = models.CharField('类别', max_length=50, blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        verbose_name = '同义词组'
        verbose_name_plural = '同义词组'
    
    def __str__(self):
        return self.name