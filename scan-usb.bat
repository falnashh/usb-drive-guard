@echo off
setlocal EnableExtensions
cd /d "%~dp0"
set "PYTHONPATH=%~dp0src"
set "INTERACTIVE="
set "DRIVE="
set "PATH_ARG="
set "DEFENDER="
set "YES="
set "EXITCODE=0"

if "%~1"=="" set "INTERACTIVE=1"

:parse
if "%~1"=="" goto :parsed
if /i "%~1"=="--defender-scan" set "DEFENDER=--defender-scan" & shift & goto :parse
if /i "%~1"=="--yes" set "YES=--yes" & shift & goto :parse
if /i "%~1"=="--path" goto :parse_path
if /i "%~1"=="--help" goto :usage
if /i "%~1"=="-h" goto :usage
set "DRIVE=%~1"
shift
goto :parse

:parse_path
shift
if "%~1"=="" goto :path_missing
set "PATH_ARG=%~1"
shift
goto :parse

:path_missing
echo Opsi --path membutuhkan nilai folder.
set "EXITCODE=2"
goto :end

:usage
echo Pemakaian: scan-usb.bat [DRIVE] [--defender-scan] [--yes]
echo              scan-usb.bat --path ^<folder^> [--defender-scan] [--yes]
goto :end

:parsed
if defined PATH_ARG goto :scan_path

echo === Removable drives ===
python -m usb_drive_guard list
if errorlevel 1 set "EXITCODE=1" & goto :end

if not defined DRIVE call :detect_drive
if not defined DRIVE goto :no_drive

set "DRIVE=%DRIVE:\=%"
echo.
echo === Scan %DRIVE% ===
python -m usb_drive_guard scan %DRIVE% %DEFENDER% %YES%
set "EXITCODE=%ERRORLEVEL%"
goto :end

:scan_path
echo === Scan path: %PATH_ARG% ===
python -m usb_drive_guard scan --path "%PATH_ARG%" %DEFENDER% %YES%
set "EXITCODE=%ERRORLEVEL%"
goto :end

:no_drive
echo.
echo Tidak ada removable drive terdeteksi.
set "EXITCODE=1"
goto :end

:end
echo.
if defined INTERACTIVE pause
endlocal & exit /b %EXITCODE%

:detect_drive
for /f "usebackq delims=" %%D in (`python -c "from usb_drive_guard.detector import list_removable_drives as l; d=l(); print(d[0].letter if d else '')"`) do set "DRIVE=%%D"
exit /b 0
