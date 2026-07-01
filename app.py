from flask import Flask, render_template, request
from flask import session, redirect, url_for, jsonify

import joblib
import mysql.connector
import pandas as pd

app = Flask(__name__)

# =========================
# SECRET KEY
# =========================

app.secret_key = 'dbd_secret_key'

# =========================
# KONEKSI DATABASE
# =========================

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="db_dbd"
)

cursor = db.cursor()

# =========================
# LOAD MODEL AI
# =========================

model = joblib.load("model_dbd_baru.pkl")

# =========================
# HALAMAN UTAMA
# =========================

@app.route('/')
def home():

    return render_template('index.html')

# =========================
# LOGIN ADMIN
# =========================

@app.route('/login', methods=['GET', 'POST'])
def login():

    if 'login' in session:
        return redirect(url_for('riwayat'))

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        sql = """
        SELECT *
        FROM admin
        WHERE username=%s
        AND password=%s
        """

        cursor.execute(sql, (username, password))
        admin = cursor.fetchone()

        if admin:
            session['login'] = True
            session['username'] = username
            return redirect(url_for('riwayat'))

        else:
            return render_template(
                'login.html',
                error='Username atau Password Salah'
            )

    return render_template('login.html')

# =========================
# LOGIN DOKTER
# =========================

@app.route('/login_dokter', methods=['GET', 'POST'])
def login_dokter():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        sql = """
        SELECT *
        FROM dokter
        WHERE username=%s
        AND password=%s
        """

        cursor.execute(sql, (username, password))
        dokter = cursor.fetchone()

        if dokter:
            session["dokter"] = dokter[0]
            session["nama_dokter"] = dokter[1]
            return redirect(url_for("dashboard_dokter"))

        else:
            return render_template(
                "login_dokter.html",
                error="Username atau Password Salah"
            )

    return render_template("login_dokter.html")

# =========================
# DASHBOARD DOKTER
# =========================

@app.route('/dashboard_dokter')
def dashboard_dokter():

    if 'dokter' not in session:
        return redirect(url_for('login_dokter'))

    keyword      = request.args.get('keyword', '')
    filter_hasil = request.args.get('filter_hasil', '')

    sql    = "SELECT * FROM riwayat WHERE nama_dokter=%s"
    params = [session['nama_dokter']]

    if keyword:
        sql += " AND nama_pasien LIKE %s"
        params.append("%" + keyword + "%")

    if filter_hasil:
        sql += " AND hasil=%s"
        params.append(filter_hasil)

    sql += " ORDER BY id DESC"

    cursor.execute(sql, params)
    data = cursor.fetchall()

    return render_template(
        'dashboard_dokter.html',
        data=data
    )

# =========================
# INPUT DATA LAB DOKTER
# =========================

@app.route('/input_lab/<int:id>', methods=['GET', 'POST'])
def input_lab(id):

    if 'dokter' not in session:
        return redirect(url_for('login_dokter'))

    if request.method == 'POST':

        # Bersihkan input: hapus titik pemisah ribuan
        def bersihkan_angka(val):
            if val:
                return val.replace('.', '').replace(',', '').strip()
            return val

        trombosit     = bersihkan_angka(request.form.get('trombosit'))
        hematokrit    = request.form.get('hematokrit')
        leukosit      = bersihkan_angka(request.form.get('leukosit'))
        ns1           = request.form.get('ns1')
        tekanan_darah = request.form.get('tekanan_darah')
        nadi          = request.form.get('nadi')

        # =========================
        # INTERPRETASI OTOMATIS
        # =========================

        warnings = []

        if trombosit and int(trombosit) < 100000:
            warnings.append("Trombosit sangat rendah (<100.000) — waspadai DBD berat")
        elif trombosit and int(trombosit) < 150000:
            warnings.append("Trombosit rendah (<150.000) — perlu pemantauan ketat")

        if hematokrit and float(hematokrit) > 47:
            warnings.append("Hematokrit tinggi — indikasi kebocoran plasma")

        if leukosit and int(leukosit) < 4000:
            warnings.append("Leukosit rendah — indikasi infeksi virus")

        if ns1 == 'Positif':
            warnings.append("NS1 Antigen Positif — konfirmasi DBD")

        status_lab = 'Lab Lengkap'
        catatan    = "; ".join(warnings) if warnings else "Nilai lab dalam batas normal"

        sql = """
        UPDATE riwayat SET
            trombosit=%s,
            hematokrit=%s,
            leukosit=%s,
            ns1=%s,
            tekanan_darah=%s,
            nadi=%s,
            status_lab=%s,
            catatan_dokter=%s
        WHERE id=%s
        """

        cursor.execute(sql, (
            trombosit, hematokrit, leukosit,
            ns1, tekanan_darah, nadi,
            status_lab, catatan, id
        ))
        db.commit()

        return redirect(url_for('dashboard_dokter'))

    # GET: ambil data pasien
    cursor.execute("SELECT * FROM riwayat WHERE id=%s", (id,))
    pasien = cursor.fetchone()

    return render_template('input_lab.html', pasien=pasien)

# =========================
# PREDIKSI AI
# =========================

@app.route('/predict', methods=['POST'])
def predict():

    try:

        nama_pasien = request.form['nama_pasien']
        nama_dokter = session.get("nama_dokter", "-")

        umur          = int(request.form['umur'])
        jenis_kelamin = int(request.form['jenis_kelamin'])

        demam               = int(request.form['demam'])
        mual                = int(request.form['mual'])
        muntah              = int(request.form['muntah'])
        ruam                = int(request.form['ruam'])
        nyeri_otot          = int(request.form['nyeri_otot'])
        sakit_kepala        = int(request.form['sakit_kepala'])
        lemas               = int(request.form['lemas'])
        mimisan             = int(request.form['mimisan'])

        lama_demam          = int(request.form['lama_demam'])
        nyeri_belakang_mata = int(request.form['nyeri_belakang_mata'])
        nafsu_makan_menurun = int(request.form['nafsu_makan_menurun'])
        pendarahan_gusi     = int(request.form['pendarahan_gusi'])

        suhu_tubuh = float(request.form['suhu_tubuh'])

        # =========================
        # DATA LAB (OPSIONAL)
        # Kalau tidak diisi, pakai nilai normal
        # =========================

        def bersihkan_angka(val):
            if val and val.strip():
                return val.replace('.', '').replace(',', '').strip()
            return None

        trombosit_raw  = bersihkan_angka(request.form.get('trombosit', ''))
        hematokrit_raw = request.form.get('hematokrit', '').strip()
        leukosit_raw   = bersihkan_angka(request.form.get('leukosit', ''))
        ns1_raw        = request.form.get('ns1', '').strip()

        ada_data_lab = bool(trombosit_raw or hematokrit_raw or leukosit_raw or ns1_raw)

        if ada_data_lab:
            # Data lab diisi: pakai nilai asli
            trombosit  = int(trombosit_raw)   if trombosit_raw  else 200000
            hematokrit = float(hematokrit_raw) if hematokrit_raw else 42.0
            leukosit   = int(leukosit_raw)    if leukosit_raw   else 7000
            ns1        = 1 if ns1_raw == 'Positif' else 0
        else:
            # Data lab TIDAK diisi: gunakan nilai median dataset training
            # supaya tidak bias ke arah "normal" dan tidak menarik hasil ke Tidak DBD
            trombosit  = 175000
            hematokrit = 44.0
            leukosit   = 6000
            ns1        = 0

        # =========================
        # DATA UNTUK MODEL
        # =========================

        data = pd.DataFrame([{
            'umur': umur,
            'jenis_kelamin': jenis_kelamin,
            'demam': demam,
            'mual': mual,
            'muntah': muntah,
            'ruam': ruam,
            'nyeri_otot': nyeri_otot,
            'sakit_kepala': sakit_kepala,
            'lemas': lemas,
            'mimisan': mimisan,
            'lama_demam': lama_demam,
            'nyeri_belakang_mata': nyeri_belakang_mata,
            'nafsu_makan_menurun': nafsu_makan_menurun,
            'pendarahan_gusi': pendarahan_gusi,
            'suhu_tubuh': suhu_tubuh,
            'trombosit': trombosit,
            'hematokrit': hematokrit,
            'leukosit': leukosit,
            'ns1': ns1
        }])

        hasil        = model.predict(data)[0]
        probabilitas = model.predict_proba(data)[0]
        confidence   = round(max(probabilitas) * 100, 2)

        if umur < 12:
            kategori_usia = "Anak-anak"
        else:
            kategori_usia = "Dewasa"

        # =========================
        # DESKRIPSI DBD (selalu ditampilkan)
        # =========================

        deskripsi_dbd = """
Demam Berdarah Dengue (DBD) adalah penyakit infeksi yang disebabkan oleh virus dengue
melalui gigitan nyamuk Aedes aegypti. Penyakit ini ditandai dengan demam tinggi mendadak,
nyeri otot dan sendi, ruam kulit, hingga risiko perdarahan dan penurunan trombosit pada
kasus yang lebih berat. DBD dapat menyerang segala usia, namun anak-anak dan lansia
memiliki risiko komplikasi yang lebih tinggi.
"""

        # =========================
        # LOGIC BERDASARKAN HASIL + CONFIDENCE + USIA
        # =========================

        if hasil == "DBD":

            if confidence >= 85:
                tingkat = "tinggi"
                pesan_urgensi = "Segera periksakan diri ke dokter atau rumah sakit dalam 24 jam ke depan."
            elif confidence >= 65:
                tingkat = "sedang"
                pesan_urgensi = "Disarankan untuk segera berkonsultasi dengan dokter dalam 1-2 hari."
            else:
                tingkat = "rendah-sedang"
                pesan_urgensi = "Meskipun tingkat keyakinan model belum tinggi, tetap disarankan periksa ke dokter untuk konfirmasi lebih lanjut."

            if umur < 12:
                catatan_usia = "Pada anak-anak, DBD berisiko lebih tinggi mengalami komplikasi seperti syok dengue. Pantau kondisi anak secara ketat dan segera ke IGD jika muncul tanda bahaya seperti muntah terus-menerus, nyeri perut hebat, atau gelisah berlebihan."
            elif umur >= 60:
                catatan_usia = "Pada lansia, DBD dapat memperberat kondisi penyakit penyerta yang sudah ada. Pemantauan ketat dan konsultasi dokter sangat dianjurkan."
            else:
                catatan_usia = "Tetap pantau kondisi tubuh secara berkala dan jangan menunda pemeriksaan medis jika gejala memburuk."

            penjelasan = f"""
Pasien termasuk kategori {kategori_usia}.
Berdasarkan analisis Machine Learning dengan tingkat keyakinan {tingkat} ({confidence}%),
pasien memiliki indikasi Demam Berdarah Dengue (DBD).

{pesan_urgensi}

{catatan_usia}
"""

            pengobatan = """
1. Banyak minum air putih (minimal 2-3 liter per hari)
2. Istirahat total, hindari aktivitas berat
3. Konsumsi makanan bergizi dan mudah dicerna
4. Pantau suhu tubuh setiap 4-6 jam
5. Kompres hangat jika demam tinggi
6. Hindari obat pereda nyeri golongan NSAID (seperti aspirin/ibuprofen)
7. Segera ke dokter atau rumah sakit untuk pemeriksaan lanjutan
"""

            kapan_ke_dokter = """
Segera ke IGD/Rumah Sakit jika muncul tanda bahaya berikut:
- Nyeri perut hebat dan terus-menerus
- Muntah berulang (lebih dari 3 kali dalam 24 jam)
- Perdarahan (mimisan, gusi berdarah, BAB hitam)
- Tubuh terasa sangat lemas atau gelisah
- Tangan dan kaki terasa dingin dan lembab
- Penurunan kesadaran
"""

        else:

            if confidence >= 85:
                tingkat = "tinggi"
            elif confidence >= 65:
                tingkat = "sedang"
            else:
                tingkat = "rendah-sedang"

            if umur < 12:
                catatan_usia = "Meskipun saat ini tidak terindikasi DBD, tetap pantau kondisi anak. Demam pada anak perlu diawasi karena gejala DBD bisa muncul belakangan."
            elif umur >= 60:
                catatan_usia = "Tetap jaga daya tahan tubuh dan periksa ke dokter jika demam berlanjut lebih dari 3 hari."
            else:
                catatan_usia = "Tetap jaga kesehatan dan waspadai gejala lain yang mungkin muncul."

            penjelasan = f"""
Pasien termasuk kategori {kategori_usia}.
Berdasarkan analisis Machine Learning dengan tingkat keyakinan {tingkat} ({confidence}%),
pasien tidak menunjukkan indikasi kuat Demam Berdarah Dengue (DBD).

{catatan_usia}
"""

            pengobatan = """
1. Istirahat cukup
2. Minum air putih yang cukup
3. Konsumsi makanan bergizi
4. Konsumsi vitamin bila diperlukan
5. Periksa ke dokter jika gejala memburuk atau demam berlanjut
"""

            kapan_ke_dokter = """
Tetap periksa ke dokter jika:
- Demam berlanjut lebih dari 3 hari
- Muncul gejala baru seperti ruam, mimisan, atau nyeri sendi
- Kondisi tubuh terasa semakin lemas
- Ingin memastikan diagnosis dengan pemeriksaan laboratorium
"""

        # =========================
        # SIMPAN KE DATABASE
        # =========================

        # Status lab
        if ada_data_lab:
            status_lab = 'Lab Lengkap'
        else:
            status_lab = 'Menunggu Lab'

        sql = """
        INSERT INTO riwayat
        (
            nama_pasien,
            demam,
            mual,
            muntah,
            ruam,
            nyeri_otot,
            sakit_kepala,
            lemas,
            mimisan,
            hasil,
            umur,
            jenis_kelamin,
            lama_demam,
            nyeri_belakang_mata,
            nafsu_makan_menurun,
            pendarahan_gusi,
            suhu_tubuh,
            nama_dokter,
            status_lab,
            trombosit,
            hematokrit,
            leukosit,
            ns1
        )
        VALUES
        (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """

        val = (
            nama_pasien,
            demam,
            mual,
            muntah,
            ruam,
            nyeri_otot,
            sakit_kepala,
            lemas,
            mimisan,
            hasil,
            umur,
            jenis_kelamin,
            lama_demam,
            nyeri_belakang_mata,
            nafsu_makan_menurun,
            pendarahan_gusi,
            suhu_tubuh,
            nama_dokter,
            status_lab,
            trombosit_raw if trombosit_raw else None,
            hematokrit_raw if hematokrit_raw else None,
            leukosit_raw if leukosit_raw else None,
            ns1_raw if ns1_raw else None
        )

        cursor.execute(sql, val)
        db.commit()

        return render_template(
            'index.html',
            prediksi=hasil,
            confidence=confidence,
            penjelasan=penjelasan,
            pengobatan=pengobatan,
            deskripsi_dbd=deskripsi_dbd,
            kapan_ke_dokter=kapan_ke_dokter
        )

    except Exception as e:
        return f"Terjadi Error: {str(e)}"

# =========================
# CHATBOT RULE BASED
# =========================

@app.route('/chatbot', methods=['POST'])
def chatbot():

    pesan   = request.form['pesan'].lower()
    jawaban = "Maaf, saya belum memahami pertanyaan Anda."

    if "apa yang dirasakan" in pesan:
        jawaban = """
Penderita DBD biasanya merasakan:
- Demam tinggi mendadak
- Tubuh lemas
- Nyeri otot dan sendi
- Sakit kepala
- Mual dan muntah
- Ruam merah pada kulit
"""

    elif "gejala" in pesan:
        jawaban = """
Gejala DBD meliputi:
- Demam tinggi
- Mual
- Muntah
- Nyeri otot
- Mimisan
- Ruam kulit
- Lemas
"""

    elif "trombosit" in pesan:
        jawaban = """
Trombosit rendah merupakan tanda penting DBD.
Nilai normal trombosit: 150.000–400.000/µL.
Jika di bawah 100.000, segera ke dokter.
"""

    elif "demam" in pesan:
        jawaban = """
Demam tinggi merupakan gejala utama DBD.
Biasanya suhu tubuh mencapai 39-40°C.
"""

    elif "mual" in pesan:
        jawaban = """
Mual dan muntah dapat terjadi pada penderita DBD.
Disarankan makan makanan ringan dan banyak minum.
"""

    elif "mimisan" in pesan:
        jawaban = """
Mimisan dapat menjadi tanda perdarahan pada DBD.
Segera periksa ke dokter jika sering terjadi.
"""

    elif "pencegahan" in pesan:
        jawaban = """
Cara pencegahan DBD:
1. Menguras bak mandi
2. Menutup tempat air
3. Menghindari gigitan nyamuk
4. Menggunakan lotion anti nyamuk
"""

    elif "anak" in pesan:
        jawaban = """
Pada anak-anak, DBD dapat menyebabkan:
- Demam tinggi
- Anak lemas
- Nafsu makan menurun
- Risiko syok dengue lebih tinggi
"""

    elif "obat" in pesan:
        jawaban = """
Belum ada obat khusus DBD.
Penanganan utama adalah:
- Istirahat
- Banyak minum
- Pantau trombosit
- Pemeriksaan dokter
"""

    elif "makanan" in pesan:
        jawaban = """
Makanan yang baik untuk penderita DBD:
- Buah jambu
- Kurma
- Sayuran hijau
- Air putih yang cukup
"""

    elif "dbd" in pesan:
        jawaban = """
DBD adalah penyakit demam berdarah dengue
yang disebabkan oleh virus dengue
melalui gigitan nyamuk Aedes aegypti.
"""

    elif "halo" in pesan or "hai" in pesan:
        jawaban = """
Halo 👋
Saya adalah chatbot konsultasi DBD.
Silakan tanyakan seputar gejala, obat, atau pencegahan DBD.
"""

    return jsonify({"jawaban": jawaban})

# =========================
# DASHBOARD RIWAYAT ADMIN
# =========================

@app.route('/riwayat')
def riwayat():

    if 'login' not in session:
        return redirect(url_for('login'))

    keyword = request.args.get('keyword')

    if keyword:

        sql = """
        SELECT *
        FROM riwayat
        WHERE nama_pasien LIKE %s
        ORDER BY id DESC
        """

        cursor.execute(sql, ("%" + keyword + "%",))

    else:

        sql = """
        SELECT *
        FROM riwayat
        ORDER BY id DESC
        """

        cursor.execute(sql)

    data = cursor.fetchall()

    # =========================
    # STATISTIK
    # =========================

    cursor.execute("SELECT COUNT(*) FROM riwayat")
    total_pasien = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM riwayat WHERE hasil='DBD'")
    total_dbd = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM riwayat WHERE hasil='Tidak DBD'")
    total_nondbd = cursor.fetchone()[0]

    return render_template(
        'riwayat.html',
        riwayat=data,
        total_pasien=total_pasien,
        total_dbd=total_dbd,
        total_nondbd=total_nondbd
    )

# =========================
# HAPUS DATA
# =========================

@app.route('/hapus/<int:id>')
def hapus(id):

    if 'login' not in session:
        return redirect(url_for('login'))

    cursor.execute("DELETE FROM riwayat WHERE id=%s", (id,))
    db.commit()

    return redirect(url_for('riwayat'))

# =========================
# LOGOUT ADMIN
# =========================

@app.route('/logout')
def logout():

    session.clear()
    return redirect(url_for('login'))

# =========================
# LOGOUT DOKTER
# =========================

@app.route('/logout_dokter')
def logout_dokter():

    session.pop("dokter", None)
    session.pop("nama_dokter", None)
    return redirect(url_for('home'))

# =========================
# RUN FLASK
# =========================

if __name__ == '__main__':

    app.run(debug=True)