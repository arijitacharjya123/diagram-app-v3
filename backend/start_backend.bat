@echo off
echo Starting Backend Server with Authentication...
echo.

REM Set the Gemini API Key
set GEMINI_API_KEY=AIzaSyBDI0MSfW86wyaKXSCLF-JyNaL8f4bw-Lw

REM Add Graphviz to PATH (check common installation locations)
set PATH=%PATH%;C:\Program Files\Graphviz\bin;C:\Program Files (x86)\Graphviz\bin;%LOCALAPPDATA%\Programs\Graphviz\bin

REM Navigate to backend directory
cd /d "%~dp0"

REM Start the backend server
echo Backend starting on http://localhost:8080
echo Press Ctrl+C to stop the server
echo.
py main_auth.py

pause
