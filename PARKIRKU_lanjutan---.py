from flask import Flask, request, redirect, url_for, session, render_template_string
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.config["SECRET_KEY"] = "parkirku-secret-key-demo"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///parkirku.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Mahasiswa(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100), nullable=False)
    nim = db.Column(db.String(30), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)


class Parkir(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    motor = db.Column(db.Integer, default=0)

class SlotParkir(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    kode = db.Column(db.String(10), unique=True, nullable=False)
    terisi = db.Column(db.Boolean, default=False)

with app.app_context():
    db.create_all()
    for i in range(1, 81):
        kode = f"A{i}"
        if not SlotParkir.query.filter_by(kode=kode).first():
            db.session.add(SlotParkir(kode=kode, terisi=False))
    db.session.commit()
    if not Parkir.query.first():
        db.session.add(Parkir(motor=0))
        db.session.commit()


def halaman(judul, isi):
    return render_template_string("""
    <!DOCTYPE html>
    <html lang="id">
    <head>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>{{ judul }}</title>
        <style>
        * {
    box-sizing: border-box;
}

body {
    font-family: Arial, sans-serif;
    background: linear-gradient(135deg, #eaf3ff, #f5f8fc);
    margin: 0;
    padding: 24px;
    color: #17345c;
    min-height: 100vh;
}

.container {
    max-width: 850px;
    margin: 35px auto;
    background: white;
    padding: 32px;
    border-radius: 18px;
    box-shadow: 0 8px 28px rgba(25, 75, 130, 0.10);
}

h1 {
    color: #1554a5;
    font-size: 32px;
    margin-top: 8px;
}

h2 {
    color: #1554a5;
}

p {
    line-height: 1.6;
}

input, button {
    width: 100%;
    padding: 14px;
    margin: 9px 0;
    border-radius: 9px;
    border: 1px solid #ccd8e8;
    font-size: 16px;
}

input {
    background: #f8faff;
}

input:focus {
    outline: 2px solid #8bbcff;
    border-color: #1765c1;
}

button {
    background: #1765c1;
    color: white;
    border: none;
    font-weight: bold;
    cursor: pointer;
    transition: 0.2s;
}

button:hover {
    background: #104b91;
}

.angka {
    font-size: 45px;
    font-weight: bold;
    color: #1765c1;
}

table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 15px;
}

th, td {
    padding: 12px;
    border: 1px solid #ddd;
    text-align: left;
}

th {
    background: #e6f0ff;
}

a {
    color: #1765c1;
    font-weight: 500;
}

.pesan {
    color: #c0392b;
}

.peta-parkir {
    margin: 18px 0;
    padding: 16px;
    border: 1px solid #c9d8eb;
    border-radius: 12px;
    background: #f7fbff;
}

.peta-parkir h2 {
    margin-top: 0;
}

.peta-skema {
    position: relative;
    min-height: 230px;
    border: 2px solid #b7c9b7;
    border-radius: 10px;
    overflow: hidden;
    background: #e8f2e5;
    display: flex;
    align-items: center;
    justify-content: center;
}

.gedung-h {
    position: absolute;
    top: 14px;
    left: 50%;
    transform: translateX(-50%);
    width: 44%;
    padding: 18px 8px;
    text-align: center;
    font-weight: bold;
    color: #17345c;
    background: #dce8f7;
    border: 2px solid #7f9fc4;
    border-radius: 6px;
}

.area-parkir {
    position: absolute;
    left: 12%;
    right: 12%;
    bottom: 18px;
    min-height: 95px;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    font-weight: bold;
    color: #15542b;
    background: #d3ead5;
    border: 2px dashed #4f9561;
    border-radius: 8px;
}

.jalan-peta {
    position: absolute;
    left: 0;
    right: 0;
    top: 54%;
    height: 24px;
    background: #d6d6d6;
    border-top: 1px solid #b6b6b6;
    border-bottom: 1px solid #b6b6b6;
}

.peta-catatan {
    margin-bottom: 0;
    font-size: 14px;
}

.aksi {
    display: flex;
    gap: 10px;
}

.aksi form {
    flex: 1;
}

@media (max-width: 500px) {
    body {
        padding: 10px;
    }

    .container {
        padding: 18px;
        margin: 12px auto;
    }

    h1 {
        font-size: 27px;
    }

    table {
        font-size: 13px;
    }
}
    </style>
    </head>
    <body>
        <div class="container">
            {{ isi|safe }}
        </div>
    </body>
    </html>
    """, judul=judul, isi=isi)


def login_wajib(peran):
    def dekorator(fungsi):
        @wraps(fungsi)
        def pembungkus(*args, **kwargs):
            if session.get("peran") != peran:
                return redirect(url_for("login"))
            return fungsi(*args, **kwargs)
        return pembungkus
    return dekorator


@app.route("/")
def index():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    pesan = ""

    if request.method == "POST":
        nim = request.form.get("nim", "").strip()
        password = request.form.get("password", "")

        if nim == "admin" and password == "ParkirkuAdmin2026!":
            session["peran"] = "admin"
            session["nama"] = "Admin"
            return redirect(url_for("admin"))

        mahasiswa = Mahasiswa.query.filter_by(nim=nim).first()

        if mahasiswa and check_password_hash(mahasiswa.password, password):
            session["peran"] = "mahasiswa"
            session["nama"] = mahasiswa.nama
            session["nim"] = mahasiswa.nim
            return redirect(url_for("mahasiswa"))

        pesan = "NIM atau password salah."

    isi = """
    <h1>PARKIRKU</h1>
    <p>Silakan masuk ke akun PARKIRKU.</p>
    <p class="pesan">""" + pesan + """</p>
    <form method="POST">
        <input name="nim" placeholder="NIM atau username admin" required>
        <input name="password" type="password" placeholder="Password" required>
        <button type="submit">LOGIN</button>
    </form>
    <p>Belum punya akun? <a href="/daftar">Daftar mahasiswa</a></p>
    """
    return halaman("Login PARKIRKU", isi)


@app.route("/daftar", methods=["GET", "POST"])
def daftar():
    pesan = ""

    if request.method == "POST":
        nama = request.form.get("nama", "").strip()
        nim = request.form.get("nim", "").strip()
        password = request.form.get("password", "")

        if Mahasiswa.query.filter_by(nim=nim).first():
            pesan = "NIM sudah terdaftar."
        elif len(password) < 4:
            pesan = "Password minimal 4 karakter."
        else:
            akun = Mahasiswa(
                nama=nama,
                nim=nim,
                password=generate_password_hash(password)
            )
            db.session.add(akun)
            db.session.commit()
            return redirect(url_for("login"))

    isi = """
    <h1>Daftar Mahasiswa</h1>
    <p class="pesan">""" + pesan + """</p>
    <form method="POST">
        <input name="nama" placeholder="Nama lengkap" required>
        <input name="nim" placeholder="NIM" required>
        <input name="password" type="password" placeholder="Password" required>
        <button type="submit">DAFTAR</button>
    </form>
    <p><a href="/login">Kembali ke login</a></p>
    """
    return halaman("Daftar PARKIRKU", isi)


@app.route("/mahasiswa")
@login_wajib("mahasiswa")
def mahasiswa():
    data = Parkir.query.first()
    isi = f"""
    <h1>PARKIRKU</h1>
    <p>Selamat datang, <b>{session.get('nama')}</b></p>
    <h2>Jumlah Motor di Area Parkir</h2>
    <div class="angka">{data.motor}</div>
    <p>Motor tercatat sedang berada di area parkir.</p>
    <section class="peta-parkir">
        <h2>Peta Lokasi Parkir</h2>
        <p>Area parkir yang digunakan: belakang Gedung H saja.</p>
        <div class="peta-skema" role="img" aria-label="Peta skematis area parkir di belakang Gedung H">
            <div class="gedung-h">GEDUNG H</div>
            <div class="jalan-peta"></div>
            <div class="area-parkir">AREA PARKIR MOTOR<br>Belakang Gedung H</div>
        </div>
        <p class="peta-catatan">Peta ini merupakan skema lokasi, bukan peta navigasi berskala.</p>
    </section>
    <p><a href="/denah">Lihat Denah 80 Slot Parkir</a></p>
    <div class="aksi">
        <form method="POST" action="/ubah">
            <input type="hidden" name="aksi" value="tambah">
            <button type="submit">+1 Motor</button>
        </form>
        <form method="POST" action="/ubah">
            <input type="hidden" name="aksi" value="kurang">
            <button type="submit">-1 Motor</button>
        </form>
    </div>
    <p><a href="/logout">Keluar</a></p>
    """
    return halaman("Halaman Mahasiswa", isi)


@app.route("/ubah", methods=["POST"])
@login_wajib("mahasiswa")
def ubah():
    data = Parkir.query.first()
    aksi = request.form.get("aksi")

    if aksi == "tambah":
        data.motor += 1
    elif aksi == "kurang" and data.motor > 0:
        data.motor -= 1

    db.session.commit()
    return redirect(url_for("mahasiswa"))


@app.route("/admin")
@login_wajib("admin")
def admin():
    data = Parkir.query.first()
    cari = request.args.get("cari", "").strip()

    query = Mahasiswa.query
    if cari:
        query = query.filter(
            db.or_(
                Mahasiswa.nama.ilike(f"%{cari}%"),
                Mahasiswa.nim.ilike(f"%{cari}%")
            )
        )

    daftar_mahasiswa = query.order_by(Mahasiswa.nama).all()
    jumlah_terisi = SlotParkir.query.filter_by(terisi=True).count()
    jumlah_kosong = SlotParkir.query.filter_by(terisi=False).count()

    baris = ""
    for m in daftar_mahasiswa:
        baris += f"""
        <tr>
            <td>{m.nama}</td>
            <td>{m.nim}</td>
        </tr>
        """

    isi = f"""
    <h1>Dashboard Admin PARKIRKU</h1>
    <p>Selamat datang, Admin.</p>
    <h2>Jumlah Motor Saat Ini</h2>
    <div class="angka">{data.motor}</div>
    <div class="angka">Slot Terisi: {jumlah_terisi}</div>
    <div class="angka">Slot Kosong: {jumlah_kosong}</div>

    <section class="peta-parkir">
        <h2>Peta Lokasi Parkir</h2>
        <p>Area parkir yang digunakan: belakang Gedung H saja.</p>
        <div class="peta-skema" role="img" aria-label="Peta skematis area parkir di belakang Gedung H">
            <div class="gedung-h">GEDUNG H</div>
            <div class="jalan-peta"></div>
            <div class="area-parkir">AREA PARKIR MOTOR<br>Belakang Gedung H</div>
        </div>
        <p class="peta-catatan">Peta ini merupakan skema lokasi, bukan peta navigasi berskala.</p>
    </section>

    <p><a href="/denah">Lihat Denah 80 Slot Parkir</a></p>

    <h2>Data Mahasiswa</h2>
    <form method="GET">
        <input name="cari" placeholder="Cari nama atau NIM"
               value="{cari}">
        <button type="submit">CARI</button>
    </form>

    <p>Total mahasiswa ditemukan: {len(daftar_mahasiswa)}</p>
    <table>
        <tr><th>Nama</th><th>NIM</th></tr>
        {baris if baris else '<tr><td colspan="2">Belum ada data mahasiswa.</td></tr>'}
    </table>

    <p><a href="/logout">Keluar dari Admin</a></p>
    """
    return halaman("Admin PARKIRKU", isi)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/ubah_slot/<kode>", methods=["POST"])
def ubah_slot(kode):
    slot = SlotParkir.query.filter_by(kode=kode).first_or_404()

    slot.terisi = not slot.terisi
    db.session.commit()

    print("STATUS SLOT:", kode, slot.terisi)

    return redirect(url_for("denah"))


@app.route("/reset_slot", methods=["POST"])
def reset_slot():
    SlotParkir.query.update({SlotParkir.terisi: False})
    db.session.commit()

    return redirect(url_for("denah"))

@app.route("/denah")
def denah():
    slots_db = {
        slot.kode: slot.terisi
        for slot in SlotParkir.query.all()
    }

    return render_template_string("""
<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Denah PARKIRKU</title>

<style>
* { box-sizing: border-box; }

body {
    margin: 0;
    padding: 20px;
    font-family: Arial, sans-serif;
    background: #eef2f7;
    color: #183653;
}

h1 { margin-bottom: 5px; }
.subtitle { color: #64748b; }

.summary {
    display: flex;
    gap: 15px;
    flex-wrap: wrap;
    margin: 20px 0;
}

.info {
    background: white;
    padding: 15px 22px;
    border-radius: 10px;
    box-shadow: 0 2px 7px #0001;
}

.parking-wrapper {
    overflow-x: auto;
    background: #dfe5e9;
    padding: 15px;
    border-radius: 14px;
}

.parking-lot {
    min-width: 850px;
    display: grid;
    grid-template-columns: 1fr 150px 1fr 130px;
    grid-template-rows: 1fr 1fr;
    gap: 12px;
    background: #4b5563;
    padding: 15px;
    border: 7px solid #d1d5db;
}

.block {
    background: #64748b;
    padding: 10px;
    border: 2px solid white;
}

.block h3 {
    text-align: center;
    color: white;
    margin: 5px 0 12px;
}

.slot-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 5px;
}

.slot {
    min-height: 38px;
    border: 2px solid white;
    border-radius: 4px;
    background: #22a06b;
    color: white;
    font-weight: bold;
    cursor: pointer;
}

.slot.occupied { background: #dc3545; }

.slot:hover { filter: brightness(1.15); }

.left-top { grid-column: 1; grid-row: 1; }
.left-bottom { grid-column: 1; grid-row: 2; }
.right-top { grid-column: 3; grid-row: 1; }
.right-bottom { grid-column: 3; grid-row: 2; }

.lane {
    grid-column: 2;
    grid-row: 1 / 3;
    background: #374151;
    color: white;
    display: flex;
    flex-direction: column;
    justify-content: space-around;
    align-items: center;
    border-left: 3px dashed white;
    border-right: 3px dashed white;
    font-size: 25px;
}

.building {
    grid-column: 4;
    grid-row: 1 / 3;
    background: #d1d5db;
    color: #263445;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    font-size: 22px;
    font-weight: bold;
    border: 5px solid white;
}

.entrance {
    text-align: center;
    margin: 15px auto;
    padding: 15px;
    width: 220px;
    color: white;
    background: #263445;
    border: 4px solid #eab308;
    border-radius: 8px;
    font-weight: bold;
}

.legend {
    display: flex;
    gap: 20px;
    flex-wrap: wrap;
    margin-top: 20px;
}

.legend span {
    padding: 10px;
    background: white;
    border-radius: 6px;
}

.green { color: #168653; }
.red { color: #dc3545; }

button.reset {
    background: #183f70;
    color: white;
    border: none;
    border-radius: 7px;
    padding: 12px 18px;
    cursor: pointer;
    margin-top: 15px;
}
</style>
</head>

<body>

<h1>PARKIRKU</h1>
<p class="subtitle">Denah Area Parkir Motor - Gedung H</p>

<div class="summary">
    <div class="info">
        Total Slot: <b>80 Motor</b>
    </div>
    <div class="info">
        Slot Kosong: <b id="empty">80</b>
    </div>
    <div class="info">
        Slot Terisi: <b id="filled">0</b>
    </div>
</div>

<div class="parking-wrapper">
<div class="parking-lot">

    <div class="block left-top">
        <h3>KIRI ATAS | A41–A60</h3>
        <div class="slot-grid" id="leftTop"></div>
    </div>

    <div class="block left-bottom">
        <h3>KIRI BAWAH | A61–A80</h3>
        <div class="slot-grid" id="leftBottom"></div>
    </div>

    <div class="lane">
        <div>↑</div>
        <div>JALUR<br>KENDARAAN</div>
        <div>↓</div>
    </div>

    <div class="block right-top">
        <h3>KANAN ATAS | A1–A20</h3>
        <div class="slot-grid" id="rightTop"></div>
    </div>

    <div class="block right-bottom">
        <h3>KANAN BAWAH | A21–A40</h3>
        <div class="slot-grid" id="rightBottom"></div>
    </div>

    <div class="building">
        GEDUNG<br>H
    </div>

</div>
</div>

<div class="entrance">
    PINTU MASUK & KELUAR
</div>

<div class="legend">
    <span><b class="green">■</b> Kosong</span>
    <span><b class="red">■</b> Terisi</span>
</div>

<form method="POST" action="/reset_slot">
    <button class="reset" type="submit">Reset Semua Slot</button>
</form>

<script>
const slotStatus = {{ slots_db|tojson }};
function createSlots(start, elementId) {
    const container = document.getElementById(elementId);

    for (let i = start; i < start + 20; i++) {
        const kode = "A" + i;

        const form = document.createElement("form");
        form.method = "POST";
        form.action = "/ubah_slot/" + kode;

        const button = document.createElement("button");
        button.type = "submit";
        button.textContent = kode;

        button.className = slotStatus[kode]
            ? "slot occupied"
            : "slot";

        form.appendChild(button);
        container.appendChild(form);
    }
}

createSlots(1, "rightTop");
createSlots(21, "rightBottom");
createSlots(41, "leftTop");
createSlots(61, "leftBottom");
updateCount();

function updateCount() {
    const filled = Object.values(slotStatus).filter(
        status => status === true
    ).length;

    const empty = 80 - filled;

    document.getElementById("filled").textContent = filled;
    document.getElementById("empty").textContent = empty;
}

</script>
</body>
</html>
""", slots_db=slots_db)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)