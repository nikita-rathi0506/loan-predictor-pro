@echo off 
echo ==================================== 
echo Checking Project Structure 
echo ==================================== 
echo. 
if exist "assets" (echo [OK] assets) else (echo [MISSING] assets) 
if exist "datasets" (echo [OK] datasets) else (echo [MISSING] datasets) 
if exist "notebooks" (echo [OK] notebooks) else (echo [MISSING] notebooks) 
if exist "src" (echo [OK] src) else (echo [MISSING] src) 
if exist "models" (echo [OK] models) else (echo [MISSING] models) 
if exist "tests" (echo [OK] tests) else (echo [MISSING] tests) 
if exist "requirements.txt" (echo [OK] requirements.txt) else (echo [MISSING] requirements.txt) 
if exist "loan_amount_app.py" (echo [OK] loan_amount_app.py) else (echo [MISSING] loan_amount_app.py) 
if exist "README.md" (echo [OK] README.md) else (echo [MISSING] README.md) 
if exist "config.yaml" (echo [OK] config.yaml) else (echo [MISSING] config.yaml) 
echo. 
echo Project structure verification complete! 
pause 
