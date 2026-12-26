@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul 2>nul
cd /d "%~dp0"
cl /nologo /EHsc /O2 /W3 /D_CRT_SECURE_NO_WARNINGS /Fe:lz_eval.exe lz_eval.cpp
echo cl exit=%ERRORLEVEL%
