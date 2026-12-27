import sqlite3
from flask import Flask,render_template,request,redirect,url_for
from datetime import date,timedelta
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
@app.route("/")
def home():
    return render_template("home.html")

@app.route('/books')
def books():
    q=request.args.get("q","")
    conn = get_db()
    all_books=conn.execute("select * from books where title like ? or author  like ? or isbn like ?",(f"%{q}%",f"%{q}%",f"%{q}%"),).fetchall()
    conn.close()
    return render_template("book.html",books=all_books,q=q)
@app.route("/book/add" ,methods=["GET","POST"])
def add_book():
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
@app.route("/books/edit/<int:book_id>",methods=["GET","POST"])
def edit_book(book_id):
    conn=get_db()
    book=conn.execute("select * from books where id=?",(book_id)).fetchone()
    if book is None:
        conn.close()
        return "Book not found",404
    error=None
    if request.method=="POST":
        try:
            conn.execute("update books set title=?,author=?,isbn=?,copies=? where id=?",
                         (
                             request.form["title"],
                             request.form["author"],
                             request.form["isbn"],
                             request.form["copies"],
                             book_id
                         )  
                        )
            conn.commit()
            conn.close()
            return redirect(url_for("books"))
        except sqlite3.IntegrityError:
            error="A book with this ISBN already exists."
    conn.close()
    return render_template("edit_book.html",book=book,error=error)
@app.route("/books/delete/<int:book_id>",methods=["POST"])
def delete_book(book_id):
    conn=get_db()
    conn.execute("delete from books where id=?",(book_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("books"))
@app.route("/members")
def members():
    conn=get_db()
    all_members=conn.execute("select * from members").fetchall()
    conn.close()
    return render_template("members.html",members=all_members)
@app.route("/members/add",methods=["GET","POST"])
def add_member():
    error=None
    if request.method=="POST":
        try:
            conn=get_db()
            conn.execute("insert into members(name,email,phone)values(?,?,?)",(
                request.form["name"],
                request.form["email"],
                request.form["phone"],
            ),)
            conn.commit()
            conn.close()
            return redirect(url_for("members"))
        except sqlite3.IntegrityError:
            error="A member with this email already exists."
    return render_template("add_member.html",error=error) 
@app.route("/issue",methods=["GET","POST"])
def issue_book():
    conn=get_db()
    error=None
    if request.method=="POST":
        book_id=request.form["book_id"]
        member_id=request.form["member_id"]
        book=conn.execute("select * from books where id=?", (book_id,)).fetchone()
        if book is None or book["copies"]<1:
            error="This book is not available for issue."
        else:
            issue_date=date.today()
            due_date=issue_date+timedelta(days=14)
            conn.execute("insert into issues(book_id,member_id,issue_date,due_date)values(?,?,?,?)",(
                book_id,
                member_id,
                issue_date,
                due_date
            ),)
            conn.execute("update books set copies=copies-1 where id=?",(book_id,))
            conn.commit()
            conn.close()
            return redirect(url_for("books"))
    available_books=conn.execute("select * from books where copies>0").fetchall()
    all_members=conn.execute("select * from members").fetchall()
    conn.close()
    return render_template(
        "issue_book.html",books=available_books,members=all_members,error=error
    )   
if __name__ == '__main__':
    init_db()
    app.run(debug=True)
