from flask import Flask, render_template, request, jsonify, send_file
import qrcode, io, time, sqlite3, datetime, os

app = Flask(__name__)

print("DB PATH:", os.path.abspath("database.db"))

# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS attendance (
        name TEXT,
        time TEXT
    )''')

    conn.commit()
    conn.close()

init_db()

# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template("index.html")

# ---------------- QR ----------------
@app.route('/qr')
def qr():
    data = str(int(time.time() / 30))
    img = qrcode.make(data)

    buf = io.BytesIO()
    img.save(buf)
    buf.seek(0)

    return send_file(buf, mimetype='image/png')

# ---------------- MARK ----------------
@app.route('/mark', methods=['POST'])
def mark():
    data = request.get_json()

    if not data:
        return jsonify({"error": "No data"}), 400

    name = data.get("name")
    qr = data.get("qr")

    # QR validation
    try:
        qr = int(qr)
        now = int(time.time() / 30)

        if abs(now - qr) > 1:
            return jsonify({"error": "QR expired"}), 400
    except:
        return jsonify({"error": "Invalid QR"}), 400

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("INSERT INTO attendance (name, time) VALUES (?, ?)",
              (name, str(datetime.datetime.now())))

    conn.commit()
    conn.close()

    print("✅ Attendance Marked:", name)

    return jsonify({"status": "success"})

# ---------------- ADMIN ----------------
@app.route('/admin')
def admin():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("SELECT * FROM attendance")
    data = c.fetchall()

    conn.close()

    return render_template("dashboard.html", data=data)

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000)
