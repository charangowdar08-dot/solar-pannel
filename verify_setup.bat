@echo off
echo Solar Panel Analyzer - Setup Verification
echo ==========================================
echo.

echo [1/4] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found! Please install Python 3.8+
    exit /b 1
) else (
    python --version
    echo [OK] Python found
)
echo.

echo [2/4] Checking Node.js installation...
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js not found! Please install Node.js 16+
    exit /b 1
) else (
    node --version
    echo [OK] Node.js found
)
echo.

echo [3/4] Checking Java installation (required for PySpark)...
java -version >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARNING] Java not found! PySpark requires Java 8+
    echo Please install Java from: https://adoptium.net/
) else (
    java -version
    echo [OK] Java found
)
echo.

echo [4/4] Checking project structure...
if exist "backend\app.py" (
    echo [OK] Backend app.py exists
) else (
    echo [ERROR] backend\app.py not found
)

if exist "backend\requirements.txt" (
    echo [OK] Backend requirements.txt exists
) else (
    echo [ERROR] backend\requirements.txt not found
)

if exist "frontend\package.json" (
    echo [OK] Frontend package.json exists
) else (
    echo [ERROR] frontend\package.json not found
)

if exist "sample_data.csv" (
    echo [OK] Sample data exists
) else (
    echo [ERROR] sample_data.csv not found
)
echo.

echo ==========================================
echo Verification complete!
echo.
echo Next steps:
echo 1. cd backend
echo 2. pip install -r requirements.txt
echo 3. cd ../frontend
echo 4. npm install (already done)
echo 5. Run start.bat to launch the app
echo.
pause
