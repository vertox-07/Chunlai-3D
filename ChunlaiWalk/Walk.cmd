@echo off
setlocal
set "ENGINE=D:\ue5\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
if not exist "%ENGINE%" set "ENGINE=%ProgramFiles%\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
if not exist "%ENGINE%" (
  echo UE 5.9 not found. Open ChunlaiWalk.uproject and press Alt+P.
  pause
  exit /b 1
)
set "OPTIONS=-game -windowed -ResX=1600 -ResY=900 -NoSplash -NoLiveCoding -NoScreenMessages"
set "QUALITY=r.ScreenPercentage 100,r.AntiAliasingMethod 4,r.Nanite.MaxPixelsPerEdge 0.8,r.Shadow.Virtual.SMRT.RayCountDirectional 4,r.Shadow.Virtual.SMRT.SamplesPerRayDirectional 4,t.MaxFPS 60"
if /I "%~1"=="verify" goto verify
start "" "%ENGINE%" "%~dp0ChunlaiWalk.uproject" %OPTIONS% -ExecCmds="%QUALITY%"
exit /b
:verify
"%ENGINE%" "%~dp0ChunlaiWalk.uproject" %OPTIONS% -RenderOffscreen -unattended -nosound -seconds=15 -log=WalkCheck.log -ExecCmds="%QUALITY%,r.HighResScreenshotDelay 32,HighResShot 1600x900"
exit /b %errorlevel%
