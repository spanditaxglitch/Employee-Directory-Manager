# 11 Employee Directory Manager

A Python + Flask + SQLite employee directory application extracted from the supplied Google Colab notebook.

## Features retained from the notebook

- Employee records stored in SQLite.
- Employee records are converted to Python dictionaries.
- Joining dates are represented in Python as immutable `(year, month, day)` tuples.
- Create, read, search, update, and delete employee records.
- Web interface with login, filtering, sorting, statistics, add/edit/delete.
- Password hashes are stored in a separate `users` table.
- Original command-line CRUD interface is also retained in `backend/employee_cli.py`.

## Project structure

```text
Employee-Directory-Manager/
├── backend/
│   ├── app.py
│   ├── database.py
│   └── employee_cli.py
├── database/
│   └── database.sql
├── frontend/
│   ├── index.html
│   └── static/
│       ├── style.css
│       └── script.js
├── .gitignore
├── README.md
└── requirements.txt
```

The SQLite database file `employees.db` is created automatically in the project root the first time the backend is started. It is intentionally excluded from Git by `.gitignore`.

## Requirements

- Python 3.10 or newer
- Git
- Visual Studio Code (recommended)
- A modern web browser

Only Flask is an external Python package. `sqlite3`, `datetime`, `secrets`, and the other standard-library modules come with Python. Werkzeug is installed as a Flask dependency.

## Run locally in VS Code

### 1. Download or clone the repository

If you have created the GitHub repository, open PowerShell in the folder where you want the project and run:

```powershell
git clone YOUR_GITHUB_REPOSITORY_URL
cd Employee-Directory-Manager
```

Alternatively, download the repository ZIP from GitHub and extract it.

### 2. Open the project

In VS Code choose **File → Open Folder** and select `Employee-Directory-Manager`.

Recommended VS Code extension: **Python** by Microsoft. The Pylance extension is optional but useful. Git support is built into VS Code; install Git for Windows separately if the `git` command is not recognized.

### 3. Create and activate a virtual environment

In the VS Code terminal (PowerShell), from the project root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 4. Install packages

```powershell
py -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Start the web application

```powershell
python backend/app.py
```

Open this address in your browser:

```text
http://127.0.0.1:5000
```

The first time you enter a username and password, the application creates that account. On later logins, use the same username and password. This is the behaviour implemented in the supplied notebook.

### 6. Stop the application

Click the terminal and press `Ctrl + C`.

## Run the original command-line interface (optional)

Open a second terminal from the project root, activate `.venv` if needed, and run:

```powershell
python backend/employee_cli.py
```

This provides the text-menu CRUD interface from the notebook. The web app and command-line interface use the same `employees.db` file.

## GitHub: upload your project

From the project root:

```powershell
git init
git add .
git commit -m "Add Employee Directory Manager"
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```

Replace `YOUR_GITHUB_REPOSITORY_URL` with the HTTPS URL of the empty GitHub repository you created.

## Important notes

- GitHub is the source-code hosting platform; pushing this project to GitHub does not itself run the Flask server.
- Run it locally with the commands above, or use GitHub Codespaces and run the same commands in its terminal.
- The database file is local runtime data and is not pushed to GitHub.
- The current login design creates a new account when a previously unused username is entered. Use a memorable username/password and do not expose real employee data in a public repository.
- This project uses an in-memory token dictionary as in the notebook. Tokens are cleared when the Flask process restarts; users can log in again.
