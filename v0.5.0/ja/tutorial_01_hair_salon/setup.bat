@echo off
rem setup.bat - first-run setup for this tutorial (Windows).
rem Finds Python 3.11-3.13, creates .venv, installs requirements.txt, creates .env from
rem .env.example. Safe to run again. NO_PAUSE=1 skips the final pause.
rem SETUP_PYTHON=<path to python.exe> picks a Python instead of searching for one.
rem NEXTOP_WHEEL=<path to a nextop .whl> (or the path as the first argument: setup.bat C:\dl\nextop-....whl)
rem installs that wheel in place of nextop from PyPI, to try a nextop build before it is published. Without it,
rem nextop comes from PyPI as requirements.txt pins it. A wheel is built for one Python (cp312 in its file name means
rem Python 3.12): with a wheel, setup.bat looks for that Python only, and makes .venv again if it has another one.
setlocal EnableExtensions DisableDelayedExpansion
if not "%~1"=="" set "NEXTOP_WHEEL=%~f1"
cd /d "%~dp0"
set "PYTHONPATH="
set "VIRTUAL_ENV="
set "PYTHONUTF8=1"
set "NEXTOP_EXTRAS="
set "NEEDS_NODE=0"
set "NEXT_CMD=python seed.py --reset"
set "STATUS=1"
set "WHEEL_PY="
if defined NEXTOP_WHEEL call :wheel_python "%NEXTOP_WHEEL%"
set "WANT_PY=3.11-3.13"
if defined WHEEL_PY set "WANT_PY=%WHEEL_PY%, the Python the wheel is built for"

echo ============================================================
echo  nextop Tutorial 1: hair salon booking - setup
echo  Folder: %CD%
echo ============================================================

if not exist "requirements.txt" (
    echo ERROR: requirements.txt is missing. Run setup.bat from the tutorial folder.
    goto :end
)

rem ---- 1. Python ---------------------------------------------------------
if exist ".venv\Scripts\python.exe" call :check_venv
if exist ".venv\Scripts\python.exe" goto :have_venv

call :find_python
if not defined PY goto :no_python
echo [1/4] Creating .venv with: %PY%
%PY% -m venv .venv
if errorlevel 1 goto :venv_failed
if not exist ".venv\Scripts\python.exe" goto :venv_failed
goto :venv_ready

:have_venv
echo [1/4] .venv already exists, using it.

:venv_ready
set "VPY=%CD%\.venv\Scripts\python.exe"
set "PATH=%CD%\.venv\Scripts;%PATH%"
"%VPY%" --version

rem ---- 2. Libraries ------------------------------------------------------
echo [2/4] Installing libraries from requirements.txt (the first time takes a few minutes)...
"%VPY%" -m pip install --disable-pip-version-check --upgrade pip
if errorlevel 1 goto :pip_failed
if defined NEXTOP_WHEEL goto :wheel_install
"%VPY%" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto :pip_failed
goto :libs_done

:wheel_install
if not exist "%NEXTOP_WHEEL%" goto :no_wheel
echo       nextop from the local wheel: %NEXTOP_WHEEL%
findstr /v /r /c:"^nextop" requirements.txt > ".venv\nextop_tutorial_requirements.txt"
"%VPY%" -m pip install --disable-pip-version-check "%NEXTOP_WHEEL%%NEXTOP_EXTRAS%" -r ".venv\nextop_tutorial_requirements.txt"
if errorlevel 1 goto :pip_failed

:libs_done
if not defined NEXTOP_WHEEL call :sync_nextop
if errorlevel 1 goto :pip_failed
echo       Libraries installed.

rem ---- 3. .env -----------------------------------------------------------
echo [3/4] Settings file .env
set "NEW_ENV="
if exist ".env" (
    echo       .env already exists, it was kept as it is.
) else (
    copy /y ".env.example" ".env" >nul
    echo       Created .env from .env.example.
    set "NEW_ENV=1"
)
if defined NEW_ENV call :fill_secret
echo       Names in .env - fill the EMPTY ones you need with a text editor, see README "Settings":
for /f "tokens=1 delims==" %%K in ('findstr /r /c:"^[A-Z][A-Z0-9_]*=" ".env.example"') do call :show_name %%K
echo       The default LLM is OpenAI: put your OpenAI API key in LLM_API_KEY. For another
echo       OpenAI-compatible API, set LLM_BASE_URL in .env and "model" in workers\*\worker.json.

rem ---- 4. Tools outside Python ------------------------------------------
set "NODE_MISSING=0"
if "%NEEDS_NODE%"=="1" (
    echo [4/4] Checking Node.js - the filesystem MCP server runs with npx
    where npx >nul 2>&1 && (echo       npx found.) || set "NODE_MISSING=1"
) else (
    echo [4/4] No tools outside Python needed.
)
if "%NODE_MISSING%"=="1" goto :no_node

call :read_version
set "STATUS=0"
echo.
echo ============================================================
echo  Setup OK
echo  nextop installed: %NEXTOP_VERSION%
echo ============================================================
echo  Next steps, in this folder:
echo    1. Fill .env (LLM_API_KEY is your OpenAI API key)
echo    2. .venv\Scripts\activate
echo    3. %NEXT_CMD%
echo  Then follow README.md from there.
goto :end

rem ---- helpers and error exits ------------------------------------------
:sync_nextop
rem requirements.txt pins nextop (e.g. nextop[pdf]==0.5.0). If another nextop version is installed (an older
rem one, or a wheel from an earlier run), install the pinned one in its place.
set "NEXTOP_PIN="
for /f "usebackq tokens=*" %%L in (`findstr /b /c:"nextop" requirements.txt`) do set "NEXTOP_PIN=%%L"
if not defined NEXTOP_PIN goto :eof
for /f "tokens=2 delims==" %%P in ("%NEXTOP_PIN%") do set "NEXTOP_WANT=%%P"
call :read_version
if "%NEXTOP_VERSION%"=="%NEXTOP_WANT%" goto :eof
echo       nextop installed: %NEXTOP_VERSION%; this tutorial needs %NEXTOP_WANT%, installing %NEXTOP_PIN%
"%VPY%" -m pip install --disable-pip-version-check "%NEXTOP_PIN%"
goto :eof

:read_version
set "NEXTOP_VERSION=not installed"
for /f "usebackq delims=" %%V in (`python -c "import nextop; print(nextop.__version__)" 2^>nul`) do set "NEXTOP_VERSION=%%V"
goto :eof

:fill_secret
rem A new .env gets a random APPROVE_SECRET (it signs the approve / decline links) when that line is empty.
"%VPY%" -c "import pathlib,re,secrets;p=pathlib.Path('.env');t=p.read_bytes().decode('utf-8');p.write_bytes(re.sub(r'(?m)^APPROVE_SECRET=[ ]*(?=\s|$)','APPROVE_SECRET='+secrets.token_hex(32),t).encode('utf-8'))"
if errorlevel 1 (echo       Could not fill APPROVE_SECRET; put any long random text there yourself.) else (echo       APPROVE_SECRET was filled with a random value.)
goto :eof

:show_name
findstr /r /c:"^%~1=." ".env" >nul 2>&1
if errorlevel 1 (echo         %~1  - EMPTY& goto :eof)
findstr /r /c:"^%~1=.*example" ".env" >nul 2>&1
if errorlevel 1 (echo         %~1  - has a value) else (echo         %~1  - placeholder, replace it)
goto :eof

:wheel_python
rem The Python a nextop wheel is built for, from the cp tag of its file name: nextop-0.5.0-cp312-cp312-win_amd64.whl
rem gives 3.12. A wheel without a cp tag leaves WHEEL_PY empty (any Python 3.11-3.13).
set "WHEEL_TAG="
for /f "tokens=3 delims=-" %%T in ("%~n1") do set "WHEEL_TAG=%%T"
if not defined WHEEL_TAG goto :eof
if /i "%WHEEL_TAG:~0,3%"=="cp3" set "WHEEL_PY=3.%WHEEL_TAG:~3%"
goto :eof

:python_test
rem PY_TEST: the check a Python must pass - the wheel's version when a wheel is given, else 3.11 to 3.13.
set "PY_TEST=import sys; sys.exit(0 if (3, 11) <= sys.version_info[:2] <= (3, 13) else 1)"
if defined WHEEL_PY set "PY_TEST=import sys; sys.exit(0 if sys.version.startswith('%WHEEL_PY%.') else 1)"
goto :eof

:check_venv
call :python_test
".venv\Scripts\python.exe" -c "%PY_TEST%" >nul 2>&1
if not errorlevel 1 goto :eof
echo .venv is broken or does not have Python %WANT_PY%, making it again...
rmdir /s /q ".venv"
goto :eof

:find_python
set "PY="
if defined SETUP_PYTHON call :try_python "%SETUP_PYTHON%"
if defined PY goto :eof
if defined SETUP_PYTHON (
    echo SETUP_PYTHON is set but is not a working Python %WANT_PY%: %SETUP_PYTHON%
    goto :eof
)
if defined WHEEL_PY call :try_python py -%WHEEL_PY%
if not defined PY call :try_python py -3.12
if not defined PY call :try_python py -3.13
if not defined PY call :try_python py -3.11
if not defined PY call :try_python py -3
if not defined PY call :try_python python
goto :eof

:try_python
call :python_test
%* -c "%PY_TEST%" >nul 2>&1
if not errorlevel 1 set "PY=%*"
goto :eof

:no_python
set "GET_PY=3.12"
if defined WHEEL_PY set "GET_PY=%WHEEL_PY%"
echo.
echo No Python %WANT_PY% was found on this computer.
where winget >nul 2>&1
if errorlevel 1 goto :no_winget
echo Installing Python %GET_PY% with winget...
winget install -e --id Python.Python.%GET_PY% --accept-package-agreements --accept-source-agreements
echo.
echo When the install has finished: CLOSE this window, open a NEW terminal
echo (so the new Python is found) and run setup.bat again.
goto :end

:no_winget
echo winget is not available. Install Python %GET_PY% from https://www.python.org/downloads/
echo (tick "Add python.exe to PATH"), then open a new terminal and run setup.bat again.
goto :end

:venv_failed
echo.
echo ERROR: could not create .venv with %PY%.
goto :end

:no_wheel
echo.
echo ERROR: NEXTOP_WHEEL points to a file that does not exist: %NEXTOP_WHEEL%
goto :end

:pip_failed
echo.
echo ERROR: installing the libraries failed. Check the internet connection and the messages above,
echo then run setup.bat again.
goto :end

:no_node
echo.
echo Setup NOT complete: Node.js is missing.
echo This tutorial starts the filesystem MCP server with npx, which comes with Node.js.
echo Install Node.js LTS, for example:  winget install -e --id OpenJS.NodeJS.LTS
echo then open a NEW terminal and run setup.bat again.
goto :end

:end
if not "%NO_PAUSE%"=="1" pause
endlocal & exit /b %STATUS%
