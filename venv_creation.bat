@echo off
echo [1/3] Creating virtual environment...
python -m venv venv

echo [2/3] Activating venv and upgrading pip...
call venv\Scripts\activate && python -m pip install --upgrade pip

echo [3/3] Installing requirements...
if exist requirements.txt (
    pip install -r requirements.txt
) else (
    echo requirements.txt not found, skipping installation.
)

echo Done! To activate use: venv\Scripts\activate
pause