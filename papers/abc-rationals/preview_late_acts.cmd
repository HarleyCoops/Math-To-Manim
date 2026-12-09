@echo off
rem Low-quality preview of the late acts (from animation 125) of the abc Mythos scene, for a defect check.
cd /d "%USERPROFILE%\Math-To-Manim\runs\mythos\20261208-024559-use-the-fable-pipeline-we-got-a-five-alarm-fire-"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
"%USERPROFILE%\Math-To-Manim\.venv\Scripts\python.exe" -m manim -ql -n 125 --media_dir media mythos_scene.py AbcTowerJourney > "%USERPROFILE%\Math-To-Manim\papers\abc-rationals\preview.log" 2> "%USERPROFILE%\Math-To-Manim\papers\abc-rationals\preview.err"
