@echo off
rem Continue the abc Mythos run from its stage files (codegen reply joined, then checks, render, paper).
cd /d "%USERPROFILE%\Math-To-Manim"
set "CLAUDE_CONFIG_DIR=%USERPROFILE%\.claude-personal"
set ANTHROPIC_API_KEY=
set CLAUDE_CODE_MAX_OUTPUT_TOKENS=64000
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
".venv\Scripts\python.exe" papers\abc-rationals\resume_mythos.py "runs\mythos\20261208-024559-use-the-fable-pipeline-we-got-a-five-alarm-fire-" > papers\abc-rationals\mythos_resume2.log 2> papers\abc-rationals\mythos_resume2.err
