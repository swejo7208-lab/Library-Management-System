import sqlite3
from flask import Flask,render_template,request,redirect,url_for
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

@app.route('/books')
def books():
    conn = get_db()
    all_books=conn.execute("select * from books").fetchall()
    conn.close()
    return render_template("book.html",books=all_books)
@app.route('/add_books')
def add_books():
    error=None
    if request.method=="POST":
        title=request.form["title"]
        author=request.form["author"]
        isbn=request.form["isbn"]
        copies=request.form["copies"]
        try:
            conn=get_db()
            conn.execute("insert into books(title,author,isbn,copies)values(?,?,?,?)",(title,author,isbn,copies))
            conn.commit()
            conn.close()
            return redirect(url_for("books"))
        except sqlite3.IntegrityError:
            error="A Book with this ISBN already exists."
    return render_template("add_book.html",error=error)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
