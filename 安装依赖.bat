@echo off
chcp 65001 >nul
echo ========================================
echo 通义千问多模态分析工具 - 依赖安装
echo ========================================
echo.

echo 正在安装基础依赖...
pip install openai requests -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo 正在安装文档处理依赖...
pip install pdf2image python-docx openpyxl python-pptx pandas pillow -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo ========================================
echo ✓ 依赖安装完成！
echo ========================================
echo.
echo 注意：PDF转图片功能还需要安装 Poppler
echo Windows用户请从以下地址下载：
echo https://github.com/oschwartz10612/poppler-windows/releases/
echo 下载后将 bin 目录添加到系统环境变量 PATH 中
echo.
pause

