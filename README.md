# Local Password Manager

A simple local password manager built with Python and Tkinter.

## Features

- Runs fully local
- Creates an empty JSON database on first launch
- Encrypts stored passwords with `cryptography.fernet`
- Admin login required to view, copy, add, edit, or delete passwords
- Automatic JSON backup on every save
- Search and autocomplete support
- Undo delete support

## Project Structure

```text
password_manager_local/
├── password_manager_local.py
├── requirements.txt
├── README.md
└── data/
    ├── key.key
    ├── parole.json
    └── backup_YYYYMMDD_HHMMSS.json
```

## Requirements

- Python 3.10 or newer recommended
- Windows, Linux, or macOS
- Tkinter available in your Python installation

## Installation

1. Clone or download the project.
2. Open a terminal in the project folder.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run

```bash
python password_manager_local.py
```

## First Launch

On the first run, the application automatically creates:

- `data/`
- `data/key.key`
- `data/parole.json`

The database starts empty:

```json
{}
```

## Default Admin Password

The current default admin password in the script is:

```text
admin123
```

Change it in the script before using the app in any real environment.

## Notes

- Passwords are encrypted before being written to the local JSON file.
- The encryption key is stored locally in `data/key.key`.
- Every save creates a backup copy of the JSON database.
- If you want a completely fresh database, delete `data/parole.json` and any backup files.

## Security Warning

This is a lightweight local desktop tool, not an enterprise-grade password vault.

For better security, you should eventually:
- move the admin password out of the script
- protect the local encryption key
- add logging and audit controls
- consider packaging the app properly for deployment

Because humans love storing secrets right next to the thing that unlocks them.
