@echo off
chcp 65001 >nul
title Allobsi - Obsidian Course Synchronizer
echo ====================================================
echo   Allobsi - Centralisateur de cours pour Obsidian
echo ====================================================
python "%~dp0allobsi.py"
pause
