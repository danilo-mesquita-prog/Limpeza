@echo off
REM Atualiza o instalador de pacotes Python.
python -m pip install --user --upgrade pyinstaller
REM Gera um executável de console a partir do programa principal.
python -m PyInstaller --onefile --name LimpezaTemporarias main.py
REM Informa onde o executável foi criado.
echo.
echo Executavel criado em dist\LimpezaTemporarias.exe
pause
