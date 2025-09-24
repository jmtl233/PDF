@echo off
echo 启动PDF搜索系统...
cd /d "C:\Project\PDF"
call venv\Scripts\activate
echo 虚拟环境已激活
python manage.py runserver 0.0.0.0:8000
pause