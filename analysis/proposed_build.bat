REM ============================================================================
REM PLAN FILE - proposed build.bat for the ArenaLobby reconstruction.
REM Not the final script: it assumes the recommended source layout below exists.
REM Copy to C:\serverside_re\arenalobby\ArenaLobby\build.bat when the project is
REM scaffolded, or run from analysis\ (the script then resolves ROOT as ..\).
REM
REM Recommended layout (see FRAMEWORK_SURVEY.md):
REM   <ROOT>\ArenaLobby\src\BloodLib\*.cpp|.h   <- copied from craft\CraftDaemon\src\BloodLib
REM   <ROOT>\ArenaLobby\src\ArenaLobby\*.cpp    <- new app layer, templated on craft\src\Craft
REM   <ROOT>\ArenaLobby\src\DataReader\*.cpp    <- optional, from achievement\src\DataReader
REM   <ROOT>\ArenaLobby\config\arena-lobby.config.xml
REM   <ROOT>\ArenaLobby\config\arena-lobby-iplist.xml
REM   <ROOT>\ArenaLobby\config\arena-lobby-arenalist.xml
REM   <ROOT>\ArenaLobby\data\*.xml
REM Output: <ROOT>\build\ArenaLobby.exe (+ .map), configs and data copied alongside.
REM
REM MSVC toolchain: same as every sibling (ranking/craft/postoffice/...):
REM   MSVC 14.44.35207, Windows SDK 10.0.26100.0, cl /O2 /MT /std:c++17.
REM Source-glob strategy: one cl invocation over every *.cpp under src\ (siblings
REM do exactly this), with /Fo<OUT>\\ so each object lands in build\.
REM ============================================================================
@echo off
setlocal EnableDelayedExpansion
echo [plan] proposed_build.bat - review before using as the project build.bat

if /I "%~1"=="/clean" if exist "%~dp0build" rmdir /s /q "%~dp0build"

REM --- toolchain discovery (verbatim from craft/postoffice siblings) ------------
set "MSVC=C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\MSVC\14.44.35207"
if not exist "%MSVC%\bin\Hostx64\x64\cl.exe" for /d %%m in ("C:\Program Files (x86)\Microsoft Visual Studio\2022\*\VC\Tools\MSVC\*") do if not defined MSVC2 set "MSVC2=%%~m"
if defined MSVC2 set "MSVC=%MSVC2%"
set "WININC=C:\Program Files (x86)\Windows Kits\10\Include"
for /f "delims=" %%v in ('dir /b /ad "%WININC%\10.0.*" /o-n') do if not defined SDKVER set "SDKVER=%%v"
set "UCRT=%WININC%\%SDKVER%\ucrt"
set "UM=%WININC%\%SDKVER%\um"
set "SHARED=%WININC%\%SDKVER%\shared"
set "WINLIB=C:\Program Files (x86)\Windows Kits\10\Lib\%SDKVER%"
for /d %%k in ("C:\Program Files (x86)\Windows Kits\10\bin\10.0.*") do set "KITBIN=%%k"

REM --- project paths ------------------------------------------------------------
if exist "%~dp0src" (set "ROOT=%~dp0") else (set "ROOT=%~dp0..")
set "SRC=%ROOT%ArenaLobby\src"
set "CFG=%ROOT%ArenaLobby\config"
set "DATA=%ROOT%ArenaLobby\data"
set "OUT=%ROOT%build"
if not exist "%OUT%" mkdir "%OUT%"
if not exist "%SRC%" ( echo PLAN ERROR: missing %SRC% & exit /b 1 )

set "CPPFILES="
for /r "%SRC%" %%f in (*.cpp) do set "CPPFILES=!CPPFILES! "%%f""

REM --- compile + link in one cl invocation --------------------------------------
echo [build] compiling ArenaLobby from %SRC%
"%MSVC%\bin\Hostx64\x64\cl.exe" /nologo /EHsc /std:c++17 /O2 /W3 /utf-8 /MT /Zc:wchar_t ^
  /D_CRT_SECURE_NO_WARNINGS /DUNICODE /D_UNICODE /DNOMINMAX /D_WIN32_WINNT=0x0601 ^
  /I"%MSVC%\include" /I"%UCRT%" /I"%UM%" /I"%SHARED%" ^
  /I"%SRC%\BloodLib" /I"%SRC%\ArenaLobby" /I"%SRC%\DataReader" ^
  /Fo"%OUT%\\" %CPPFILES% ^
  /Fe:"%OUT%\ArenaLobby.exe" ^
  /link /MAP:"%OUT%\ArenaLobby.map" /LIBPATH:"%MSVC%\lib\x64" ^
  /LIBPATH:"%WINLIB%\ucrt\x64" /LIBPATH:"%WINLIB%\um\x64" ^
  ws2_32.lib iphlpapi.lib odbc32.lib odbccp32.lib advapi32.lib ^
  version.lib user32.lib gdi32.lib shell32.lib shlwapi.lib ole32.lib winmm.lib
if errorlevel 1 ( echo BUILD FAILED & exit /b 1 )

REM --- optional version resource (only after the original version is recovered) --
REM if exist "%SRC%\ArenaLobby\version.rc" (
REM   "%KITBIN%\x64\rc.exe" /nologo /DUNICODE /D_UNICODE /I"%UCRT%" /I"%UM%" /I"%SHARED%" ^
REM     /I"%MSVC%\include" /fo"%OUT%\version.res" "%SRC%\ArenaLobby\version.rc"
REM )

REM --- runtime files (byte-identical production configs are the release pattern) -
if exist "%CFG%\arena-lobby.config.xml" copy /y "%CFG%\arena-lobby.config.xml" "%OUT%\" >nul
if exist "%CFG%\arena-lobby-iplist.xml" (
  if not exist "%OUT%\config" mkdir "%OUT%\config"
  copy /y "%CFG%\arena-lobby-iplist.xml" "%OUT%\config\" >nul
)
if exist "%CFG%\arena-lobby-arenalist.xml" copy /y "%CFG%\arena-lobby-arenalist.xml" "%OUT%\config\" >nul
if exist "%DATA%" (
  if not exist "%OUT%\data" mkdir "%OUT%\data"
  copy /y "%DATA%\*.xml" "%OUT%\data\" >nul
)
if exist "%ROOT%ArenaLobby.man" copy /y "%ROOT%ArenaLobby.man" "%OUT%\" >nul

REM Companion DLLs: use the *rebuilt* ABI-compatible DLLs from the closest sibling,
REM NOT the production ones (original bsConsole_sv64.dll is ABI-incompatible).
REM if exist "%~dp0..\..\postoffice\PostOfficeDaemon\bsConsole_sv64\build\bsConsole_sv64.dll" copy /y ... "%OUT%\" >nul
REM if exist "%~dp0..\..\postoffice\PostOfficeDaemon\XmlReader_sv64\build\XmlReader_sv64.dll" copy /y ... "%OUT%\" >nul

echo BUILD OK: %OUT%\ArenaLobby.exe
