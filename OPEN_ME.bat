@echo off
cls
echo ========================================
echo    CounselPro - Auto Start
echo ========================================
echo.
echo Step 1: Starting Django Backend...
start /min cmd /c "python manage.py runserver 127.0.0.1:8000"
echo Backend starting on port 8000...
echo.
timeout /t 3 /nobreak > nul
echo Step 2: Opening Application...
start "" "http://127.0.0.1:8000/"
echo.
echo ========================================
echo Application is now running!
echo ========================================
echo.
echo Backend: http://127.0.0.1:8000/
echo Frontend: http://127.0.0.1:8000/ (opened)
echo.
echo Check bottom-right corner for backend status
echo Green dot = Backend Online
echo Red dot = Backend Offline
echo.
echo Press any key to stop backend...
pause > nul
taskkill /F /IM python.exe /T 2>nul
echo Backend stopped.