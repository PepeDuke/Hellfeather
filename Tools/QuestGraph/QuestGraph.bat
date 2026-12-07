@echo off
rem Builds Hellfeather headless, plays the quests through with the game's own
rem code, writes quests.json / quests.js and opens the quest graph.
rem Pass -NoBuild to reuse the last build, -NoOpen to skip opening the page.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0generate.ps1" %*
if errorlevel 1 (
    echo.
    echo Quest graph failed with code %errorlevel%.
    pause
)
