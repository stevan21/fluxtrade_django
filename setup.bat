@echo off
REM Setup script for FuxTrade Django project

echo Setting up FuxTrade Django...

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo Installing dependencies...
pip install -r requirements.txt

REM Create .env file from example
if not exist .env (
    copy .env.example .env
    echo.
    echo [WARNING] .env file created from .env.example
    echo Please edit .env with your SECRET_KEY before running the app
    echo.
)

REM Run migrations
echo Running migrations...
python manage.py migrate

REM Create superuser
echo.
echo Creating superuser account...
python manage.py createsuperuser

REM Collect static files
echo Collecting static files...
python manage.py collectstatic --noinput

echo.
echo Setup complete!
echo.
echo To start the development server:
echo   venv\Scripts\activate.bat
echo   python manage.py runserver
echo.
pause
