@echo off
REM Launch the application on port 7861
cd /d "%~dp0"
call venv\Scripts\activate
set GRADIO_SERVER_PORT=7861
python frontend\app.py
