import sqlite3
from flask import Flask
app=Flask(__name__)
def get_db():
    conn=sqlite3.connect('library.db')
    conn.row_factory=sqlite3.Row
    return conn
def init_db():
    conn=get_db()
    with open('schema.sql') as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()
@app.route('/')
def home():
    return 'Welcome to the Library Management System!'

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
