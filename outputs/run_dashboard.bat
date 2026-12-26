@echo off
setlocal
cd /d "%~dp0"
set "PY=C:\Users\ASUS\AppData\Local\Programs\Python\Python313\python.exe"
if not exist "%PY%" set "PY=python"
echo Starting Zippto Night Owl from: %CD%
"%PY%" -u -m streamlit run "%~dp0dashboard.py" --server.address=127.0.0.1 --server.port=8501
if errorlevel 1 echo Streamlit stopped with an error. Read the message above.
if errorlevel 1 pause
