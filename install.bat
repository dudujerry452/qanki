@echo off
REM Install script for Terminal Anki (Windows)

echo Installing Terminal Anki...
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed
    echo Please install Python 3.6 or higher from python.org
    pause
    exit /b 1
)

python --version

REM Get installation directory
set "INSTALL_DIR=%USERPROFILE%\AppData\Local\Programs\TerminalAnki"
set "SCRIPT_DIR=%~dp0"

echo Installing to: %INSTALL_DIR%
echo.

REM Create directories
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

REM Copy files
echo Copying files...
xcopy /E /I /Y "%SCRIPT_DIR%*.py" "%INSTALL_DIR%\" >nul
xcopy /E /I /Y "%SCRIPT_DIR%decks" "%INSTALL_DIR%\decks\" >nul
if exist "%SCRIPT_DIR%coca-vocabulary-20000" xcopy /E /I /Y "%SCRIPT_DIR%coca-vocabulary-20000" "%INSTALL_DIR%\coca-vocabulary-20000\" >nul
if exist "%SCRIPT_DIR%README.md" copy /Y "%SCRIPT_DIR%README.md" "%INSTALL_DIR%\" >nul
if exist "%SCRIPT_DIR%QUICK_REFERENCE.md" copy /Y "%SCRIPT_DIR%QUICK_REFERENCE.md" "%INSTALL_DIR%\" >nul

REM Create launcher script
echo @echo off > "%INSTALL_DIR%\anki.bat"
echo cd /d "%%~dp0" >> "%INSTALL_DIR%\anki.bat"
echo python terminal_anki.py %%* >> "%INSTALL_DIR%\anki.bat"

echo.
echo Installation complete!
echo.
echo Add to PATH manually or run:
echo   %INSTALL_DIR%\anki.bat
echo.
echo To add to PATH:
echo   1. Press Win+R, type: sysdm.cpl
echo   2. Advanced tab ^> Environment Variables
echo   3. Add to PATH: %INSTALL_DIR%
echo.
pause
