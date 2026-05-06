@echo off 
echo Creating virtual environment... 
python -m venv venv 
echo Activating virtual environment... 
call venv\Scripts\activate 
echo Installing requirements... 
pip install -r requirements.txt 
echo Setup complete! 
echo. 
echo To activate environment, run: venv\Scripts\activate 
pause 
