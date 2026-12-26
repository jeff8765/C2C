@echo off
REM Builds the game DLL from the patched engine source in engine\c2c (the mod's own source, tag v44.BETA.8419, plus the
REM Horizons performance patches).  Uses the mod's own build tools from that repository: Tools\deps.exe unpacks the
REM Visual C++ 2003 toolkit and libraries into engine\c2c\Build\deps, Tools\FBuild.exe compiles.
REM
REM The result is engine\c2c\Build\FinalRelease\CvGameCoreDLL.dll (+ .pdb).  NOTHING is installed by this script:
REM the game keeps using Assets\CvGameCoreDLL.dll until the new DLL has been tested and copied there on purpose.
REM
REM Takes roughly 5 to 15 minutes.  Output is also written to engine\build_FinalRelease.log.

setlocal
set "HERE=%~dp0"
set "C2C_VERSION=v44.BETA.8419-hz1"
pushd "%HERE%c2c\Tools"
call _MakeDLL.bat FinalRelease build > "%HERE%build_FinalRelease.log" 2>&1
set RC=%ERRORLEVEL%
popd
if exist "%HERE%c2c\Build\FinalRelease\CvGameCoreDLL.dll" (
    echo Build finished, exit code %RC%:
    dir "%HERE%c2c\Build\FinalRelease\CvGameCoreDLL.dll" | find "CvGameCoreDLL"
) else (
    echo Build FAILED, exit code %RC% - see "%HERE%build_FinalRelease.log"
)
endlocal
