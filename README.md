# Tree Registration Prototype (Python)

A phone-friendly tree registration web app built with Python Flask and SQLite.

## Features
- Captures tree species, location/site, initial health, and optional notes.
- Automatically generates a unique tree ID for every new record.
- Stores records in `tree_records.db`, so they remain after closing the page or restarting the app.
- Shows a success message and a link to open the saved record.
- Lists all saved records and allows opening any record.
- Creates two clearly labelled simulated sample records on the first run.

## Run locally
1. Install Python 3.
2. Open a terminal in this folder.
3. Install the dependency:
   `python -m pip install -r requirements.txt`
4. Start the app:
   `python app.py`
5. Open `http://127.0.0.1:5000` in a browser.

To test from a phone on the same Wi-Fi, run the app on a computer and open
`http://COMPUTER_LOCAL_IP:5000` on the phone. Do not expose the development server
directly to the public internet; deploy behind a production WSGI server for real use.

## Git commands
```bash
git init
git add app.py requirements.txt README.md
git commit -m "Build Python tree registration prototype"
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```

The SQLite database is created locally at first launch and is not included in Git.
Sample records are labelled `SIMULATED`; replace them with verified field data when available.
Tree registration prototype implemented using Python Flask and SQLite.
Supports unique tree IDs, tree health details, and saved record viewing.
