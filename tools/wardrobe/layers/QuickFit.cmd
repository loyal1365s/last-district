@echo off
setlocal
title Forma QuickFit 1.4
echo Forma QuickFit 1.4 - Blender 4.3.2
cd /d "%~dp0"
set "APP="
if exist "%~dp0Blender\blender.exe" set "APP=%~dp0Blender\blender.exe"
if not defined APP if exist "%ProgramFiles%\Blender Foundation\Blender 4.3\blender.exe" set "APP=%ProgramFiles%\Blender Foundation\Blender 4.3\blender.exe"
if not defined APP for /f "delims=" %%B in ('where blender.exe 2^>nul') do if not defined APP set "APP=%%B"
if /I "%~nx1"=="blender.exe" set "APP=%~f1"
if not defined APP (
 echo Blender 4.3.2 required. Drag blender.exe onto QuickFit.cmd or see START.txt.
 pause
 exit /b 1
)
if not exist "Start.py" goto missing
if not exist "Thumbnails\tee.png" goto missing
if not exist "Thumbnails\ponytail01.png" goto missing
if not exist "Vazirmatn.ttf" goto missing
if not exist "Fitting.blend" goto missing
"%APP%" --factory-startup --disable-autoexec "%~dp0Fitting.blend" --python-exit-code 1 --python "%~dp0Start.py"
if errorlevel 1 pause
exit /b
:missing
echo Extract the complete ZIP before starting.
pause
