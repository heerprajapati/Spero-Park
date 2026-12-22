@echo off
echo Setting up Spero Park Connect...
if not exist venv (
    python -m venv venv
)
call venv\Scripts\activate.bat
pip install -r requirements.txt
if not exist .env (
    copy .env.example .env
)
python manage.py migrate
python manage.py seed_sample
echo Setup complete! Run start.bat to launch the server.
pause
