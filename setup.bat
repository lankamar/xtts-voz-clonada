@echo off
:: setup.bat — Instalación de LANKAMAR TTS (XTTS v2) en Windows.
:: Requisito: Python 3.11 (py -3.11). Uso: setup.bat        (CPU)
::                                         setup.bat cuda   (GPU NVIDIA con CUDA 11.8)
cd /d "%~dp0"
py -3.11 --version >nul 2>&1 || (echo ERROR: falta Python 3.11. & pause & exit /b 1)

echo [1/3] Creando entorno virtual venv\...
py -3.11 -m venv venv || (pause & exit /b 1)
call venv\Scripts\activate.bat
python -m pip install --upgrade pip --quiet

echo [2/3] Instalando PyTorch 2.5.1...
set "IDX=https://download.pytorch.org/whl/cpu"
if /i "%1"=="cuda" set "IDX=https://download.pytorch.org/whl/cu118"
pip install torch==2.5.1 torchaudio==2.5.1 --index-url %IDX% --quiet || (pause & exit /b 1)

echo [3/3] Instalando el resto de las dependencias...
pip install -r requirements.txt --quiet || (pause & exit /b 1)
if not exist server\speakers mkdir server\speakers

echo.
echo Listo. Copia tus muestras de voz a server\speakers\ y ejecuta start.bat
echo Usa solo tu propia voz o la de alguien que te haya dado permiso.
pause
