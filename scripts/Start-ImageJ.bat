@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "IJJAVA=javaw.exe"
if defined JAVA_HOME if exist "%JAVA_HOME%\bin\javaw.exe" set "IJJAVA=%JAVA_HOME%\bin\javaw.exe"
if exist "%~dp0runtime\bin\javaw.exe" set "IJJAVA=%~dp0runtime\bin\javaw.exe"
if "%IJJAVA%"=="javaw.exe" (
  where javaw.exe >nul 2>nul
  if errorlevel 1 (
    echo Java not found. Install Java 11 and set JAVA_HOME or PATH.
    pause
    exit /b 1
  )
)
rem On legacy Windows AWT, CJK menu glyphs depend on the launch encoding.
if not defined IMAGEJ_ZH_ENCODING set "IMAGEJ_ZH_ENCODING=GBK"
start "ImageJ" "%IJJAVA%" "-Dfile.encoding=%IMAGEJ_ZH_ENCODING%" -Duser.language=zh -Duser.country=CN -jar ij.jar %*
