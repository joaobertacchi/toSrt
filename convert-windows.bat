@echo off
rem Drag one or more JSON files onto this file to convert them to SRT.
where py >nul 2>nul
if errorlevel 1 goto use_python
py -3 "%~dp0convert.py" %*
goto done

:use_python
where python >nul 2>nul
if errorlevel 1 goto no_python
python "%~dp0convert.py" %*
goto done

:no_python
echo Python 3 is not installed. Download it from https://www.python.org/downloads/

:done
pause
