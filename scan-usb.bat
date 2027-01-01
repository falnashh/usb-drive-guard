@echo off
setlocal EnableExtensions
cd /d "%~dp0"
set "PYTHONPATH=%~dp0src"
set "DRIVE=%~1"
set "DEFENDER="
if /i "%~2"=="--defender-scan" set "DEFENDER=--defender-scan"

echo === Removable drives ===
python -m usb_drive_guard list
if errorlevel 1 goto :end

if defined DRIVE goto :normalize

set "DRIVE="
for /f "usebackq delims=" %%D in (`python -c "from usb_drive_guard.detector import list_removable_drives as l; d=l(); print(d[0].letter if d else '')"`) do set "DRIVE=%%D"

if not defined DRIVE (
    echo.
    echo Tidak ada removable drive terdeteksi.
    goto :end
)

:normalize
set "DRIVE=%DRIVE:\=%"
echo.
echo === Scan %DRIVE% ===
python -m usb_drive_guard scan %DRIVE% %DEFENDER%

:end
echo.
if "%~1"=="" pause
endlocal
