@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul
cd /d "%~dp0"
cl /nologo /EHsc /O2 /W3 /Fe:test_pack.exe test_pack.cpp user32.lib
echo cl exit=%ERRORLEVEL%
