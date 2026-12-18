@echo off
cd /d "%~dp0"
set FHIR_URL=
start "" http://127.0.0.1:8000
python viewer.py
pause
