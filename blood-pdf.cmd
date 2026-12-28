@echo off
rem blood-pdf launcher for cmd.exe / PowerShell (Windows terminal).
rem Runs the extensionless blood-pdf script in the same directory via py/python.
where py >nul 2>nul
if not errorlevel 1 goto pylaunch
python "%~dp0blood-pdf" %*
exit /b %ERRORLEVEL%
:pylaunch
py -3 "%~dp0blood-pdf" %*
exit /b %ERRORLEVEL%
