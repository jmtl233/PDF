# PDF电路图搜索系统

这是一个基于Django的PDF电路图文档搜索系统，支持PDF文件上传、文本提取、智能搜索和在线预览功能。

## 功能特性

### 核心功能
- ✅ **PDF文件管理**：支持PDF文件上传、列表展示、详情页面
- ✅ **智能搜索**：关键词全文搜索，支持中英文
- ✅ **相关度排序**：按重要性排列搜索结果（元件标题 > 元件描述/表格 > 普通文本）
- ✅ **精确定位**：搜索结果直接跳转到PDF中的匹配位置
- ✅ **在线预览**：集成PDF.js，支持缩放、翻页、移动等功能

### 扩展功能
- 🔄 **文本提取**：自动提取PDF文本内容用于搜索
- 📝 **搜索历史**：记录搜索结果和相关度
- 🏷️ **同义词支持**：支持同义词搜索扩展
- 📱 **响应式设计**：支持多种设备访问

## 技术架构

- **后端框架**：Django 5.0.11
- **数据库**：SQLite（开发）/ PostgreSQL（生产）
- **前端技术**：Bootstrap 5.3 + PDF.js
- **PDF处理**：PyPDF2
- **部署方式**：Docker（可选）

## 安装部署

### 环境要求
- Python 3.8+
- pip
- Windows/Linux/MacOS

### 快速启动

1. **克隆项目**
```bash
cd C:\Project\PDF
```

2. **创建虚拟环境**
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **数据库迁移**
```bash
python manage.py migrate
```

5. **创建超级用户**
```bash
python manage.py createsuperuser
```

6. **启动服务器**
```bash
python manage.py runserver 0.0.0.0:8000
```

或者直接双击 `start_server.bat` 文件启动。

### 访问系统

- **前台系统**：http://localhost:8000
- **管理后台**：http://localhost:8000/admin
  - 用户名：admin
  - 密码：admin

## 使用说明

### 1. 上传PDF文档
1. 访问首页，点击"上传新PDF"
2. 填写文档标题和描述
3. 选择PDF文件（最大50MB）
4. 点击上传，系统会自动提取文本内容

### 2. 搜索文档
1. 在首页搜索框或专门的搜索页面输入关键词
2. 可选择搜索特定文档或所有文档
3. 搜索结果按相关度排序显示
4. 点击"查看详情"跳转到PDF查看器

### 3. PDF查看器功能
- **页面控制**：上一页/下一页、页码跳转
- **缩放功能**：放大/缩小、适应宽度/页面
- **搜索定位**：在PDF中搜索并高亮显示匹配结果
- **结果导航**：在多个搜索结果间跳转

### 4. 常用搜索词
- 油门踏板 / Accelerator Pedal / APS
- 挂车控制模块
- ECU / 发动机控制单元
- 传感器 / Sensor
- 继电器 / Relay
- 保险丝 / Fuse
- 线束 / Harness
- 接插件 / Connector

## 项目结构

```
pdf_search_project/
├── manage.py                 # Django管理脚本
├── requirements.txt          # 项目依赖
├── start_server.bat         # 启动脚本
├── README.md                # 项目说明
├── pdf_search_project/      # 主项目配置
│   ├── settings.py          # Django设置
│   ├── urls.py              # 主URL配置
│   └── wsgi.py              # WSGI配置
├── pdfs/                    # PDF管理应用
│   ├── models.py            # 数据模型
│   ├── views.py             # 视图处理
│   ├── forms.py             # 表单定义
│   ├── urls.py              # URL配置
│   ├── admin.py             # 管理后台
│   └── migrations/          # 数据库迁移
├── templates/               # 模板文件
│   ├── base.html            # 基础模板
│   └── pdfs/                # PDF应用模板
├── static/                  # 静态文件
├── media/                   # 媒体文件（上传的PDF）
└── venv/                    # 虚拟环境
```

## 开发说明

### 数据模型
- **PDFDocument**：PDF文档信息
- **PDFPage**：PDF页面文本内容
- **SearchResult**：搜索结果和相关度
- **SynonymGroup**：同义词组

### API接口
- `POST /api/search/`：搜索API
- `GET /api/pdf/{id}/page/{num}/`：获取页面信息

### 扩展功能
- 同义词搜索：可在管理后台配置同义词组
- 文档问答：基于检索增强生成(RAG)的问答功能（待开发）
- 批量上传：支持多文件同时上传（待开发）

## 故障排除

### 常见问题

1. **PDF文本提取失败**
   - 检查PDF文件是否损坏
   - 确认PDF包含可提取的文本内容
   - 查看日志文件了解具体错误

2. **搜索结果不准确**
   - 尝试使用更精确的关键词
   - 检查是否存在同义词需要配置
   - 查看PDF文本提取是否正确

3. **PDF.js加载失败**
   - 检查网络连接
   - 确认PDF文件完整性
   - 清除浏览器缓存

### 日志查看
```bash
# 查看Django日志
python manage.py runserver --verbosity=2

# 查看错误详情
python manage.py shell
```

## 更新日志

### v1.0.0 (2024-09-24)
- ✅ 完成基础PDF上传和管理功能
- ✅ 实现PDF文本提取
- ✅ 完成智能搜索和相关度排序
- ✅ 集成PDF.js在线预览
- ✅ 实现搜索结果精确定位
- ✅ 完成响应式用户界面

## 技术支持

如有问题，请查看：
1. 项目文档和README
2. Django官方文档
3. PDF.js官方文档

## 许可证

本项目采用MIT许可证。