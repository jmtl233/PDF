"""
PDF搜索项目的表单
"""
from django import forms
from .models import PDFDocument


class PDFUploadForm(forms.ModelForm):
    """PDF文件上传表单"""
    
    class Meta:
        model = PDFDocument
        fields = ['title', 'file', 'description']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入PDF文档标题'
            }),
            'file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '请输入PDF文档描述（可选）'
            })
        }
        labels = {
            'title': '文档标题',
            'file': 'PDF文件',
            'description': '文档描述'
        }
    
    def clean_file(self):
        """验证上传的文件"""
        file = self.cleaned_data.get('file')
        
        if file:
            # 检查文件扩展名
            if not file.name.lower().endswith('.pdf'):
                raise forms.ValidationError('只能上传PDF文件')
            
            # 检查文件大小（限制为50MB）
            if file.size > 50 * 1024 * 1024:
                raise forms.ValidationError('文件大小不能超过50MB')
        
        return file


class PDFSearchForm(forms.Form):
    """PDF搜索表单"""
    query = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入搜索关键词，如：油门踏板、挂车控制模块等',
            'autocomplete': 'off'
        }),
        label='搜索关键词'
    )
    
    pdf_document = forms.ModelChoiceField(
        queryset=PDFDocument.objects.all(),
        required=False,
        empty_label='搜索所有文档',
        widget=forms.Select(attrs={
            'class': 'form-control'
        }),
        label='选择文档'
    )