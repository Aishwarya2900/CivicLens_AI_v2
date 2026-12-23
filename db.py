import sqlite3, hashlib, os

def q(sql, args=()):
    con = sqlite3.connect("civiclens_v2.db")
    con.row_factory = sqlite3.Row
    with con:
        cur = con.execute(sql, args)
        out = [dict(r) for r in cur.fetchall()] if cur.description else cur.lastrowid
    con.close()
    return out

def _hash(pw, salt):
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), 200_000).hex()

def add_user(name, pw, role, dept=None):
    salt = os.urandom(16).hex()
    try:
        q("INSERT INTO users(name,salt,pw,role,dept) VALUES(?,?,?,?,?)", (name, salt, _hash(pw, salt), role, dept))
        return True
    except sqlite3.IntegrityError:
        return False

def login(name, pw):
    r = q("SELECT * FROM users WHERE name=?", (name,))
    return r[0] if r and r[0]["pw"] == _hash(pw, r[0]["salt"]) else None

DEPTS = ["Public Works", "Water Department", "Sanitation", "Electrical Maintenance", "General Office"]

def init():
    for t in [
        "users(id INTEGER PRIMARY KEY,name TEXT UNIQUE,salt TEXT,pw TEXT,role TEXT,dept TEXT)",
        "complaints(id INTEGER PRIMARY KEY,user TEXT,text TEXT,category TEXT,dept TEXT,priority TEXT,lat REAL,lon REAL,address TEXT,pincode TEXT,photo TEXT,status TEXT DEFAULT 'Submitted',created TEXT DEFAULT CURRENT_TIMESTAMP)",
        "updates(id INTEGER PRIMARY KEY,cid INTEGER,status TEXT,remark TEXT,at TEXT DEFAULT CURRENT_TIMESTAMP)"]:
        q("CREATE TABLE IF NOT EXISTS " + t)
    if not q("SELECT 1 FROM users LIMIT 1"):
        add_user("admin", "admin123", "admin")
        for n, d in zip(["works", "water", "sanitation", "electric", "office"], DEPTS):
            add_user(n, "officer123", "officer", d)
