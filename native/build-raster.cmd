@echo off
setlocal
set "OUT=%~dp0"
for /f "usebackq tokens=*" %%V in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "DEV=%%V"
if not defined DEV exit /b 1
call "%DEV%\VC\Auxiliary\Build\vcvars64.bat" >nul
cl /nologo /std:c++17 /EHsc /O2 /MT /W4 /LD "%OUT%raster.cpp" /link /Brepro /OUT:"%OUT%raster.dll" d3d9.lib user32.lib
exit /b %errorlevel%
