@echo off
echo Starting VFS Enhanced Bot System...
echo.

:: Start API Server
echo Starting API Server...
start cmd /k "cd dashboard && python api_server.py"
timeout /t 5

:: Start Bot Monitor
echo Starting Bot Monitor...
start cmd /k "python vfs_appointment_bot/enhanced_main.py -sc AO -dc BR --continuous"

echo.
echo VFS Enhanced Bot System started!
echo.
echo Dashboard: http://localhost:5000
echo Logs: Check logs/ directory
echo.
echo Press any key to stop all services...
pause
