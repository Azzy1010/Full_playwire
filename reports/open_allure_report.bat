@echo off
setlocal

set RESULTS_DIR=D:\playwire\Full_playwire\reports\allure-results
set REPORT_DIR=D:\playwire\Full_playwire\reports\allure-report
set PORT=8000

echo Generating Allure report...
call allure generate --clean -o "%REPORT_DIR%" "%RESULTS_DIR%"

if not exist "%REPORT_DIR%\index.html" (
    echo Report generation failed - check the output above.
    pause
    exit /b 1
)

cd /d "%REPORT_DIR%"

echo Starting local server on port %PORT%...
start "" http://localhost:%PORT%

timeout /t 1 /nobreak >nul

python -m http.server %PORT%

endlocal
