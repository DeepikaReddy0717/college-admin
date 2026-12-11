# College Admin

Flask, SQLite and plain JavaScript. Login, home, student and faculty grids with add, edit, delete, search, sort, range filter and paging.

## Run

    pip install -r requirements.txt
    python app.py

Open http://localhost:5000 and sign in with admin / admin123.

Set ADMIN_PASSWORD before the first run to change the password. This setup is for local use.

## Test

    python -m unittest discover -s tests -t .

## Push to GitHub

Create an empty repository, then:

    git remote add origin https://github.com/<username>/college-admin.git
    git push -u origin main
