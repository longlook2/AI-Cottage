@echo off
setlocal
pushd "%~dp0" || exit /b 1
python -B -c "import sys;sys.exit(sys.version_info[:2]!=(3,14))" >nul 2>&1
if errorlevel 1 (
    py -3.14 -B -X utf8 launch.py %*
) else (
    python -B -X utf8 launch.py %*
)
set "rc=%errorlevel%"
popd
if "%rc%"=="0" exit /b 0
echo Check Python 3.14 and Tcl/Tk. See README.md.
if /i not "%~1"=="--check" pause
exit /b %rc%
