@echo off
setlocal EnableDelayedExpansion
echo ======================================
echo   Python Auto Installer Script
echo ======================================
echo.

:: ==============================
:: CHECK PYTHON

:: ==============================

echo Checking Python...



python --version >nul 2>&1

if errorlevel 1 (

    echo Python NOT found. Installing latest Python via winget...

    echo.



    winget install -e python3 --accept-package-agreements --accept-source-agreements



    echo.

    echo Python installed.

    echo IMPORTANT: Please CLOSE this window and reopen it.

    pause

    exit /b 1

)



echo Python found.

echo.



:: ==============================

:: CHECK PIP

:: ==============================

echo Checking pip...



python -m pip --version >nul 2>&1

if errorlevel 1 (

    echo pip not found. Installing pip via ensurepip...

    python -m ensurepip --upgrade

)



echo Upgrading pip...

python -m pip install --upgrade pip

echo.



:: ==============================

:: INSTALL PACKAGES

:: ==============================

call :CheckPackage pyautogui pyautogui

call :CheckPackage pytest pytest

call :CheckPackage bs4 beautifulsoup4

call :CheckPackage playwright playwright

call :CheckPackage pytest_playwright pytest-playwright

call :CheckPackage selenium selenium

call :CheckPackage pytest_html pytest-html

call :CheckPackage matplotlib matplotlib

call :CheckPackage pytest_repeat pytest-repeat

call :CheckPackage PySide6 PySide6

call :CheckPackage psutil psutil

call :CheckPackage allure_pytest allure-pytest



echo.

echo ==============================

echo Installing Playwright browsers...

echo ==============================

python -m playwright install



echo.

echo DONE! All dependencies installed successfully.

pause

exit /b





:: ==============================

:: FUNCTION: CHECK & INSTALL PACKAGE

:: ==============================

:CheckPackage

set MODULE=%1

set PACKAGE=%2



echo Checking %MODULE%...



python -c "import %MODULE%" >nul 2>&1



if errorlevel 1 (

    echo Installing %PACKAGE%...

    python -m pip install %PACKAGE%

) else (

    echo %MODULE% already installed.

)

echo.

exit /b