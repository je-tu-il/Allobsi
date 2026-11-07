@echo off
chcp 65001 >nul
echo [TESTS] Verification syntaxique et environnement Allobsi...
python -m py_compile "%~dp0allobsi.py"
if %ERRORLEVEL% EQU 0 (
    echo [OK] Syntax check passed.
) else (
    echo [FAIL] Syntax error in allobsi.py
    exit /b 1
)
exit /b 0
