# MovieSpace

## Run the project (PowerShell)

Run these commands from the folder containing `manage.py`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_movies
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

## Update requirements.txt

After activating `.venv` and installing a package, run:

```powershell
python -m pip freeze > requirements.txt
```
