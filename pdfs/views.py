"""
PDF搜索项目的视图
"""
from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView
from django.views import View
from django.http import JsonResponse, HttpResponse
from django.db.models import Q
from django.contrib import messages
from django.urls import reverse_lazy
from django.core.paginator import Paginator
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
import json
import PyPDF2
import io
import os

from .models import PDFDocument, PDFPage, SearchResult, SynonymGroup
from .forms import PDFUploadForm


class PDFListView(ListView):
    """PDF文档列表视图"""
    model = PDFDocument
    template_name = 'pdfs/pdf_list.html'
    context_object_name = 'pdfs'
    paginate_by = 10
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'PDF电路图文档库'
        return context


class PDFDetailView(DetailView):
    """PDF文档详情视图"""
    model = PDFDocument
    template_name = 'pdfs/pdf_detail.html'
    context_object_name = 'pdf'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'{self.object.title} - 详情'
        return context


class PDFUploadView(CreateView):
    """PDF文件上传视图"""
    model = PDFDocument
    form_class = PDFUploadForm
    template_name = 'pdfs/pdf_upload.html'
    success_url = reverse_lazy('pdfs:pdf_list')
    
    def form_valid(self, form):
        """表单验证成功后的处理"""
        response = super().form_valid(form)
        
        # 处理PDF文件，提取文本
        try:
            self.process_pdf_file(self.object)
            messages.success(self.request, f'PDF文件 "{self.object.title}" 上传成功！')
        except Exception as e:
            messages.error(self.request, f'PDF文件上传成功，但文本提取失败：{str(e)}')
        
        return response
    
    def process_pdf_file(self, pdf_document):
        """处理PDF文件，提取文本内容"""
        try:
            with pdf_document.file.open('rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                total_pages = len(pdf_reader.pages)
                
                # 更新总页数
                pdf_document.total_pages = total_pages
                pdf_document.save(update_fields=['total_pages'])
                
                # 提取每页文本
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    text_content = page.extract_text()
                    
                    # 创建页面记录
                    PDFPage.objects.create(
                        document=pdf_document,
                        page_number=page_num,
                        text_content=text_content
                    )
                
                # 标记为已处理
                pdf_document.is_processed = True
                pdf_document.save(update_fields=['is_processed'])
                
        except Exception as e:
            print(f"处理PDF文件时出错: {e}")
            raise e


class PDFSearchView(View):
    """PDF搜索视图"""
    template_name = 'pdfs/search_results.html'
    
    def get(self, request):
        """显示搜索页面"""
        return render(request, self.template_name, {
            'title': 'PDF搜索',
            'pdfs': PDFDocument.objects.all()
        })
    
    def post(self, request):
        """处理搜索请求"""
        query = request.POST.get('query', '').strip()
        pdf_id = request.POST.get('pdf_id')
        
        if not query:
            messages.error(request, '请输入搜索关键词')
            return self.get(request)
        
        # 执行搜索
        search_results = self.perform_search(query, pdf_id)
        
        context = {
            'title': f'搜索结果 - {query}',
            'query': query,
            'results': search_results,
            'pdfs': PDFDocument.objects.all(),
            'selected_pdf_id': int(pdf_id) if pdf_id else None
        }
        
        return render(request, self.template_name, context)
    
    def perform_search(self, query, pdf_id=None):
        """执行搜索逻辑"""
        # 构建搜索条件
        search_filter = Q(text_content__icontains=query)
        
        if pdf_id:
            search_filter &= Q(document_id=pdf_id)
        
        # 搜索页面
        pages = PDFPage.objects.filter(search_filter).select_related('document')
        
        # 计算相关度并排序
        results = []
        for page in pages:
            relevance_score = self.calculate_relevance_score(page.text_content, query)
            results.append({
                'page': page,
                'relevance_score': relevance_score,
                'matches': self.find_matches(page.text_content, query)
            })
        
        # 按相关度排序
        results.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        return results[:50]  # 限制结果数量
    
    def calculate_relevance_score(self, text, query):
        """计算相关度分数"""
        text_lower = text.lower()
        query_lower = query.lower()
        
        # 基础分数：关键词出现次数
        count = text_lower.count(query_lower)
        base_score = count * 10
        
        # 位置加权：标题位置权重更高
        lines = text.split('\n')
        for i, line in enumerate(lines[:5]):  # 前5行视为标题区域
            if query_lower in line.lower():
                base_score += (5 - i) * 20
        
        return base_score
    
    def find_matches(self, text, query):
        """查找匹配位置"""
        matches = []
        text_lower = text.lower()
        query_lower = query.lower()
        
        start = 0
        while True:
            pos = text_lower.find(query_lower, start)
            if pos == -1:
                break
            
            # 提取上下文
            context_start = max(0, pos - 50)
            context_end = min(len(text), pos + len(query) + 50)
            context = text[context_start:context_end]
            
            matches.append({
                'position': pos,
                'context': context,
                'highlight_start': pos - context_start,
                'highlight_end': pos - context_start + len(query)
            })
            
            start = pos + 1
        
        return matches


@method_decorator(csrf_exempt, name='dispatch')
class SearchAPIView(View):
    """搜索API接口"""
    
    def post(self, request):
        """处理AJAX搜索请求"""
        try:
            data = json.loads(request.body)
            query = data.get('query', '').strip()
            pdf_id = data.get('pdf_id')
            
            if not query:
                return JsonResponse({'error': '搜索关键词不能为空'}, status=400)
            
            # 执行搜索
            search_view = PDFSearchView()
            results = search_view.perform_search(query, pdf_id)
            
            # 格式化结果
            formatted_results = []
            for result in results:
                formatted_results.append({
                    'page_number': result['page'].page_number,
                    'document_title': result['page'].document.title,
                    'document_id': result['page'].document.id,
                    'relevance_score': result['relevance_score'],
                    'matches': result['matches']
                })
            
            return JsonResponse({
                'success': True,
                'results': formatted_results,
                'total': len(formatted_results)
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)


class PDFPageAPIView(View):
    """PDF页面API接口"""
    
    def get(self, request, pdf_id, page_num):
        """获取PDF特定页面信息"""
        try:
            pdf_document = get_object_or_404(PDFDocument, id=pdf_id)
            page = get_object_or_404(PDFPage, document=pdf_document, page_number=page_num)
            
            return JsonResponse({
                'success': True,
                'page_number': page.page_number,
                'text_content': page.text_content,
                'document_title': pdf_document.title,
                'total_pages': pdf_document.total_pages
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=404)