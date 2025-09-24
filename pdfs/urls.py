"""
PDF应用的URL配置
"""
from django.urls import path
from . import views

app_name = 'pdfs'

urlpatterns = [
    # 主页和PDF列表
    path('', views.PDFListView.as_view(), name='pdf_list'),
    
    # PDF详情页面
    path('pdf/<int:pk>/', views.PDFDetailView.as_view(), name='pdf_detail'),
    
    # PDF上传
    path('upload/', views.PDFUploadView.as_view(), name='pdf_upload'),
    
    # PDF搜索
    path('search/', views.PDFSearchView.as_view(), name='pdf_search'),
    
    # API接口
    path('api/search/', views.SearchAPIView.as_view(), name='search_api'),
    path('api/pdf/<int:pdf_id>/page/<int:page_num>/', views.PDFPageAPIView.as_view(), name='pdf_page_api'),
]