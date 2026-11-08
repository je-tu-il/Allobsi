@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo [TESTS] Verification de la syntaxe et de l'etat Allobsi...
python -m py_compile allobsi.py
if %ERRORLEVEL% NEQ 0 (
    echo [ERREUR] Erreur de syntaxe dans allobsi.py
    exit /b 1
)
python allobsi.py status
if %ERRORLEVEL% EQU 0 (
    echo [OK] Allobsi est operationnel et pret pour publication.
    exit /b 0
) else (
    echo [ERREUR] Echec du diagnostic Allobsi.
    exit /b 1
)
