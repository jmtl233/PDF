"""
PDF搜索项目的管理后台配置
"""
from django.contrib import admin
from .models import PDFDocument, PDFPage, SearchResult, SynonymGroup


@admin.register(PDFDocument)
class PDFDocumentAdmin(admin.ModelAdmin):
    """PDF文档管理"""
    list_display = ['title', 'total_pages', 'file_size', 'is_processed', 'uploaded_at']
    list_filter = ['is_processed', 'uploaded_at']
    search_fields = ['title', 'description']
    readonly_fields = ['total_pages', 'file_size', 'uploaded_at', 'updated_at']
    date_hierarchy = 'uploaded_at'
    
    fieldsets = (
        ('基本信息', {
            'fields': ('title', 'file', 'description')
        }),
        ('文件信息', {
            'fields': ('total_pages', 'file_size', 'is_processed'),
            'classes': ('collapse',)
        }),
        ('时间信息', {
            'fields': ('uploaded_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(PDFPage)
class PDFPageAdmin(admin.ModelAdmin):
    """PDF页面管理"""
    list_display = ['document', 'page_number', 'text_preview', 'created_at']
    list_filter = ['document', 'created_at']
    search_fields = ['document__title', 'text_content']
    readonly_fields = ['created_at']
    
    def text_preview(self, obj):
        """文本预览"""
        return obj.text_content[:100] + '...' if len(obj.text_content) > 100 else obj.text_content
    text_preview.short_description = '文本预览'


@admin.register(SearchResult)
class SearchResultAdmin(admin.ModelAdmin):
    """搜索结果管理"""
    list_display = ['query', 'page', 'relevance_score', 'search_date']
    list_filter = ['search_date', 'page__document']
    search_fields = ['query', 'page__document__title']
    readonly_fields = ['search_date']
    date_hierarchy = 'search_date'


@admin.register(SynonymGroup)
class SynonymGroupAdmin(admin.ModelAdmin):
    """同义词组管理"""
    list_display = ['name', 'category', 'word_count', 'created_at']
    list_filter = ['category', 'created_at']
    search_fields = ['name', 'words']
    readonly_fields = ['created_at']
    
    def word_count(self, obj):
        """同义词数量"""
        return len(obj.words) if obj.words else 0
    word_count.short_description = '同义词数量'