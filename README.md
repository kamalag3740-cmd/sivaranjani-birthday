# Birthday Website + Python + SQLite

## What this project uses
- HTML, CSS, JavaScript: website display and interactions
- Python + Flask: backend API and server-side PIN check
- SQLite: stores PIN attempt results and page visits in `birthday.db`

## Run in VS Code (Windows)
1. Install Python 3.11+ from https://www.python.org/downloads/ and tick **Add Python to PATH** during installation.
2. Open this folder in VS Code.
3. Open Terminal → New Terminal.
4. Create a virtual environment:
   ```powershell
   py -m venv .venv
   ```
5. Activate it:
   ```powershell
   .venv\Scripts\Activate.ps1
   ```
   If PowerShell blocks activation, use Command Prompt terminal and run `.venv\Scripts\activate.bat`.
6. Install Flask:
   ```powershell
   python -m pip install -r requirements.txt
   ```
7. Start the website:
   ```powershell
   python app.py
   ```
8. Open **http://127.0.0.1:5000** in your browser. Do not open `index.html` directly; the Python API needs Flask running.

## PIN
For local practice, the default PIN is `17012022`. To use a different PIN in PowerShell before running the app:
```powershell
$env:BIRTHDAY_PIN = "your-new-8-digit-pin"
python app.py
```
This default setup is a learning demo, not a production security system. Before public hosting, use HTTPS, stronger rate limiting, and a proper secrets/environment setup.

## SQLite demo
The app creates `birthday.db` automatically. Open `http://127.0.0.1:5000/api/stats` to see counts of PIN attempts, successful unlocks, and page visits. Do not publish that stats endpoint publicly without adding access control.

## Important
The existing photos and music remain embedded in `static/script.js` as Base64 data. You do not need to add them again.
