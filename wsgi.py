import os
import sys
import secrets
import mimetypes
from http.cookies import SimpleCookie
from urllib.parse import parse_qs

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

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

STATIC_DIR = os.path.join(BASE_DIR, "static")
SESSIONS = {}
init_db()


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


def get_session_user(environ):
    cookie_header = environ.get("HTTP_COOKIE", "")
    if not cookie_header:
        return None
    cookie = SimpleCookie()
    cookie.load(cookie_header)
    morsel = cookie.get("cms_session")
    if morsel and morsel.value in SESSIONS:
        return SESSIONS[morsel.value]
    return None


def resp_html(start_response, html_str, status="200 OK", extra_headers=None):
    data = html_str.encode("utf-8")
    headers = [("Content-Type", "text/html; charset=utf-8"), ("Content-Length", str(len(data)))]
    if extra_headers:
        headers.extend(extra_headers)
    start_response(status, headers)
    return [data]


def resp_redirect(start_response, location, extra_headers=None):
    headers = [("Location", location)]
    if extra_headers:
        headers.extend(extra_headers)
    start_response("302 Found", headers)
    return [b""]


def application(environ, start_response):
    method = environ.get("REQUEST_METHOD", "GET").upper()
    path = environ.get("PATH_INFO", "/")
    query = parse_qs(environ.get("QUERY_STRING", ""))
    lang = "en" if query.get("lang", ["tr"])[0] == "en" else "tr"

    if path.startswith("/static/"):
        rel = os.path.normpath(path[len("/static/"):]).lstrip("\\/")
        full = os.path.abspath(os.path.join(STATIC_DIR, rel))
        if not full.startswith(os.path.abspath(STATIC_DIR)) or not os.path.isfile(full):
            return resp_html(start_response, "<h1>404 Not Found</h1>", "404 Not Found")
        mime, _ = mimetypes.guess_type(full)
        with open(full, "rb") as f:
            data = f.read()
        start_response("200 OK", [("Content-Type", mime or "application/octet-stream"), ("Content-Length", str(len(data)))])
        return [data]

    conn = get_conn()
    try:
        settings = load_settings(conn)

        if method == "GET":
            if path == "/":
                page = conn.execute("SELECT * FROM pages WHERE slug='home'").fetchone()
                services = conn.execute("SELECT * FROM services ORDER BY id").fetchall()
                photos = conn.execute("SELECT * FROM gallery WHERE media_type='photo' ORDER BY id").fetchall()
                articles = conn.execute("SELECT * FROM articles ORDER BY id DESC").fetchall()
                return resp_html(start_response, render_home(page, services, photos, articles, settings, lang))

            if path == "/kurumsal":
                page = conn.execute("SELECT * FROM pages WHERE slug='corporate'").fetchone()
                return resp_html(start_response, render_corporate(page, settings, lang))

            if path == "/tibbi-birimler":
                page = conn.execute("SELECT * FROM pages WHERE slug='services'").fetchone()
                services = conn.execute("SELECT * FROM services ORDER BY id").fetchall()
                return resp_html(start_response, render_services(page, services, settings, lang))

            if path == "/doktorlar":
                page = conn.execute("SELECT * FROM pages WHERE slug='doctors'").fetchone()
                doctors = conn.execute("SELECT * FROM doctors ORDER BY id").fetchall()
                return resp_html(start_response, render_doctors(page, doctors, settings, lang))

            if path.startswith("/doktor/"):
                doc_id = path[len("/doktor/"):].strip("/")
                if doc_id.isdigit():
                    doctor = conn.execute("SELECT * FROM doctors WHERE id=?", (doc_id,)).fetchone()
                    if doctor:
                        return resp_html(start_response, render_doctor_detail(doctor, settings, lang))

            if path == "/galeri":
                page = conn.execute("SELECT * FROM pages WHERE slug='gallery'").fetchone()
                items = conn.execute("SELECT * FROM gallery ORDER BY id").fetchall()
                return resp_html(start_response, render_gallery(page, items, settings, lang))

            if path == "/makaleler":
                page = conn.execute("SELECT * FROM pages WHERE slug='articles'").fetchone()
                articles = conn.execute("SELECT * FROM articles ORDER BY id DESC").fetchall()
                return resp_html(start_response, render_articles(page, articles, settings, lang))

            if path == "/iletisim":
                page = conn.execute("SELECT * FROM pages WHERE slug='contact'").fetchone()
                sent = query.get("sent", ["0"])[0] == "1"
                prefill_plan = query.get("plan", [""])[0]
                prefill_doctor = query.get("doctor", [""])[0]
                return resp_html(start_response, render_contact(page, settings, lang, sent=sent, prefill_plan=prefill_plan, prefill_doctor=prefill_doctor))

            if path == "/admin/login":
                return resp_html(start_response, render_admin_login())

            if path == "/admin/logout":
                cookie_header = environ.get("HTTP_COOKIE", "")
                if cookie_header:
                    c = SimpleCookie()
                    c.load(cookie_header)
                    m = c.get("cms_session")
                    if m and m.value in SESSIONS:
                        del SESSIONS[m.value]
                return resp_redirect(start_response, "/admin/login", [("Set-Cookie", "cms_session=; Path=/; Max-Age=0")])

            if path.startswith("/admin"):
                if not get_session_user(environ):
                    return resp_redirect(start_response, "/admin/login")
                notice = query.get("notice", [""])[0]
                stats = get_stats(conn)

                if path == "/admin":
                    pages = conn.execute("SELECT * FROM pages").fetchall()
                    edit_slug = query.get("edit", [None])[0]
                    selected = conn.execute("SELECT * FROM pages WHERE slug=?", (edit_slug,)).fetchone() if edit_slug else None
                    return resp_html(start_response, render_admin_pages(pages, settings, selected, notice, stats))

                if path == "/admin/appointments":
                    apps = conn.execute("SELECT * FROM appointments ORDER BY id DESC").fetchall()
                    services = conn.execute("SELECT * FROM services ORDER BY id").fetchall()
                    doctors = conn.execute("SELECT * FROM doctors ORDER BY id").fetchall()
                    return resp_html(start_response, render_admin_appointments(apps, services, doctors, notice, stats))

                if path == "/admin/patients":
                    patients = conn.execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
                    doctors = conn.execute("SELECT * FROM doctors ORDER BY id").fetchall()
                    return resp_html(start_response, render_admin_patients(patients, doctors, notice, stats))

                if path == "/admin/transfers":
                    transfers = conn.execute("SELECT * FROM transfers ORDER BY id DESC").fetchall()
                    return resp_html(start_response, render_admin_transfers(transfers, notice, stats))

                if path == "/admin/articles":
                    articles = conn.execute("SELECT * FROM articles ORDER BY id DESC").fetchall()
                    edit_id = query.get("edit", [None])[0]
                    selected = conn.execute("SELECT * FROM articles WHERE id=?", (edit_id,)).fetchone() if edit_id else None
                    return resp_html(start_response, render_admin_articles(articles, selected, notice, stats))

                if path == "/admin/gallery":
                    items = conn.execute("SELECT * FROM gallery ORDER BY id DESC").fetchall()
                    edit_id = query.get("edit", [None])[0]
                    selected = conn.execute("SELECT * FROM gallery WHERE id=?", (edit_id,)).fetchone() if edit_id else None
                    return resp_html(start_response, render_admin_gallery(items, selected, notice, stats))

                if path == "/admin/services":
                    services = conn.execute("SELECT * FROM services ORDER BY id DESC").fetchall()
                    edit_id = query.get("edit", [None])[0]
                    selected = conn.execute("SELECT * FROM services WHERE id=?", (edit_id,)).fetchone() if edit_id else None
                    return resp_html(start_response, render_admin_services(services, selected, notice, stats))

                if path == "/admin/doctors":
                    doctors = conn.execute("SELECT * FROM doctors ORDER BY id DESC").fetchall()
                    edit_id = query.get("edit", [None])[0]
                    selected = conn.execute("SELECT * FROM doctors WHERE id=?", (edit_id,)).fetchone() if edit_id else None
                    return resp_html(start_response, render_admin_doctors(doctors, selected, notice, stats))

                if path == "/admin/messages":
                    messages = conn.execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
                    return resp_html(start_response, render_admin_messages(messages, notice, stats))

            return resp_html(start_response, "<h1>404 - Sayfa Bulunamadı</h1>", "404 Not Found")

        if method == "POST":
            length = int(environ.get("CONTENT_LENGTH") or 0)
            raw = environ["wsgi.input"].read(length).decode("utf-8")
            form = {k: v[0] for k, v in parse_qs(raw, keep_blank_values=True).items()}

            if path == "/iletisim":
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
                                form.get("airport", "AYT - Antalya Havalimanı"),
                                form.get("flight_code", "") or "Bekleniyor",
                                f"{form.get('app_date', '')} {form.get('app_time', '10:30')}",
                                "Anlaşmalı Otel (Planlanacak)",
                                "Mercedes Vito VIP • Atanacak",
                                "Planlandı",
                            ),
                        )
                conn.commit()
                return resp_redirect(start_response, f"/iletisim?lang={lang}&sent=1")

            if path == "/admin/login":
                username = form.get("username", "").strip()
                password = form.get("password", "")
                row = conn.execute("SELECT * FROM users WHERE username=? AND password_hash=?", (username, hash_pw(password))).fetchone()
                if not row:
                    return resp_html(start_response, render_admin_login("Hatalı kullanıcı adı veya parola."), "401 Unauthorized")
                token = secrets.token_hex(24)
                SESSIONS[token] = username
                return resp_redirect(start_response, "/admin", [("Set-Cookie", f"cms_session={token}; Path=/; HttpOnly")])

            if path.startswith("/admin"):
                if not get_session_user(environ):
                    return resp_redirect(start_response, "/admin/login")

                if path == "/admin/pages/save":
                    conn.execute(
                        "UPDATE pages SET title_tr=?, title_en=?, subtitle_tr=?, subtitle_en=?, body_tr=?, body_en=? WHERE slug=?",
                        (form.get("title_tr", ""), form.get("title_en", ""), form.get("subtitle_tr", ""), form.get("subtitle_en", ""), form.get("body_tr", ""), form.get("body_en", ""), form.get("slug", "")),
                    )
                    conn.commit()
                    return resp_redirect(start_response, "/admin?notice=Sayfa+icerigi+guncellendi")

                if path == "/admin/settings/save":
                    for k in ["brand_name", "logo_url", "slogan", "phone", "email", "address_tr", "address_en", "home_video_url"]:
                        if k in form:
                            conn.execute("INSERT OR REPLACE INTO site_settings (key, value) VALUES (?, ?)", (k, form[k]))
                    conn.commit()
                    return resp_redirect(start_response, "/admin?notice=Genel+ayarlar+kaydedildi")

                if path == "/admin/articles/add":
                    conn.execute(
                        "INSERT INTO articles (title_tr, title_en, category_tr, category_en, tags_tr, tags_en, content_tr, content_en) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (form.get("title_tr", ""), form.get("title_en", ""), form.get("category_tr", ""), form.get("category_en", ""), form.get("tags_tr", ""), form.get("tags_en", ""), form.get("content_tr", ""), form.get("content_en", "")),
                    )
                    conn.commit()
                    return resp_redirect(start_response, "/admin/articles?notice=Yeni+makale+yayinlandi")

                if path == "/admin/articles/edit":
                    conn.execute(
                        "UPDATE articles SET title_tr=?, title_en=?, category_tr=?, category_en=?, tags_tr=?, tags_en=?, content_tr=?, content_en=? WHERE id=?",
                        (form.get("title_tr", ""), form.get("title_en", ""), form.get("category_tr", ""), form.get("category_en", ""), form.get("tags_tr", ""), form.get("tags_en", ""), form.get("content_tr", ""), form.get("content_en", ""), form.get("id")),
                    )
                    conn.commit()
                    return resp_redirect(start_response, "/admin/articles?notice=Makale+guncellendi")

                if path == "/admin/articles/delete":
                    conn.execute("DELETE FROM articles WHERE id=?", (form.get("id"),))
                    conn.commit()
                    return resp_redirect(start_response, "/admin/articles?notice=Makale+silindi")

                if path == "/admin/gallery/add":
                    conn.execute(
                        "INSERT INTO gallery (media_type, title_tr, title_en, desc_tr, desc_en, media_url) VALUES (?, ?, ?, ?, ?, ?)",
                        (form.get("media_type", "photo"), form.get("title_tr", ""), form.get("title_en", ""), form.get("desc_tr", ""), form.get("desc_en", ""), form.get("media_url", "")),
                    )
                    conn.commit()
                    return resp_redirect(start_response, "/admin/gallery?notice=Galeri+ogesi+eklendi")

                if path == "/admin/gallery/edit":
                    conn.execute(
                        "UPDATE gallery SET media_type=?, title_tr=?, title_en=?, desc_tr=?, desc_en=?, media_url=? WHERE id=?",
                        (form.get("media_type", "photo"), form.get("title_tr", ""), form.get("title_en", ""), form.get("desc_tr", ""), form.get("desc_en", ""), form.get("media_url", ""), form.get("id")),
                    )
                    conn.commit()
                    return resp_redirect(start_response, "/admin/gallery?notice=Galeri+ogesi+guncellendi")

                if path == "/admin/gallery/delete":
                    conn.execute("DELETE FROM gallery WHERE id=?", (form.get("id"),))
                    conn.commit()
                    return resp_redirect(start_response, "/admin/gallery?notice=Galeri+ogesi+silindi")

                if path == "/admin/services/add":
                    conn.execute(
                        "INSERT INTO services (title_tr, title_en, desc_tr, desc_en, image_url) VALUES (?, ?, ?, ?, ?)",
                        (form.get("title_tr", ""), form.get("title_en", ""), form.get("desc_tr", ""), form.get("desc_en", ""), form.get("image_url", "")),
                    )
                    conn.commit()
                    return resp_redirect(start_response, "/admin/services?notice=Tibbi+birim+eklendi")

                if path == "/admin/services/edit":
                    conn.execute(
                        "UPDATE services SET title_tr=?, title_en=?, desc_tr=?, desc_en=?, image_url=? WHERE id=?",
                        (form.get("title_tr", ""), form.get("title_en", ""), form.get("desc_tr", ""), form.get("desc_en", ""), form.get("image_url", ""), form.get("id")),
                    )
                    conn.commit()
                    return resp_redirect(start_response, "/admin/services?notice=Tibbi+birim+guncellendi")

                if path == "/admin/services/delete":
                    conn.execute("DELETE FROM services WHERE id=?", (form.get("id"),))
                    conn.commit()
                    return resp_redirect(start_response, "/admin/services?notice=Tibbi+birim+silindi")

                if path == "/admin/doctors/add":
                    conn.execute(
                        "INSERT INTO doctors (name, title_tr, title_en, bio_tr, bio_en, image_url) VALUES (?, ?, ?, ?, ?, ?)",
                        (form.get("name", ""), form.get("title_tr", ""), form.get("title_en", ""), form.get("bio_tr", ""), form.get("bio_en", ""), form.get("image_url", "")),
                    )
                    conn.commit()
                    return resp_redirect(start_response, "/admin/doctors?notice=Doktor+eklendi")

                if path == "/admin/doctors/edit":
                    conn.execute(
                        "UPDATE doctors SET name=?, title_tr=?, title_en=?, bio_tr=?, bio_en=?, image_url=? WHERE id=?",
                        (form.get("name", ""), form.get("title_tr", ""), form.get("title_en", ""), form.get("bio_tr", ""), form.get("bio_en", ""), form.get("image_url", ""), form.get("id")),
                    )
                    conn.commit()
                    return resp_redirect(start_response, "/admin/doctors?notice=Doktor+guncellendi")

                if path == "/admin/doctors/delete":
                    conn.execute("DELETE FROM doctors WHERE id=?", (form.get("id"),))
                    conn.commit()
                    return resp_redirect(start_response, "/admin/doctors?notice=Doktor+silindi")

                if path == "/admin/appointments/add":
                    conn.execute(
                        "INSERT INTO appointments (patient_name, country, phone, email, department, doctor, app_date, app_time, needs_transfer, notes, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (form.get("patient_name", ""), form.get("country", ""), form.get("phone", ""), form.get("email", ""), form.get("department", ""), form.get("doctor", ""), form.get("app_date", ""), form.get("app_time", ""), int(form.get("needs_transfer", "0")), form.get("notes", ""), "Beklemede"),
                    )
                    conn.commit()
                    return resp_redirect(start_response, "/admin/appointments?notice=Randevu+olusturuldu")

                if path == "/admin/appointments/status":
                    conn.execute("UPDATE appointments SET status=? WHERE id=?", (form.get("status", "Beklemede"), form.get("id")))
                    conn.commit()
                    return resp_redirect(start_response, "/admin/appointments?notice=Randevu+durumu+guncellendi")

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
                    return resp_redirect(start_response, "/admin/patients?notice=Randevu+hastaya+donusturuldu")

                if path == "/admin/appointments/delete":
                    conn.execute("DELETE FROM appointments WHERE id=?", (form.get("id"),))
                    conn.commit()
                    return resp_redirect(start_response, "/admin/appointments?notice=Randevu+silindi")

                if path == "/admin/patients/add":
                    conn.execute(
                        "INSERT INTO patients (patient_code, full_name, country, treatment_plan, doctor, stage) VALUES (?, ?, ?, ?, ?, ?)",
                        (form.get("patient_code", ""), form.get("full_name", ""), form.get("country", ""), form.get("treatment_plan", ""), form.get("doctor", ""), "Ön Değerlendirme"),
                    )
                    conn.commit()
                    return resp_redirect(start_response, "/admin/patients?notice=Hasta+kaydi+eklendi")

                if path == "/admin/patients/stage":
                    conn.execute("UPDATE patients SET stage=? WHERE id=?", (form.get("stage", "Ön Değerlendirme"), form.get("id")))
                    conn.commit()
                    return resp_redirect(start_response, "/admin/patients?notice=Hasta+sureci+guncellendi")

                if path == "/admin/patients/delete":
                    conn.execute("DELETE FROM patients WHERE id=?", (form.get("id"),))
                    conn.commit()
                    return resp_redirect(start_response, "/admin/patients?notice=Hasta+kaydi+silindi")

                if path == "/admin/transfers/add":
                    conn.execute(
                        "INSERT INTO transfers (patient_name, airport, flight_code, arrival_datetime, hotel_name, vehicle_driver, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (form.get("patient_name", ""), form.get("airport", ""), form.get("flight_code", ""), form.get("arrival_datetime", ""), form.get("hotel_name", ""), form.get("vehicle_driver", ""), "Planlandı"),
                    )
                    conn.commit()
                    return resp_redirect(start_response, "/admin/transfers?notice=VIP+transfer+planlandi")

                if path == "/admin/transfers/status":
                    conn.execute("UPDATE transfers SET status=? WHERE id=?", (form.get("status", "Planlandı"), form.get("id")))
                    conn.commit()
                    return resp_redirect(start_response, "/admin/transfers?notice=Transfer+durumu+guncellendi")

                if path == "/admin/transfers/delete":
                    conn.execute("DELETE FROM transfers WHERE id=?", (form.get("id"),))
                    conn.commit()
                    return resp_redirect(start_response, "/admin/transfers?notice=Transfer+kaydi+silindi")

                if path == "/admin/messages/delete":
                    conn.execute("DELETE FROM messages WHERE id=?", (form.get("id"),))
                    conn.commit()
                    return resp_redirect(start_response, "/admin/messages?notice=Mesaj+silindi")

        return resp_html(start_response, "<h1>404</h1>", "404 Not Found")
    finally:
        conn.close()
