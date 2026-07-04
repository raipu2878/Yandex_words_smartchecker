@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion
title Yandex Smart Checker - Подготовка

echo ==================================================
echo   YANDEX SMART CHECKER - подготовка к установке
echo ==================================================
echo.

cd /d "%~dp0"

set MIN_MAJOR=3
set MIN_MINOR=8
set PY_URL=https://www.python.org/ftp/python/3.12.4/python-3.12.4-amd64.exe
set PY_INSTALLER=%TEMP%\python_smartchecker_installer.exe
set PYCMD=

REM ---------- 1. Ищем python в PATH ----------
set SYS_PY_VER=
where python >nul 2>nul
if %errorlevel%==0 (
    for /f "tokens=2 delims= " %%v in ('python --version 2^>^&1') do set SYS_PY_VER=%%v
)

if not defined SYS_PY_VER (
    where py >nul 2>nul
    if !errorlevel!==0 (
        for /f "tokens=2 delims= " %%v in ('py -3 --version 2^>^&1') do set SYS_PY_VER=%%v
    )
)

if not defined SYS_PY_VER (
    echo [!] Python на компьютере не найден.
    goto :install_fresh_python
)

REM ---------- 2. Python найден - проверяем версию ----------
for /f "tokens=1,2 delims=." %%a in ("%SYS_PY_VER%") do (
    set SYS_MAJOR=%%a
    set SYS_MINOR=%%b
)

echo [OK] Найден Python версии %SYS_PY_VER%

set VERSION_OK=1
if %SYS_MAJOR% LSS %MIN_MAJOR% set VERSION_OK=0
if %SYS_MAJOR%==%MIN_MAJOR% if %SYS_MINOR% LSS %MIN_MINOR% set VERSION_OK=0

if "%VERSION_OK%"=="1" (
    echo [OK] Эта версия подходит для работы программы.
    set PYCMD=python
    goto :run_installer
)

REM ---------- 3. Версия слишком старая - предупреждаем и ставим рядом новую ----------
echo.
echo [!] У вас установлен Python %SYS_PY_VER% - это довольно старая версия,
echo     с ней возможны сбои в работе программы.
echo     Сейчас рядом будет установлена свежая версия Python 3.12 -
echo     она НЕ заменит и не удалит вашу текущую версию Python,
echo     ваши другие программы на Python продолжат работать как раньше.
echo     Специально для Yandex Smart Checker будет использоваться именно она.
echo.

:install_fresh_python
echo [*] Скачиваю установщик Python 3.12 (нужен интернет, займёт минуту)...
powershell -NoProfile -Command "try { Invoke-WebRequest -Uri '%PY_URL%' -OutFile '%PY_INSTALLER%' -UseBasicParsing } catch { exit 1 }"

if not exist "%PY_INSTALLER%" (
    echo [X] Не удалось скачать Python автоматически. Проверьте интернет-соединение.
    echo     Либо скачайте и установите Python вручную с сайта https://www.python.org/downloads/
    echo     ^(не забудьте поставить галочку "Add python.exe to PATH"^) и запустите этот файл заново.
    pause
    exit /b 1
)

echo [*] Устанавливаю Python 3.12 (тихая установка, подождите)...
if not defined SYS_PY_VER (
    REM Python вообще не был установлен - можно спокойно прописать его в PATH
    "%PY_INSTALLER%" /quiet InstallAllUsers=0 PrependPath=1 Include_pip=1 Include_test=0
) else (
    REM Уже есть другая версия - НЕ трогаем системный PATH, чтобы не сломать
    REM другие программы пользователя, зависящие от старой версии
    "%PY_INSTALLER%" /quiet InstallAllUsers=0 PrependPath=0 Include_pip=1 Include_test=0
)

del "%PY_INSTALLER%" >nul 2>nul
timeout /t 3 /nobreak >nul

REM ---------- 4. Находим exe свежеустановленного Python ----------
if not defined SYS_PY_VER (
    where python >nul 2>nul
    if !errorlevel!==0 set PYCMD=python
)

if not defined PYCMD (
    for /d %%d in ("%LocalAppData%\Programs\Python\Python31*") do (
        if exist "%%d\python.exe" set PYCMD="%%d\python.exe"
    )
)

if not defined PYCMD (
    echo [X] Python установлен, но программа не смогла найти его автоматически.
    echo     Перезапустите компьютер и запустите этот файл ещё раз.
    pause
    exit /b 1
)

echo [OK] Будет использован: %PYCMD%

:run_installer
echo.
echo [*] Запускаю установщик Yandex Smart Checker...
echo.

if exist "%~dp0YandexSmartChecker_Установщик.py" (
    %PYCMD% "%~dp0YandexSmartChecker_Установщик.py"
) else (
    echo [X] Не найден файл YandexSmartChecker_Установщик.py
    echo     Он должен лежать в той же папке, что и этот файл.
    pause
    exit /b 1
)

endlocal
