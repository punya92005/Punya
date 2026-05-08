from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"


# ---------- DATABASE ----------
def get_db():
    return sqlite3.connect("database.db")

def create_tables():
    conn = get_db()
    cur = conn.cursor()


    # Users
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)


 # Posts
    cur.execute("""
    CREATE TABLE IF NOT EXISTS posts(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        caption TEXT,
        likes INTEGER DEFAULT 0,
        shares INTEGER DEFAULT 0
    )
    """)


    # Comments
    cur.execute("""
    CREATE TABLE IF NOT EXISTS comments(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        post_id INTEGER,
        user TEXT,
        comment TEXT
    )
    """)

    conn.commit()
    conn.close()

create_tables()

# ---------- HOME ----------
@app.route('/')
def home():
    return render_template("login.html")

# ---------- REGISTER ----------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        user = request.form['username']
        pwd = request.form['password']
        conn = get_db()
        conn.execute("INSERT INTO users(username,password) VALUES(?,?)", (user, pwd))
        conn.commit()
        conn.close()

        return redirect('/')
    return render_template("register.html")

# ---------- LOGIN ----------
@app.route('/login', methods=['POST'])
def login():
    user = request.form['username']
    pwd = request.form['password']

    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM users WHERE username=? AND password=?", (user, pwd))
    data = cur.fetchone()
    conn.close()

    if data:
        session['user'] = user
        return redirect('/dashboard')
    else:
        return "Invalid Login"


# ---------- DASHBOARD ----------
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/')

    conn = get_db()
    posts = conn.execute("SELECT * FROM posts").fetchall()
    conn.close()
    return render_template("dashboard.html", posts=posts)


# ---------- CREATE POST ----------
@app.route('/create', methods=['GET', 'POST'])
def create():
    if 'user' not in session:
        return redirect('/')

    if request.method == 'POST':
        caption = request.form['caption']
        conn = get_db()
        conn.execute("INSERT INTO posts(user,caption) VALUES(?,?)",
                     (session['user'], caption))
        conn.commit()
        conn.close()

        return redirect('/dashboard')

    return render_template("create.html")

# ---------- LIKE ----------
@app.route('/like/<int:post_id>')
def like(post_id):
    conn = get_db()
    conn.execute("UPDATE posts SET likes = likes + 1 WHERE id=?", (post_id,))
    conn.commit()
    conn.close()
    return redirect('/dashboard')

# ---------- SHARE ----------
@app.route('/share/<int:post_id>')
def share(post_id):
    conn = get_db()
    conn.execute("UPDATE posts SET shares = shares + 1 WHERE id=?", (post_id,))
    conn.commit()
    conn.close()
    return redirect('/dashboard')

# ---------- COMMENT ----------
@app.route('/comment/<int:post_id>', methods=['POST'])
def comment(post_id):
    text = request.form['comment']

    conn = get_db()
    conn.execute("INSERT INTO comments(post_id,user,comment) VALUES(?,?,?)",
                 (post_id, session['user'], text))
    conn.commit()
    conn.close()
    return redirect('/dashboard')

# ---------- LOGOUT ----------
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')

# ---------- MAIN ----------
if __name__ == "__main__":
    app.run(debug=True)