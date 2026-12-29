import os
import secrets
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from urllib.parse import urlparse, parse_qs

from db import init_db, get_conn, hash_pw
from templates import (
    render_home,
    render_corporate,
    render_services,
    render_doctors,
    render_doctor_detail,
    render_gallery,
    render_articles,
    render_contact,
)
from admin_templates import (
    render_admin_login,
    render_admin_pages,
    render_admin_articles,
    render_admin_gallery,
    render_admin_services,
    render_admin_doctors,
    render_admin_messages,
    render_admin_appointments,
    render_admin_patients,
    render_admin_transfers,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
SESSIONS = {}


def load_settings(conn):
    rows = conn.execute("SELECT key, value FROM site_settings").fetchall()
    return {r["key"]: r["value"] for r in rows}


def get_stats(conn):
    return {
        "appointments": conn.execute("SELECT COUNT(*) FROM appointments").fetchone()[0],
        "pending_apps": conn.execute("SELECT COUNT(*) FROM appointments WHERE status='Beklemede'").fetchone()[0],
        "patients": conn.execute("SELECT COUNT(*) FROM patients").fetchone()[0],
        "transfers": conn.execute("SELECT COUNT(*) FROM transfers").fetchone()[0],
        "content": (
            conn.execute("SELECT COUNT(*) FROM pages").fetchone()[0]
            + conn.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
            + conn.execute("SELECT COUNT(*) FROM gallery").fetchone()[0]
        ),
    }


class CMSHandler(BaseHTTPRequestHandler):
    def get_lang(self, query):
        lang = query.get("lang", ["tr"])[0]
        return "en" if lang == "en" else "tr"

    def get_session_user(self):
        cookie_header = self.headers.get("Cookie", "")
        if not cookie_header:
            return None
        cookie = SimpleCookie()
        cookie.load(cookie_header)
        morsel = cookie.get("cms_session")
        if morsel and morsel.value in SESSIONS:
            return SESSIONS[morsel.value]
        return None

    def send_html(self, html_str, status=200, extra_headers=None):
        data = html_str.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def redirect(self, location, extra_headers=None):
        self.send_response(302)
        self.send_header("Location", location)
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()

    def read_post_data(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode("utf-8")
        parsed = parse_qs(raw, keep_blank_values=True)
        return {k: v[0] for k, v in parsed.items()}

    def serve_static(self, rel_path):
        safe_path = os.path.normpath(rel_path).lstrip("\\/")
        full_path = os.path.abspath(os.path.join(STATIC_DIR, safe_path))
        if not full_path.startswith(os.path.abspath(STATIC_DIR)) or not os.path.isfile(full_path):
            self.send_html("<h1>404 Not Found</h1>", status=404)
            return
        mime, _ = mimetypes.guess_type(full_path)
        with open(full_path, "rb") as f:
            data = f.read()
        self.send_response(200)
        self.send_header("Content-Type", mime or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path.startswith("/static/"):
            self.serve_static(path[len("/static/"):])
            return

        conn = get_conn()
        try:
            settings = load_settings(conn)
            lang = self.get_lang(query)

            # Public 7 Pages
            if path == "/":
                page = conn.execute("SELECT * FROM pages WHERE slug='home'").fetchone()
                services = conn.execute("SELECT * FROM services ORDER BY id").fetchall()
                photos = conn.execute("SELECT * FROM gallery WHERE media_type='photo' ORDER BY id").fetchall()
                articles = conn.execute("SELECT * FROM articles ORDER BY id DESC").fetchall()
                self.send_html(render_home(page, services, photos, articles, settings, lang))
                return

            if path == "/kurumsal":
                page = conn.execute("SELECT * FROM pages WHERE slug='corporate'").fetchone()
                self.send_html(render_corporate(page, settings, lang))
                return

            if path == "/tibbi-birimler":
                page = conn.execute("SELECT * FROM pages WHERE slug='services'").fetchone()
                services = conn.execute("SELECT * FROM services ORDER BY id").fetchall()
                self.send_html(render_services(page, services, settings, lang))
                return

            if path == "/doktorlar":
                page = conn.execute("SELECT * FROM pages WHERE slug='doctors'").fetchone()
                doctors = conn.execute("SELECT * FROM doctors ORDER BY id").fetchall()
                self.send_html(render_doctors(page, doctors, settings, lang))
                return

            if path.startswith("/doktor/"):
                doc_id = path[len("/doktor/"):].strip("/")
                if doc_id.isdigit():
                    doctor = conn.execute("SELECT * FROM doctors WHERE id=?", (doc_id,)).fetchone()
                    if doctor:
                        self.send_html(render_doctor_detail(doctor, settings, lang))
                        return

            if path == "/galeri":
                page = conn.execute("SELECT * FROM pages WHERE slug='gallery'").fetchone()
                items = conn.execute("SELECT * FROM gallery ORDER BY id").fetchall()
                self.send_html(render_gallery(page, items, settings, lang))
                return

            if path == "/makaleler":
                page = conn.execute("SELECT * FROM pages WHERE slug='articles'").fetchone()
                articles = conn.execute("SELECT * FROM articles ORDER BY id DESC").fetchall()
                self.send_html(render_articles(page, articles, settings, lang))
                return

            if path == "/iletisim":
                page = conn.execute("SELECT * FROM pages WHERE slug='contact'").fetchone()
                sent = query.get("sent", ["0"])[0] == "1"
                prefill_plan = query.get("plan", [""])[0]
                prefill_doctor = query.get("doctor", [""])[0]
                self.send_html(render_contact(page, settings, lang, sent=sent, prefill_plan=prefill_plan, prefill_doctor=prefill_doctor))
                return

            # Admin Auth & Routes
            if path == "/admin/login":
                self.send_html(render_admin_login())
                return

            if path == "/admin/logout":
                cookie_header = self.headers.get("Cookie", "")
                if cookie_header:
                    c = SimpleCookie()
                    c.load(cookie_header)
                    m = c.get("cms_session")
                    if m and m.value in SESSIONS:
                        del SESSIONS[m.value]
                self.redirect("/admin/login", {"Set-Cookie": "cms_session=; Path=/; Max-Age=0"})
                return

            if path.startswith("/admin"):
                user = self.get_session_user()
                if not user:
                    self.redirect("/admin/login")
                    return

                notice = query.get("notice", [""])[0]
                stats = get_stats(conn)

                if path == "/admin":
                    pages = conn.execute("SELECT * FROM pages").fetchall()
                    edit_slug = query.get("edit", [None])[0]
                    selected = conn.execute("SELECT * FROM pages WHERE slug=?", (edit_slug,)).fetchone() if edit_slug else None
                    self.send_html(render_admin_pages(pages, settings, selected, notice, stats))
                    return

                if path == "/admin/appointments":
                    apps = conn.execute("SELECT * FROM appointments ORDER BY id DESC").fetchall()
                    services = conn.execute("SELECT * FROM services ORDER BY id").fetchall()
                    doctors = conn.execute("SELECT * FROM doctors ORDER BY id").fetchall()
                    self.send_html(render_admin_appointments(apps, services, doctors, notice, stats))
                    return

                if path == "/admin/patients":
                    patients = conn.execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
                    doctors = conn.execute("SELECT * FROM doctors ORDER BY id").fetchall()
                    self.send_html(render_admin_patients(patients, doctors, notice, stats))
                    return

                if path == "/admin/transfers":
                    transfers = conn.execute("SELECT * FROM transfers ORDER BY id DESC").fetchall()
                    self.send_html(render_admin_transfers(transfers, notice, stats))
                    return

                if path == "/admin/articles":
                    articles = conn.execute("SELECT * FROM articles ORDER BY id DESC").fetchall()
                    edit_id = query.get("edit", [None])[0]
                    selected = conn.execute("SELECT * FROM articles WHERE id=?", (edit_id,)).fetchone() if edit_id else None
                    self.send_html(render_admin_articles(articles, selected, notice, stats))
                    return

                if path == "/admin/gallery":
                    items = conn.execute("SELECT * FROM gallery ORDER BY id DESC").fetchall()
                    edit_id = query.get("edit", [None])[0]
                    selected = conn.execute("SELECT * FROM gallery WHERE id=?", (edit_id,)).fetchone() if edit_id else None
                    self.send_html(render_admin_gallery(items, selected, notice, stats))
                    return

                if path == "/admin/services":
                    services = conn.execute("SELECT * FROM services ORDER BY id DESC").fetchall()
                    edit_id = query.get("edit", [None])[0]
                    selected = conn.execute("SELECT * FROM services WHERE id=?", (edit_id,)).fetchone() if edit_id else None
                    self.send_html(render_admin_services(services, selected, notice, stats))
                    return

                if path == "/admin/doctors":
                    doctors = conn.execute("SELECT * FROM doctors ORDER BY id DESC").fetchall()
                    edit_id = query.get("edit", [None])[0]
                    selected = conn.execute("SELECT * FROM doctors WHERE id=?", (edit_id,)).fetchone() if edit_id else None
                    self.send_html(render_admin_doctors(doctors, selected, notice, stats))
                    return

                if path == "/admin/messages":
                    messages = conn.execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
                    self.send_html(render_admin_messages(messages, notice, stats))
                    return

            self.send_html("<h1>404 - Sayfa Bulunamadı</h1>", status=404)
        finally:
            conn.close()

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)
        form = self.read_post_data()

        conn = get_conn()
        try:
            # Public Contact & Appointment Form
            if path == "/iletisim":
                lang = self.get_lang(query)
                conn.execute(
                    "INSERT INTO messages (name, email, phone, message) VALUES (?, ?, ?, ?)",
                    (form.get("name", ""), form.get("email", ""), form.get("phone", ""), form.get("message", "")),
                )
                if form.get("app_date"):
                    needs_tr = 1 if form.get("needs_transfer") == "1" else 0
                    conn.execute(
                        "INSERT INTO appointments (patient_name, country, phone, email, department, doctor, app_date, app_time, needs_transfer, notes, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (
                            form.get("name", ""),
                            form.get("country", "") or "Türkiye",
                            form.get("phone", "") or "-",
                            form.get("email", ""),
                            "Ağız ve Diş Sağlığı Muayenesi",
                            form.get("doctor", "") or "İlk Müsait Uzman",
                            form.get("app_date", ""),
                            form.get("app_time", "") or "10:30",
                            needs_tr,
                            form.get("message", ""),
                            "Beklemede",
                        ),
                    )
                    if needs_tr:
                        conn.execute(
                            "INSERT INTO transfers (patient_name, airport, flight_code, arrival_datetime, hotel_name, vehicle_driver, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                            (
                                form.get("name", ""),
                                form.get("airport", "IST - İstanbul Havalimanı"),
                                form.get("flight_code", "") or "Bekleniyor",
                                f"{form.get('app_date', '')} {form.get('app_time', '10:30')}",
                                "Anlaşmalı Otel (Planlanacak)",
                                "Mercedes Vito VIP • Atanacak",
                                "Planlandı",
                            ),
                        )
                conn.commit()
                self.redirect(f"/iletisim?lang={lang}&sent=1")
                return

            # Admin Login
            if path == "/admin/login":
                username = form.get("username", "").strip()
                password = form.get("password", "")
                row = conn.execute(
                    "SELECT * FROM users WHERE username=? AND password_hash=?",
                    (username, hash_pw(password)),
                ).fetchone()
                if not row:
                    self.send_html(render_admin_login("Hatalı kullanıcı adı veya parola."), status=401)
                    return
                token = secrets.token_hex(24)
                SESSIONS[token] = username
                self.redirect("/admin", {"Set-Cookie": f"cms_session={token}; Path=/; HttpOnly"})
                return

            # Protected Admin Actions
            if path.startswith("/admin"):
                if not self.get_session_user():
                    self.redirect("/admin/login")
                    return

                if path == "/admin/pages/save":
                    conn.execute(
                        "UPDATE pages SET title_tr=?, title_en=?, subtitle_tr=?, subtitle_en=?, body_tr=?, body_en=? WHERE slug=?",
                        (
                            form.get("title_tr", ""),
                            form.get("title_en", ""),
                            form.get("subtitle_tr", ""),
                            form.get("subtitle_en", ""),
                            form.get("body_tr", ""),
                            form.get("body_en", ""),
                            form.get("slug", ""),
                        ),
                    )
                    conn.commit()
                    self.redirect("/admin?notice=Sayfa+icerigi+guncellendi")
                    return

                if path == "/admin/settings/save":
                    for k in ["brand_name", "logo_url", "slogan", "phone", "email", "address_tr", "address_en", "home_video_url"]:
                        if k in form:
                            conn.execute("INSERT OR REPLACE INTO site_settings (key, value) VALUES (?, ?)", (k, form[k]))
                    conn.commit()
                    self.redirect("/admin?notice=Genel+ayarlar+kaydedildi")
                    return

                if path == "/admin/articles/add":
                    conn.execute(
                        "INSERT INTO articles (title_tr, title_en, category_tr, category_en, tags_tr, tags_en, content_tr, content_en) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (
                            form.get("title_tr", ""),
                            form.get("title_en", ""),
                            form.get("category_tr", ""),
                            form.get("category_en", ""),
                            form.get("tags_tr", ""),
                            form.get("tags_en", ""),
                            form.get("content_tr", ""),
                            form.get("content_en", ""),
                        ),
                    )
                    conn.commit()
                    self.redirect("/admin/articles?notice=Yeni+makale+yayinlandi")
                    return

                if path == "/admin/articles/edit":
                    conn.execute(
                        "UPDATE articles SET title_tr=?, title_en=?, category_tr=?, category_en=?, tags_tr=?, tags_en=?, content_tr=?, content_en=? WHERE id=?",
                        (
                            form.get("title_tr", ""),
                            form.get("title_en", ""),
                            form.get("category_tr", ""),
                            form.get("category_en", ""),
                            form.get("tags_tr", ""),
                            form.get("tags_en", ""),
                            form.get("content_tr", ""),
                            form.get("content_en", ""),
                            form.get("id"),
                        ),
                    )
                    conn.commit()
                    self.redirect("/admin/articles?notice=Makale+guncellendi")
                    return

                if path == "/admin/articles/delete":
                    conn.execute("DELETE FROM articles WHERE id=?", (form.get("id"),))
                    conn.commit()
                    self.redirect("/admin/articles?notice=Makale+silindi")
                    return

                if path == "/admin/gallery/add":
                    conn.execute(
                        "INSERT INTO gallery (media_type, title_tr, title_en, desc_tr, desc_en, media_url) VALUES (?, ?, ?, ?, ?, ?)",
                        (
                            form.get("media_type", "photo"),
                            form.get("title_tr", ""),
                            form.get("title_en", ""),
                            form.get("desc_tr", ""),
                            form.get("desc_en", ""),
                            form.get("media_url", ""),
                        ),
                    )
                    conn.commit()
                    self.redirect("/admin/gallery?notice=Galeri+ogesi+eklendi")
                    return

                if path == "/admin/gallery/edit":
                    conn.execute(
                        "UPDATE gallery SET media_type=?, title_tr=?, title_en=?, desc_tr=?, desc_en=?, media_url=? WHERE id=?",
                        (
                            form.get("media_type", "photo"),
                            form.get("title_tr", ""),
                            form.get("title_en", ""),
                            form.get("desc_tr", ""),
                            form.get("desc_en", ""),
                            form.get("media_url", ""),
                            form.get("id"),
                        ),
                    )
                    conn.commit()
                    self.redirect("/admin/gallery?notice=Galeri+ogesi+guncellendi")
                    return

                if path == "/admin/gallery/delete":
                    conn.execute("DELETE FROM gallery WHERE id=?", (form.get("id"),))
                    conn.commit()
                    self.redirect("/admin/gallery?notice=Galeri+ogesi+silindi")
                    return

                if path == "/admin/services/add":
                    conn.execute(
                        "INSERT INTO services (title_tr, title_en, desc_tr, desc_en, image_url) VALUES (?, ?, ?, ?, ?)",
                        (
                            form.get("title_tr", ""),
                            form.get("title_en", ""),
                            form.get("desc_tr", ""),
                            form.get("desc_en", ""),
                            form.get("image_url", ""),
                        ),
                    )
                    conn.commit()
                    self.redirect("/admin/services?notice=Tibbi+birim+eklendi")
                    return

                if path == "/admin/services/edit":
                    conn.execute(
                        "UPDATE services SET title_tr=?, title_en=?, desc_tr=?, desc_en=?, image_url=? WHERE id=?",
                        (form.get("title_tr", ""), form.get("title_en", ""), form.get("desc_tr", ""), form.get("desc_en", ""), form.get("image_url", ""), form.get("id")),
                    )
                    conn.commit()
                    self.redirect("/admin/services?notice=Tibbi+birim+guncellendi")
                    return

                if path == "/admin/services/delete":
                    conn.execute("DELETE FROM services WHERE id=?", (form.get("id"),))
                    conn.commit()
                    self.redirect("/admin/services?notice=Tibbi+birim+silindi")
                    return

                if path == "/admin/doctors/add":
                    conn.execute(
                        "INSERT INTO doctors (name, title_tr, title_en, bio_tr, bio_en, image_url) VALUES (?, ?, ?, ?, ?, ?)",
                        (
                            form.get("name", ""),
                            form.get("title_tr", ""),
                            form.get("title_en", ""),
                            form.get("bio_tr", ""),
                            form.get("bio_en", ""),
                            form.get("image_url", ""),
                        ),
                    )
                    conn.commit()
                    self.redirect("/admin/doctors?notice=Doktor+eklendi")
                    return

                if path == "/admin/doctors/edit":
                    conn.execute(
                        "UPDATE doctors SET name=?, title_tr=?, title_en=?, bio_tr=?, bio_en=?, image_url=? WHERE id=?",
                        (form.get("name", ""), form.get("title_tr", ""), form.get("title_en", ""), form.get("bio_tr", ""), form.get("bio_en", ""), form.get("image_url", ""), form.get("id")),
                    )
                    conn.commit()
                    self.redirect("/admin/doctors?notice=Doktor+guncellendi")
                    return

                if path == "/admin/doctors/delete":
                    conn.execute("DELETE FROM doctors WHERE id=?", (form.get("id"),))
                    conn.commit()
                    self.redirect("/admin/doctors?notice=Doktor+silindi")
                    return

                if path == "/admin/appointments/add":
                    conn.execute(
                        "INSERT INTO appointments (patient_name, country, phone, email, department, doctor, app_date, app_time, needs_transfer, notes, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (
                            form.get("patient_name", ""),
                            form.get("country", ""),
                            form.get("phone", ""),
                            form.get("email", ""),
                            form.get("department", ""),
                            form.get("doctor", ""),
                            form.get("app_date", ""),
                            form.get("app_time", ""),
                            int(form.get("needs_transfer", "0")),
                            form.get("notes", ""),
                            "Beklemede",
                        ),
                    )
                    conn.commit()
                    self.redirect("/admin/appointments?notice=Randevu+olusturuldu")
                    return

                if path == "/admin/appointments/status":
                    conn.execute("UPDATE appointments SET status=? WHERE id=?", (form.get("status", "Beklemede"), form.get("id")))
                    conn.commit()
                    self.redirect("/admin/appointments?notice=Randevu+durumu+guncellendi")
                    return

                if path == "/admin/appointments/convert":
                    app_row = conn.execute("SELECT * FROM appointments WHERE id=?", (form.get("id"),)).fetchone()
                    if app_row:
                        code = f"RCT-2026-{200 + int(app_row['id'])}"
                        conn.execute(
                            "INSERT INTO patients (patient_code, full_name, country, treatment_plan, doctor, stage) VALUES (?, ?, ?, ?, ?, ?)",
                            (code, app_row["patient_name"], app_row["country"], app_row["notes"] or app_row["department"], app_row["doctor"], "Ön Değerlendirme"),
                        )
                        conn.execute("UPDATE appointments SET status='Onaylandı' WHERE id=?", (app_row["id"],))
                        conn.commit()
                    self.redirect("/admin/patients?notice=Randevu+hastaya+donusturuldu")
                    return

                if path == "/admin/appointments/delete":
                    conn.execute("DELETE FROM appointments WHERE id=?", (form.get("id"),))
                    conn.commit()
                    self.redirect("/admin/appointments?notice=Randevu+silindi")
                    return

                if path == "/admin/messages/delete":
                    conn.execute("DELETE FROM messages WHERE id=?", (form.get("id"),))
                    conn.commit()
                    self.redirect("/admin/messages?notice=Mesaj+silindi")
                    return

                if path == "/admin/patients/add":
                    conn.execute(
                        "INSERT INTO patients (patient_code, full_name, country, treatment_plan, doctor, stage) VALUES (?, ?, ?, ?, ?, ?)",
                        (
                            form.get("patient_code", ""),
                            form.get("full_name", ""),
                            form.get("country", ""),
                            form.get("treatment_plan", ""),
                            form.get("doctor", ""),
                            "Ön Değerlendirme",
                        ),
                    )
                    conn.commit()
                    self.redirect("/admin/patients?notice=Hasta+kaydi+eklendi")
                    return

                if path == "/admin/patients/stage":
                    conn.execute("UPDATE patients SET stage=? WHERE id=?", (form.get("stage", "Ön Değerlendirme"), form.get("id")))
                    conn.commit()
                    self.redirect("/admin/patients?notice=Hasta+sureci+guncellendi")
                    return

                if path == "/admin/patients/delete":
                    conn.execute("DELETE FROM patients WHERE id=?", (form.get("id"),))
                    conn.commit()
                    self.redirect("/admin/patients?notice=Hasta+kaydi+silindi")
                    return

                if path == "/admin/transfers/add":
                    conn.execute(
                        "INSERT INTO transfers (patient_name, airport, flight_code, arrival_datetime, hotel_name, vehicle_driver, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (
                            form.get("patient_name", ""),
                            form.get("airport", ""),
                            form.get("flight_code", ""),
                            form.get("arrival_datetime", ""),
                            form.get("hotel_name", ""),
                            form.get("vehicle_driver", ""),
                            "Planlandı",
                        ),
                    )
                    conn.commit()
                    self.redirect("/admin/transfers?notice=VIP+transfer+planlandi")
                    return

                if path == "/admin/transfers/status":
                    conn.execute("UPDATE transfers SET status=? WHERE id=?", (form.get("status", "Planlandı"), form.get("id")))
                    conn.commit()
                    self.redirect("/admin/transfers?notice=Transfer+durumu+guncellendi")
                    return

                if path == "/admin/transfers/delete":
                    conn.execute("DELETE FROM transfers WHERE id=?", (form.get("id"),))
                    conn.commit()
                    self.redirect("/admin/transfers?notice=Transfer+kaydi+silindi")
                    return

            self.send_html("<h1>404</h1>", status=404)
        finally:
            conn.close()


if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 8770))
    server = ThreadingHTTPServer(("0.0.0.0", port), CMSHandler)
    print(f"Right Choice Turkiye Dental CMS running at http://127.0.0.1:{port}")
    server.serve_forever()
