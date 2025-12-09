# Dementia Predictor — Auth (login & registration)

Minimal Flask app that provides visually appealing login and registration pages and stores users in a local SQLite database.

Quick start (Powershell):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
#$env:FLASK_APP = "app.py"
set-item Env:FLASK_APP "app.py"
flask run
```

Then open http://127.0.0.1:5000/ in your browser. Use `/register` to create a user and `/login` to sign in.

Notes:
- Database file `users.db` is created automatically in the project root on first run.
- For production, set a secure `SECRET_KEY` environment variable and use a production-ready server.