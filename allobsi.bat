@echo off
chcp 65001 > nul
title Allobsi - Centralisation et Compatibilite Obsidian
cd /d "%~dp0"
python allobsi.py %*
if "%1"=="" pause
