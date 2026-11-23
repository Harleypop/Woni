@echo off
rem ==========================================================================
rem  Shark Downloader - gera Shark Downloader.exe e o pacote para distribuir (.rar)
rem  Requisitos: Windows 10/11, Python 3.10+ no PATH (marque "Add to PATH").
rem  Uso: clique duas vezes neste arquivo, ou rode "build.bat" no cmd.
rem       build.bat sem-deno   -> não inclui o deno.exe (o YouTube pode falhar)
rem ==========================================================================
setlocal EnableExtensions
cd /d "%~dp0"
set "RAIZ=%~dp0"
set "PACOTE=%RAIZ%dist\Shark Downloader"
set "BAIXAR=%RAIZ%build\baixados"

echo.
echo [1/5] Instalando/atualizando yt-dlp, pywebview e PyInstaller...
python -m pip install --upgrade pip >nul
python -m pip install --upgrade -r "%RAIZ%requirements.txt" || goto :erro

echo.
echo [2/5] Gerando Shark Downloader.exe...
rem --add-data com caminho ABSOLUTO: o --specpath muda a pasta base dos caminhos relativos.
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name "Shark Downloader" ^
  --icon "%RAIZ%icone.ico" ^
  --add-data "%RAIZ%index.html;." ^
  --add-data "%RAIZ%icone.ico;." ^
  --collect-submodules yt_dlp ^
  --collect-all yt_dlp_ejs ^
  --collect-submodules telethon ^
  --hidden-import cryptg ^
  --hidden-import pystray._win32 ^
  --specpath "%RAIZ%build" --workpath "%RAIZ%build\work" --distpath "%RAIZ%build\exe" ^
  "%RAIZ%baixador.py" || goto :erro

echo.
echo [3/5] Conferindo ffmpeg.exe e ffprobe.exe (build "essentials")...
if not exist "%BAIXAR%" mkdir "%BAIXAR%"
if not exist "%RAIZ%ffmpeg\ffmpeg.exe" (
  echo     baixando ffmpeg essentials pelo espelho no GitHub, cerca de 100 MB, sem barra de progresso...
  powershell -NoProfile -ExecutionPolicy Bypass -Command "$ProgressPreference='SilentlyContinue'; $r = Invoke-RestMethod 'https://api.github.com/repos/GyanD/codexffmpeg/releases/latest'; $a = $r.assets | Where-Object { $_.name -like '*essentials_build.zip' } | Select-Object -First 1; Invoke-WebRequest $a.browser_download_url -OutFile '%BAIXAR%\ffmpeg.zip'" || (
    echo     GitHub falhou, tentando gyan.dev, que costuma ser lento...
    curl -L --fail -o "%BAIXAR%\ffmpeg.zip" "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip" || goto :erro
  )
  if exist "%BAIXAR%\ffmpeg" rmdir /s /q "%BAIXAR%\ffmpeg"
  mkdir "%BAIXAR%\ffmpeg"
  tar -xf "%BAIXAR%\ffmpeg.zip" -C "%BAIXAR%\ffmpeg" || goto :erro
  if not exist "%RAIZ%ffmpeg" mkdir "%RAIZ%ffmpeg"
  for /r "%BAIXAR%\ffmpeg" %%F in (ffmpeg*.exe ffprobe*.exe) do copy /y "%%F" "%RAIZ%ffmpeg\" >nul
)
if not exist "%RAIZ%ffmpeg\ffprobe.exe" goto :erro

echo.
echo [4/5] Conferindo deno.exe (o YouTube exige um runtime de JavaScript)...
if /i "%~1"=="sem-deno" goto :montar
if not exist "%RAIZ%ffmpeg\deno.exe" (
  echo     baixando deno...
  curl -L --fail -o "%BAIXAR%\deno.zip" "https://github.com/denoland/deno/releases/latest/download/deno-x86_64-pc-windows-msvc.zip" || goto :erro
  tar -xf "%BAIXAR%\deno.zip" -C "%RAIZ%ffmpeg" || goto :erro
)

:montar
echo.
echo [5/5] Montando a pasta e compactando...
if exist "%PACOTE%" rmdir /s /q "%PACOTE%"
mkdir "%PACOTE%"
copy /y "%RAIZ%build\exe\Shark Downloader.exe" "%PACOTE%\" >nul
copy /y "%RAIZ%ffmpeg\ffmpeg.exe" "%PACOTE%\" >nul
copy /y "%RAIZ%ffmpeg\ffprobe.exe" "%PACOTE%\" >nul
if /i not "%~1"=="sem-deno" copy /y "%RAIZ%ffmpeg\deno.exe" "%PACOTE%\" >nul

set "RAR="
if exist "%ProgramFiles%\WinRAR\Rar.exe" set "RAR=%ProgramFiles%\WinRAR\Rar.exe"
if exist "%ProgramFiles(x86)%\WinRAR\Rar.exe" set "RAR=%ProgramFiles(x86)%\WinRAR\Rar.exe"
pushd "%RAIZ%dist"
if exist "Shark Downloader.rar" del "Shark Downloader.rar"
if exist "Shark Downloader.zip" del "Shark Downloader.zip"
if defined RAR (
  "%RAR%" a -r -m5 "Shark Downloader.rar" "Shark Downloader" >nul || (popd & goto :erro)
  echo.
  echo Pronto: dist\Shark Downloader.rar
) else (
  echo     WinRAR nao encontrado: gerando .zip no lugar do .rar.
  tar -a -c -f "Shark Downloader.zip" "Shark Downloader" || (popd & goto :erro)
  echo.
  echo Pronto: dist\Shark Downloader.zip
)
popd
echo Pasta: dist\Shark Downloader
echo.
pause
exit /b 0

:erro
echo.
echo *** Algo deu errado. Veja a mensagem acima. ***
pause
exit /b 1
