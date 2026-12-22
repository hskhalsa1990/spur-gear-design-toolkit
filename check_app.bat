@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt
python -m unittest test_app_smoke -v
pause
