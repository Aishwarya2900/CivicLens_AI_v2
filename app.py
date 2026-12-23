import os, uuid, joblib, folium, streamlit as st
from PIL import Image
from streamlit_folium import st_folium
from streamlit_js_eval import get_geolocation
import db
from db import q, DEPTS

st.set_page_config("CivicLens AI", "🏘️", layout="wide")
db.init()
DEPT = {"Road maintenance": "Public Works", "Water supply": "Water Department", "Drainage": "Sanitation",
        "Waste management": "Sanitation", "Streetlight": "Electrical Maintenance"}
EXAMPLES = {"🕳️ Pothole on road": "Road has a big pothole", "🚰 Water leak": "Water pipe is leaking",
            "🚱 No water": "There is no water supply", "🌊 Blocked drain": "Drainage is blocked and overflowing",
            "🗑️ Garbage": "Garbage is not collected", "💡 Streetlight": "Streetlight is not working"}
CENTER = [12.5218, 76.8951]  # Mandya

if not os.path.exists("model/classifier.joblib"):
    import subprocess, sys; os.makedirs("model", exist_ok=True)
    subprocess.run([sys.executable, "train.py"], check=True)
model = st.cache_resource(joblib.load)("model/classifier.joblib")

def classify(text):
    probs = model.predict_proba([text])[0]
    i = probs.argmax()
    cat = model.classes_[i] if probs[i] >= 0.4 else "Other"
    t = text.lower()
    high = ["urgent", "accident", "danger", "wire", "shock", "open manhole", "contaminated", "burst", "flood", "fire", "collapsed"]
    pri = "High" if any(w in t for w in high) else "Medium" if any(w in t for w in ["days", "week", "no water", "overflow"]) else "Low"
    return cat, DEPT.get(cat, "General Office"), pri, float(probs[i])

def show_map(rows, key, pick=None):
    m = folium.Map(location=pick or CENTER, zoom_start=13)
    for r in rows:
        if r["lat"] is None: continue
        folium.Marker([r["lat"], r["lon"]], tooltip=f"#{r['id']} {r['category']} ({r['status']})",
                      icon=folium.Icon(color={"High": "red", "Medium": "orange"}.get(r["priority"], "green"))).add_to(m)
    if pick: folium.Marker(pick).add_to(m)
    return st_folium(m, height=380, use_container_width=True, key=key)

def history(cid):
    for u in q("SELECT * FROM updates WHERE cid=? ORDER BY id", (cid,)):
        st.caption(f"{u['at']} · {u['status']}: {u['remark']}")

def card(c):
    return st.expander(f"#{c['id']} {c['category']} | {c['priority']} | {c['status']}")

def details(c):
    st.write(c["text"])
    st.write(f"📍 {c['address']} - {c['pincode']}")
    if os.path.exists(c["photo"]): st.image(c["photo"], width=320)
    if c["lat"] is not None: st.link_button("Open GPS point in map", f"https://www.openstreetmap.org/?mlat={c['lat']}&mlon={c['lon']}#map=18/{c['lat']}/{c['lon']}")

u = st.session_state.get("user")
if not u:
    st.title("CivicLens AI")
    st.subheader("Report a problem in your Panchayat and follow it until it is fixed.")
    mode = st.radio("Account", ["Log in", "Register"], horizontal=True)
    with st.form("auth"):
        name = st.text_input("Username").strip()
        pw = st.text_input("Password", type="password")
        if st.form_submit_button(mode):
            if mode == "Log in":
                found = db.login(name, pw)
                if found: st.session_state.user = found; st.rerun()
                st.error("Wrong username or password.")
            elif len(name) < 3 or len(pw) < 6:
                st.error("Use 3+ characters for the username and 6+ for the password.")
            elif db.add_user(name, pw, "citizen"): st.success("Account created. Now log in.")
            else: st.error("That username is taken.")
    st.stop()

PAGES = {"citizen": ["Register complaint", "My complaints"],
         "admin": ["Complaints", "Map"], "officer": ["Assigned complaints"]}
st.sidebar.title("CivicLens AI")
st.sidebar.write(f"{u['name']} ({u['role']})")
page = st.sidebar.radio("Menu", PAGES[u["role"]])
if st.sidebar.button("Log out"): st.session_state.clear(); st.rerun()
st.header(page)
me = u["name"]

if page == "Register complaint":
    ss = st.session_state
    n = ss.setdefault("form", 0)
    if "done" in ss: st.success(ss.pop("done"))
    st.subheader("1. What is the problem?")
    cols = st.columns(3)
    for i, (label, sentence) in enumerate(EXAMPLES.items()):
        if cols[i % 3].button(label, key=f"ex{i}"): ss[f"text{n}"] = sentence
    text = st.text_area("Description (click an example above or type your own)", key=f"text{n}")
    st.subheader("2. Add a photo")
    photo = st.file_uploader("Photo of the problem", type=["jpg", "jpeg", "png"], key=f"photo{n}")
    if photo: st.image(photo, width=320)
    st.subheader("3. Where is it?")
    address = st.text_input("Street, landmark, village or ward", key=f"addr{n}")
    pincode = st.text_input("PIN code", max_chars=6, key=f"pinc{n}")
    if st.checkbox("Add exact GPS point (optional)", key=f"gps{n}"):
        if st.button("Use my current location"): ss.locate = True
        if ss.get("locate"):
            g = get_geolocation()
            if g and "coords" in g:
                ss.pin = [g["coords"]["latitude"], g["coords"]["longitude"]]
                ss.locate = False
        st.write("Or click the map to mark the spot.")
        last = (show_map([], f"pick{n}", ss.get("pin")) or {}).get("last_clicked")
        if last and last != ss.get("last"):
            ss.last = last
            ss.pin = [last["lat"], last["lng"]]; st.rerun()
        pin = ss.get("pin")
        if pin: st.caption(f"GPS: {pin[0]:.5f}, {pin[1]:.5f}")
    else:
        pin = None
    if text.strip():
        cat, dept, pri, conf = classify(text)
        st.info(f"Suggested: {cat} → {dept}. Priority: {pri}. Confidence: {conf:.0%}")
    if st.button("Submit complaint", type="primary"):
        code = pincode.strip()
        if len(text.strip()) < 8: st.error("Describe the problem.")
        elif not photo: st.error("Upload a photo.")
        elif not address.strip(): st.error("Enter the address.")
        elif not (len(code) == 6 and code.isdigit() and code[0] != "0"): st.error("Enter a valid 6-digit PIN code.")
        else:
            try:
                img = Image.open(photo).convert("RGB")
            except Exception:
                st.error("That file is not a readable photo."); st.stop()
            os.makedirs("uploads", exist_ok=True)
            path = f"uploads/{uuid.uuid4().hex}.jpg"
            img.thumbnail((1600, 1600)); img.save(path)
            cid = q("INSERT INTO complaints(user,text,category,dept,priority,lat,lon,address,pincode,photo) VALUES(?,?,?,?,?,?,?,?,?,?)",
                    (me, text, cat, dept, pri, *(pin or [None, None]), address.strip(), code, path))
            ss.done = f"Complaint #{cid} submitted."
            ss.form = n + 1; ss.pop("pin", None); ss.locate = False
            st.rerun()

elif page == "My complaints":
    rows = q("SELECT * FROM complaints WHERE user=? ORDER BY id DESC", (me,))
    if not rows: st.info("No complaints yet.")
    for c in rows:
        with card(c): details(c); history(c["id"])

elif page == "Complaints":
    rows = q("SELECT * FROM complaints ORDER BY id DESC")
    a, b, c_ = st.columns(3)
    a.metric("Total", len(rows)); b.metric("Resolved", sum(r["status"] == "Resolved" for r in rows))
    c_.metric("High priority open", sum(r["priority"] == "High" and r["status"] != "Resolved" for r in rows))
    for c in rows:
        with card(c):
            details(c); st.caption(f"Reported by {c['user']}")
            cats = list(DEPT) + ["Other"]
            cat = st.selectbox("Category", cats, cats.index(c["category"]) if c["category"] in cats else 5, key=f"c{c['id']}")
            dept = st.selectbox("Assign to", DEPTS, DEPTS.index(c["dept"]), key=f"d{c['id']}")
            if st.button("Assign", key=f"a{c['id']}"):
                q("UPDATE complaints SET category=?,dept=?,status='Assigned' WHERE id=?", (cat, dept, c["id"]))
                q("INSERT INTO updates(cid,status,remark) VALUES(?,?,?)", (c["id"], "Assigned", "Sent to " + dept))
                st.rerun()
            history(c["id"])

elif page == "Map":
    show_map(q("SELECT * FROM complaints"), "all")
    st.caption("Red: high, orange: medium, green: low priority.")

elif page == "Assigned complaints":
    rows = q("SELECT * FROM complaints WHERE dept=? AND status!='Submitted' ORDER BY id DESC", (u["dept"],))
    if not rows: st.info("Nothing assigned yet.")
    else: show_map(rows, "off")
    for c in rows:
        with card(c):
            details(c)
            s = st.selectbox("Status", ["In progress", "Resolved"], key=f"s{c['id']}")
            r = st.text_input("Remark", key=f"r{c['id']}")
            if st.button("Update status", key=f"u{c['id']}"):
                q("UPDATE complaints SET status=? WHERE id=?", (s, c["id"]))
                q("INSERT INTO updates(cid,status,remark) VALUES(?,?,?)", (c["id"], s, r))
                st.rerun()
            history(c["id"])
