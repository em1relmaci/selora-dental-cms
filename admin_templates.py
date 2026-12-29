from templates import esc


def render_admin_login(error=""):
    err_html = f'<div style="padding:12px; border-radius:8px; background:#FEE2E2; color:#991B1B; margin-bottom:14px; font-size:0.88rem;">{esc(error)}</div>' if error else ""
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>CMS Yönetim Paneli Girişi | Right Choice Turkiye</title>
  <link rel="icon" type="image/svg+xml" href="/static/images/logo.svg" />
  <link rel="stylesheet" href="/static/css/style.css" />
</head>
<body style="display:grid; place-items:center; min-height:100vh; background:#0D2E2F; padding:20px;">
  <div class="card card-body" style="max-width:420px; width:100%; padding:32px;">
    <div style="display:flex; align-items:center; gap:12px; margin-bottom:20px;">
      <img src="/static/images/logo.svg" alt="Logo" style="width:42px; height:42px;" />
      <div>
        <h2 style="font-size:1.35rem;">CMS Yönetim Paneli</h2>
        <span style="font-size:0.78rem; color:var(--text-muted);">Right Choice Turkiye</span>
      </div>
    </div>
    {err_html}
    <form method="POST" action="/admin/login">
      <div class="form-group">
        <label>Kullanıcı Adı</label>
        <input type="text" name="username" class="form-control" required autofocus />
      </div>
      <div class="form-group">
        <label>Parola</label>
        <input type="password" name="password" class="form-control" required />
      </div>
      <button type="submit" class="btn btn-primary" style="width:100%;">Giriş Yap</button>
    </form>
    <div style="margin-top:16px; padding:12px 14px; border-radius:10px; background:var(--accent-teal-light); border:1px solid rgba(42,157,143,0.28); font-size:0.84rem; color:var(--accent-primary);">
      <strong>Proje Teslim Giriş Bilgisi:</strong><br/>
      Kullanıcı Adı: <code>admin</code> &nbsp;•&nbsp; Parola: <code>123456</code>
    </div>
    <div style="margin-top:16px; text-align:center;">
      <a href="/" style="font-size:0.84rem; color:var(--accent-teal); font-weight:600;">← Canlı Siteye Dön</a>
    </div>
  </div>
</body>
</html>"""


def render_admin_shell(title, active_tab, body_html, notice="", stats=None):
    ops_tabs = [
        ("/admin/appointments", "Randevular", "appointments"),
        ("/admin/patients", "Hastalar", "patients"),
        ("/admin/transfers", "VIP Transfer & Otel", "transfers"),
        ("/admin/messages", "Gelen Mesajlar", "messages"),
    ]
    cms_tabs = [
        ("/admin", "Sayfalar & Ayarlar", "pages"),
        ("/admin/articles", "Makale Yönetimi", "articles"),
        ("/admin/gallery", "Galeri Yönetimi", "gallery"),
        ("/admin/services", "Tıbbi Birimler", "services"),
        ("/admin/doctors", "Doktorlar", "doctors"),
    ]

    def build_links(items):
        return "".join(
            f'<a href="{url}" class="{"active" if active_tab == key else ""}">{label}</a>'
            for url, label, key in items
        )

    kpi_html = ""
    if stats:
        kpi_html = f"""
        <div class="kpi-grid">
          <div class="kpi-card">
            <span>Toplam Randevu</span>
            <strong>{stats.get('appointments', 0)}</strong>
            <small>{stats.get('pending_apps', 0)} Onay Bekleyen</small>
          </div>
          <div class="kpi-card">
            <span>Kayıtlı Hasta</span>
            <strong>{stats.get('patients', 0)}</strong>
            <small>Uluslararası Hasta</small>
          </div>
          <div class="kpi-card">
            <span>VIP Transfer</span>
            <strong>{stats.get('transfers', 0)}</strong>
            <small>Havalimanı &amp; Otel</small>
          </div>
          <div class="kpi-card">
            <span>CMS İçerikleri</span>
            <strong>{stats.get('content', 0)}</strong>
            <small>Sayfa, Makale &amp; Galeri</small>
          </div>
        </div>"""

    notice_html = f'<div style="padding:12px 16px; border-radius:10px; background:#DCFCE7; color:#166534; font-weight:600; margin-bottom:20px;">{esc(notice)}</div>' if notice else ""

    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(title)} | CMS Panel</title>
  <link rel="icon" type="image/svg+xml" href="/static/images/logo.svg" />
  <link rel="stylesheet" href="/static/css/style.css" />
</head>
<body>
  <div class="admin-shell">
    <aside class="admin-sidebar">
      <div style="display:flex; align-items:center; gap:10px; padding-bottom:16px; border-bottom:1px solid rgba(255,255,255,0.12); margin-bottom:6px;">
        <img src="/static/images/logo.svg" alt="Logo" style="width:38px; height:38px;" />
        <div>
          <strong style="display:block; font-size:0.98rem;">Selora CMS</strong>
          <small style="color:#A7F3D0; font-size:0.72rem;">Sağlık Turizmi Paneli</small>
        </div>
      </div>

      <div class="admin-nav-group">Klinik &amp; Hasta Operasyonu</div>
      {build_links(ops_tabs)}

      <div class="admin-nav-group">İçerik Yönetimi (CMS)</div>
      {build_links(cms_tabs)}

      <div style="margin-top:auto; padding-top:16px; border-top:1px solid rgba(255,255,255,0.12); display:grid; gap:6px;">
        <a href="/" target="_blank">Canlı Siteyi Aç ↗</a>
        <a href="/admin/logout" style="color:#FCA5A5;">Çıkış Yap</a>
      </div>
    </aside>
    <main class="admin-main">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; margin-bottom:20px;">
        <h1 style="font-size:1.85rem;">{esc(title)}</h1>
        <span class="badge">Right Choice Turkiye • Admin</span>
      </div>
      {kpi_html}
      {notice_html}
      {body_html}
    </main>
  </div>
</body>
</html>"""


def render_admin_pages(pages, settings, selected_page=None, notice="", stats=None):
    rows = ""
    for p in pages:
        rows += f"""
        <tr>
          <td><strong>{esc(p['slug'])}</strong></td>
          <td>{esc(p['title_tr'])}</td>
          <td>{esc(p['title_en'])}</td>
          <td><a href="/admin?edit={esc(p['slug'])}" class="btn btn-primary btn-sm">Düzenle</a></td>
        </tr>"""

    editor_html = ""
    if selected_page:
        editor_html = f"""
        <div class="card card-body" style="margin-top:28px;">
          <h2 style="font-size:1.35rem; margin-bottom:16px;">Sayfa Düzenle: <code>{esc(selected_page['slug'])}</code></h2>
          <form method="POST" action="/admin/pages/save">
            <input type="hidden" name="slug" value="{esc(selected_page['slug'])}" />
            <div class="grid-2" style="align-items:start;">
              <div>
                <h4 style="margin-bottom:10px; color:var(--accent-primary);">Türkçe İçerik</h4>
                <div class="form-group">
                  <label>Başlık (TR)</label>
                  <input type="text" name="title_tr" class="form-control" value="{esc(selected_page['title_tr'])}" required />
                </div>
                <div class="form-group">
                  <label>Alt Başlık (TR)</label>
                  <input type="text" name="subtitle_tr" class="form-control" value="{esc(selected_page['subtitle_tr'])}" required />
                </div>
                <div class="form-group">
                  <label>Gövde Metni (TR)</label>
                  <textarea name="body_tr" rows="5" class="form-control" required>{esc(selected_page['body_tr'])}</textarea>
                </div>
              </div>
              <div>
                <h4 style="margin-bottom:10px; color:var(--accent-teal);">English Content</h4>
                <div class="form-group">
                  <label>Title (EN)</label>
                  <input type="text" name="title_en" class="form-control" value="{esc(selected_page['title_en'])}" required />
                </div>
                <div class="form-group">
                  <label>Subtitle (EN)</label>
                  <input type="text" name="subtitle_en" class="form-control" value="{esc(selected_page['subtitle_en'])}" required />
                </div>
                <div class="form-group">
                  <label>Body Text (EN)</label>
                  <textarea name="body_en" rows="5" class="form-control" required>{esc(selected_page['body_en'])}</textarea>
                </div>
              </div>
            </div>
            <button type="submit" class="btn btn-primary">Değişiklikleri Kaydet</button>
          </form>
        </div>"""

    body = f"""
    <div class="card card-body">
      <h2 style="font-size:1.3rem; margin-bottom:14px;">Sayfa Listesi (TR &amp; EN)</h2>
      <div style="overflow-x:auto;">
        <table class="data-table">
          <thead><tr><th>Sayfa Kodu</th><th>Türkçe Başlık</th><th>English Title</th><th>İşlem</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
      </div>
    </div>
    {editor_html}
    <div class="card card-body" style="margin-top:28px;">
      <h2 style="font-size:1.3rem; margin-bottom:14px;">Kurumsal Kimlik ve Genel Ayarlar</h2>
      <form method="POST" action="/admin/settings/save" class="grid-2" style="align-items:start;">
        <div class="form-group"><label>Klinik Adı</label><input type="text" name="brand_name" class="form-control" value="{esc(settings.get('brand_name'))}" /></div>
        <div class="form-group"><label>Logo URL (SVG / PNG)</label><input type="text" name="logo_url" class="form-control" value="{esc(settings.get('logo_url', '/static/images/logo.svg'))}" /></div>
        <div class="form-group"><label>Slogan</label><input type="text" name="slogan" class="form-control" value="{esc(settings.get('slogan'))}" /></div>
        <div class="form-group"><label>Telefon</label><input type="text" name="phone" class="form-control" value="{esc(settings.get('phone'))}" /></div>
        <div class="form-group"><label>E-Posta</label><input type="text" name="email" class="form-control" value="{esc(settings.get('email'))}" /></div>
        <div class="form-group"><label>Adres (TR)</label><input type="text" name="address_tr" class="form-control" value="{esc(settings.get('address_tr'))}" /></div>
        <div class="form-group"><label>Address (EN)</label><input type="text" name="address_en" class="form-control" value="{esc(settings.get('address_en'))}" /></div>
        <div class="form-group" style="grid-column:1 / -1;"><label>Anasayfa Tanıtım Videosu Embed URL</label><input type="text" name="home_video_url" class="form-control" value="{esc(settings.get('home_video_url'))}" /></div>
        <div><button type="submit" class="btn btn-primary">Ayarları Güncelle</button></div>
      </form>
    </div>"""

    return render_admin_shell("Sayfalar & Genel Ayarlar", "pages", body, notice, stats)


def render_admin_articles(articles, selected_article=None, notice="", stats=None):
    rows = ""
    for a in articles:
        rows += f"""
        <tr>
          <td><strong>{esc(a['title_tr'])}</strong><br/><small style="color:var(--text-muted);">{esc(a['title_en'])}</small></td>
          <td><span class="badge">{esc(a['category_tr'])}</span></td>
          <td>{esc(a['tags_tr'])}</td>
          <td style="display:flex; gap:6px;">
            <a href="/admin/articles?edit={a['id']}" class="btn btn-primary btn-sm">Düzenle</a>
            <form method="POST" action="/admin/articles/delete" style="display:inline;">
              <input type="hidden" name="id" value="{a['id']}" />
              <button type="submit" class="btn btn-danger btn-sm">Sil</button>
            </form>
          </td>
        </tr>"""

    is_edit = selected_article is not None
    form_action = "/admin/articles/edit" if is_edit else "/admin/articles/add"
    form_title = f"Makale Düzenle (#{selected_article['id']})" if is_edit else "Yeni Makale Ekle (TR & EN)"
    hidden_id = f'<input type="hidden" name="id" value="{selected_article["id"]}" />' if is_edit else ""
    v = lambda k: esc(selected_article[k]) if is_edit else ""

    body = f"""
    <div class="card card-body" style="margin-bottom:24px;">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:14px;">
        <h2 style="font-size:1.3rem;">{form_title}</h2>
        {'<a href="/admin/articles" class="btn btn-outline btn-sm">İptal / Yeni Ekle</a>' if is_edit else ''}
      </div>
      <form method="POST" action="{form_action}">
        {hidden_id}
        <div class="grid-2" style="align-items:start;">
          <div>
            <div class="form-group"><label>Başlık (TR)</label><input type="text" name="title_tr" class="form-control" value="{v('title_tr')}" required /></div>
            <div class="form-group"><label>Kategori (TR)</label><input type="text" name="category_tr" class="form-control" value="{v('category_tr')}" placeholder="Örn: Diş Tedavisi" required /></div>
            <div class="form-group"><label>Etiketler (TR, virgülle)</label><input type="text" name="tags_tr" class="form-control" value="{v('tags_tr')}" placeholder="implant, diş, tedavi" required /></div>
            <div class="form-group"><label>İçerik (TR)</label><textarea name="content_tr" rows="4" class="form-control" required>{v('content_tr')}</textarea></div>
          </div>
          <div>
            <div class="form-group"><label>Title (EN)</label><input type="text" name="title_en" class="form-control" value="{v('title_en')}" required /></div>
            <div class="form-group"><label>Category (EN)</label><input type="text" name="category_en" class="form-control" value="{v('category_en')}" placeholder="Dental Treatment" required /></div>
            <div class="form-group"><label>Tags (EN, comma-separated)</label><input type="text" name="tags_en" class="form-control" value="{v('tags_en')}" placeholder="implant, dental, treatment" required /></div>
            <div class="form-group"><label>Content (EN)</label><textarea name="content_en" rows="4" class="form-control" required>{v('content_en')}</textarea></div>
          </div>
        </div>
        <button type="submit" class="btn btn-primary">{'Değişiklikleri Kaydet' if is_edit else 'Makale Yayınla'}</button>
      </form>
    </div>

    <div class="card card-body">
      <h2 style="font-size:1.3rem; margin-bottom:14px;">Mevcut Makaleler ({len(articles)})</h2>
      <div style="overflow-x:auto;">
        <table class="data-table">
          <thead><tr><th>Başlık</th><th>Kategori</th><th>Etiketler</th><th>İşlem</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
      </div>
    </div>"""
    return render_admin_shell("Makale Yönetimi", "articles", body, notice, stats)


def render_admin_gallery(items, selected_item=None, notice="", stats=None):
    rows = ""
    for g in items:
        thumb = f'<img src="{esc(g["media_url"])}" style="width:52px; height:38px; object-fit:cover; border-radius:6px;" />' if g["media_type"] == "photo" else '<span class="badge">VIDEO</span>'
        rows += f"""
        <tr>
          <td>{thumb}</td>
          <td><strong>{esc(g['title_tr'])}</strong><br/><small>{esc(g['title_en'])}</small></td>
          <td><code style="font-size:0.78rem;">{esc(g['media_url'])}</code></td>
          <td style="display:flex; gap:6px;">
            <a href="/admin/gallery?edit={g['id']}" class="btn btn-primary btn-sm">Düzenle</a>
            <form method="POST" action="/admin/gallery/delete">
              <input type="hidden" name="id" value="{g['id']}" />
              <button type="submit" class="btn btn-danger btn-sm">Sil</button>
            </form>
          </td>
        </tr>"""

    is_edit = selected_item is not None
    form_action = "/admin/gallery/edit" if is_edit else "/admin/gallery/add"
    hidden_id = f'<input type="hidden" name="id" value="{selected_item["id"]}" />' if is_edit else ""
    v = lambda k: esc(selected_item[k]) if is_edit else ""
    is_vid = is_edit and selected_item["media_type"] == "video"

    body = f"""
    <div class="card card-body" style="margin-bottom:24px;">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:14px;">
        <h2 style="font-size:1.3rem;">{'Galeri Öğesi Düzenle' if is_edit else 'Galeriye Fotoğraf / Video Ekle'}</h2>
        {'<a href="/admin/gallery" class="btn btn-outline btn-sm">İptal / Yeni Ekle</a>' if is_edit else ''}
      </div>
      <form method="POST" action="{form_action}" class="grid-2" style="align-items:start;">
        {hidden_id}
        <div class="form-group">
          <label>Medya Türü</label>
          <select name="media_type" class="form-control">
            <option value="photo" {'selected' if not is_vid else ''}>Fotoğraf</option>
            <option value="video" {'selected' if is_vid else ''}>Video (MP4 / YouTube Embed)</option>
          </select>
        </div>
        <div class="form-group"><label>Medya URL</label><input type="text" name="media_url" class="form-control" value="{v('media_url')}" placeholder="/static/images/clinic-hero.jpg" required /></div>
        <div class="form-group"><label>Başlık (TR)</label><input type="text" name="title_tr" class="form-control" value="{v('title_tr')}" required /></div>
        <div class="form-group"><label>Title (EN)</label><input type="text" name="title_en" class="form-control" value="{v('title_en')}" required /></div>
        <div class="form-group"><label>Açıklama (TR)</label><input type="text" name="desc_tr" class="form-control" value="{v('desc_tr')}" required /></div>
        <div class="form-group"><label>Description (EN)</label><input type="text" name="desc_en" class="form-control" value="{v('desc_en')}" required /></div>
        <div><button type="submit" class="btn btn-primary">{'Kaydet' if is_edit else 'Galeriye Ekle'}</button></div>
      </form>
    </div>

    <div class="card card-body">
      <h2 style="font-size:1.3rem; margin-bottom:14px;">Galeri Öğeleri ({len(items)})</h2>
      <div style="overflow-x:auto;">
        <table class="data-table">
          <thead><tr><th>Önizleme</th><th>Başlık</th><th>URL</th><th>İşlem</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
      </div>
    </div>"""
    return render_admin_shell("Galeri Yönetimi", "gallery", body, notice, stats)


def render_admin_services(services, selected_service=None, notice="", stats=None):
    rows = "".join(
        f"""<tr><td><strong>{esc(s['title_tr'])}</strong><br/><small>{esc(s['title_en'])}</small></td><td><code>{esc(s['image_url'])}</code></td>
        <td style="display:flex; gap:6px;"><a href="/admin/services?edit={s['id']}" class="btn btn-primary btn-sm">Düzenle</a>
        <form method="POST" action="/admin/services/delete"><input type="hidden" name="id" value="{s['id']}" /><button type="submit" class="btn btn-danger btn-sm">Sil</button></form></td></tr>"""
        for s in services
    )
    is_edit = selected_service is not None
    form_action = "/admin/services/edit" if is_edit else "/admin/services/add"
    hidden_id = f'<input type="hidden" name="id" value="{selected_service["id"]}" />' if is_edit else ""
    v = lambda k: esc(selected_service[k]) if is_edit else ""

    body = f"""
    <div class="card card-body" style="margin-bottom:24px;">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:14px;">
        <h2 style="font-size:1.3rem;">{'Tıbbi Birim Düzenle' if is_edit else 'Yeni Tıbbi Birim Ekle'}</h2>
        {'<a href="/admin/services" class="btn btn-outline btn-sm">İptal / Yeni Ekle</a>' if is_edit else ''}
      </div>
      <form method="POST" action="{form_action}" class="grid-2" style="align-items:start;">
        {hidden_id}
        <div class="form-group"><label>Birim Adı (TR)</label><input type="text" name="title_tr" class="form-control" value="{v('title_tr')}" required /></div>
        <div class="form-group"><label>Department Name (EN)</label><input type="text" name="title_en" class="form-control" value="{v('title_en')}" required /></div>
        <div class="form-group"><label>Açıklama (TR)</label><textarea name="desc_tr" rows="3" class="form-control" required>{v('desc_tr')}</textarea></div>
        <div class="form-group"><label>Description (EN)</label><textarea name="desc_en" rows="3" class="form-control" required>{v('desc_en')}</textarea></div>
        <div class="form-group"><label>Fotoğraf URL</label><input type="text" name="image_url" class="form-control" value="{v('image_url') or '/static/images/clinic-hero.jpg'}" required /></div>
        <div style="align-self:end; margin-bottom:14px;"><button type="submit" class="btn btn-primary">{'Kaydet' if is_edit else 'Birim Ekle'}</button></div>
      </form>
    </div>
    <div class="card card-body">
      <table class="data-table"><thead><tr><th>Tıbbi Birim</th><th>Fotoğraf</th><th>İşlem</th></tr></thead><tbody>{rows}</tbody></table>
    </div>"""
    return render_admin_shell("Tıbbi Birimler Yönetimi", "services", body, notice, stats)


def render_admin_doctors(doctors, selected_doctor=None, notice="", stats=None):
    rows = "".join(
        f"""<tr><td><strong>{esc(d['name'])}</strong></td><td>{esc(d['title_tr'])}</td><td>{esc(d['title_en'])}</td>
        <td style="display:flex; gap:6px;"><a href="/admin/doctors?edit={d['id']}" class="btn btn-primary btn-sm">Düzenle</a>
        <form method="POST" action="/admin/doctors/delete"><input type="hidden" name="id" value="{d['id']}" /><button type="submit" class="btn btn-danger btn-sm">Sil</button></form></td></tr>"""
        for d in doctors
    )
    is_edit = selected_doctor is not None
    form_action = "/admin/doctors/edit" if is_edit else "/admin/doctors/add"
    hidden_id = f'<input type="hidden" name="id" value="{selected_doctor["id"]}" />' if is_edit else ""
    v = lambda k: esc(selected_doctor[k]) if is_edit else ""

    body = f"""
    <div class="card card-body" style="margin-bottom:24px;">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:14px;">
        <h2 style="font-size:1.3rem;">{'Doktor Düzenle' if is_edit else 'Yeni Doktor Ekle'}</h2>
        {'<a href="/admin/doctors" class="btn btn-outline btn-sm">İptal / Yeni Ekle</a>' if is_edit else ''}
      </div>
      <form method="POST" action="{form_action}" class="grid-2" style="align-items:start;">
        {hidden_id}
        <div class="form-group"><label>Ad Soyad &amp; Unvan</label><input type="text" name="name" class="form-control" value="{v('name')}" required /></div>
        <div class="form-group"><label>Fotoğraf URL</label><input type="text" name="image_url" class="form-control" value="{v('image_url') or '/static/images/doctor-elif.jpg'}" required /></div>
        <div class="form-group"><label>Uzmanlık (TR)</label><input type="text" name="title_tr" class="form-control" value="{v('title_tr')}" required /></div>
        <div class="form-group"><label>Specialty (EN)</label><input type="text" name="title_en" class="form-control" value="{v('title_en')}" required /></div>
        <div class="form-group"><label>Kısa Özgeçmiş (TR)</label><textarea name="bio_tr" rows="2" class="form-control" required>{v('bio_tr')}</textarea></div>
        <div class="form-group"><label>Short Bio (EN)</label><textarea name="bio_en" rows="2" class="form-control" required>{v('bio_en')}</textarea></div>
        <div><button type="submit" class="btn btn-primary">{'Kaydet' if is_edit else 'Doktor Ekle'}</button></div>
      </form>
    </div>
    <div class="card card-body">
      <table class="data-table"><thead><tr><th>Doktor</th><th>Unvan (TR)</th><th>Title (EN)</th><th>İşlem</th></tr></thead><tbody>{rows}</tbody></table>
    </div>"""
    return render_admin_shell("Doktorlar Yönetimi", "doctors", body, notice, stats)


def render_admin_messages(messages, notice="", stats=None):
    rows = "".join(
        f"""<tr><td><strong>{esc(m['name'])}</strong></td><td>{esc(m['email'])}</td><td>{esc(m['phone'])}</td><td>{esc(m['message'])}</td><td><small>{esc(m['created_at'])}</small></td>
        <td><form method="POST" action="/admin/messages/delete"><input type="hidden" name="id" value="{m['id']}" /><button type="submit" class="btn btn-danger btn-sm">Sil</button></form></td></tr>"""
        for m in messages
    )
    if not rows:
        rows = '<tr><td colspan="6" style="text-align:center; color:var(--text-muted);">Henüz iletişim mesajı yok.</td></tr>'
    body = f"""
    <div class="card card-body">
      <h2 style="font-size:1.3rem; margin-bottom:14px;">İletişim Formu Mesajları ({len(messages)})</h2>
      <div style="overflow-x:auto;">
        <table class="data-table">
          <thead><tr><th>Ad Soyad</th><th>E-Posta</th><th>Telefon</th><th>Mesaj</th><th>Tarih</th><th>İşlem</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
      </div>
    </div>"""
    return render_admin_shell("Gelen İletişim Mesajları", "messages", body, notice, stats)


def status_pill_class(status):
    if status in ("Onaylandı", "Karşılandı", "Kliniğe Getirildi", "Tamamlandı", "Taburcu / Takip"):
        return "status-ok"
    if status in ("Tedavide", "İstanbul'da Tedavide"):
        return "status-info"
    if status in ("Planlandı", "Ön Değerlendirme"):
        return "status-gold"
    return "status-warn"


def render_admin_appointments(appointments, services, doctors, notice="", stats=None):
    rows = ""
    for a in appointments:
        cls = status_pill_class(a["status"])
        transfer_badge = '<span class="badge">VIP Transfer İstiyor</span>' if a["needs_transfer"] else '<small style="color:var(--text-muted);">Kendi Ulaşımı</small>'
        rows += f"""
        <tr>
          <td><strong>{esc(a['patient_name'])}</strong><br/><small>{esc(a['country'])} • {esc(a['phone'])}</small></td>
          <td><strong>{esc(a['department'])}</strong><br/><small>{esc(a['doctor'])}</small></td>
          <td>{esc(a['app_date'])}<br/><small>{esc(a['app_time'])}</small></td>
          <td>{transfer_badge}</td>
          <td><span class="status-pill {cls}">{esc(a['status'])}</span></td>
          <td style="display:flex; flex-wrap:wrap; gap:6px; align-items:center;">
            <form method="POST" action="/admin/appointments/status" style="display:flex; gap:6px; align-items:center;">
              <input type="hidden" name="id" value="{a['id']}" />
              <select name="status" class="form-control" style="padding:5px 8px; font-size:0.8rem; width:auto;">
                {''.join(f'<option value="{st}" {"selected" if a["status"] == st else ""}>{st}</option>' for st in ["Beklemede", "Onaylandı", "Tedavide", "Tamamlandı"])}
              </select>
              <button type="submit" class="btn btn-primary btn-sm">Güncelle</button>
            </form>
            <form method="POST" action="/admin/appointments/convert" style="display:inline;">
              <input type="hidden" name="id" value="{a['id']}" />
              <button type="submit" class="btn btn-outline btn-sm" title="Hastalar listesine aktar">+ Hasta Yap</button>
            </form>
            <form method="POST" action="/admin/appointments/delete" style="display:inline;">
              <input type="hidden" name="id" value="{a['id']}" />
              <button type="submit" class="btn btn-danger btn-sm">Sil</button>
            </form>
          </td>
        </tr>"""

    service_opts = "".join(f'<option value="{esc(s["title_tr"])}">{esc(s["title_tr"])}</option>' for s in services)
    doctor_opts = "".join(f'<option value="{esc(d["name"])}">{esc(d["name"])}</option>' for d in doctors)

    body = f"""
    <div class="card card-body" style="margin-bottom:24px;">
      <h2 style="font-size:1.3rem; margin-bottom:14px;">Yeni Hasta Randevusu Ekle</h2>
      <form method="POST" action="/admin/appointments/add" class="grid-3" style="align-items:start;">
        <div class="form-group"><label>Hasta Adı Soyadı</label><input type="text" name="patient_name" class="form-control" required /></div>
        <div class="form-group"><label>Ülke</label><input type="text" name="country" class="form-control" placeholder="United Kingdom" required /></div>
        <div class="form-group"><label>Telefon / WhatsApp</label><input type="text" name="phone" class="form-control" required /></div>
        <div class="form-group"><label>E-Posta</label><input type="email" name="email" class="form-control" required /></div>
        <div class="form-group"><label>Tıbbi Birim</label><select name="department" class="form-control">{service_opts}</select></div>
        <div class="form-group"><label>Doktor</label><select name="doctor" class="form-control">{doctor_opts}</select></div>
        <div class="form-group"><label>Tarih</label><input type="date" name="app_date" class="form-control" required /></div>
        <div class="form-group"><label>Saat</label><input type="text" name="app_time" class="form-control" value="10:30" required /></div>
        <div class="form-group"><label>VIP Transfer</label><select name="needs_transfer" class="form-control"><option value="1">Evet (Havalimanı + Otel)</option><option value="0">Hayır</option></select></div>
        <div class="form-group" style="grid-column:1 / -1;"><label>Klinik Notu</label><input type="text" name="notes" class="form-control" /></div>
        <div><button type="submit" class="btn btn-primary">Randevu Oluştur</button></div>
      </form>
    </div>

    <div class="card card-body">
      <h2 style="font-size:1.3rem; margin-bottom:14px;">Gelen Randevular ({len(appointments)})</h2>
      <div style="overflow-x:auto;">
        <table class="data-table">
          <thead><tr><th>Hasta &amp; Ülke</th><th>Birim &amp; Doktor</th><th>Tarih / Saat</th><th>Transfer</th><th>Durum</th><th>İşlem</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
      </div>
    </div>"""
    return render_admin_shell("Randevu Yönetimi", "appointments", body, notice, stats)


def render_admin_patients(patients, doctors, notice="", stats=None):
    rows = ""
    for p in patients:
        cls = status_pill_class(p["stage"])
        rows += f"""
        <tr>
          <td><code>{esc(p['patient_code'])}</code></td>
          <td><strong>{esc(p['full_name'])}</strong><br/><small>{esc(p['country'])}</small></td>
          <td>{esc(p['treatment_plan'])}</td>
          <td>{esc(p['doctor'])}</td>
          <td><span class="status-pill {cls}">{esc(p['stage'])}</span></td>
          <td style="display:flex; gap:6px; align-items:center;">
            <form method="POST" action="/admin/patients/stage" style="display:flex; gap:6px; align-items:center;">
              <input type="hidden" name="id" value="{p['id']}" />
              <select name="stage" class="form-control" style="padding:5px 8px; font-size:0.8rem; width:auto;">
                {''.join(f'<option value="{st}" {"selected" if p["stage"] == st else ""}>{st}</option>' for st in ["Ön Değerlendirme", "İstanbul'da Tedavide", "Taburcu / Takip"])}
              </select>
              <button type="submit" class="btn btn-primary btn-sm">Kaydet</button>
            </form>
            <form method="POST" action="/admin/patients/delete"><input type="hidden" name="id" value="{p['id']}" /><button type="submit" class="btn btn-danger btn-sm">Sil</button></form>
          </td>
        </tr>"""

    doctor_opts = "".join(f'<option value="{esc(d["name"])}">{esc(d["name"])}</option>' for d in doctors)
    body = f"""
    <div class="card card-body" style="margin-bottom:24px;">
      <h2 style="font-size:1.3rem; margin-bottom:14px;">Yeni Uluslararası Hasta Kaydı</h2>
      <form method="POST" action="/admin/patients/add" class="grid-3" style="align-items:start;">
        <div class="form-group"><label>Hasta Kodu</label><input type="text" name="patient_code" class="form-control" value="RCT-2026-107" required /></div>
        <div class="form-group"><label>Ad Soyad</label><input type="text" name="full_name" class="form-control" required /></div>
        <div class="form-group"><label>Ülke</label><input type="text" name="country" class="form-control" required /></div>
        <div class="form-group" style="grid-column:span 2;"><label>Tedavi Planı</label><input type="text" name="treatment_plan" class="form-control" placeholder="Örn: Üst 6 Zirkonyum + 2 İmplant" required /></div>
        <div class="form-group"><label>Sorumlu Doktor</label><select name="doctor" class="form-control">{doctor_opts}</select></div>
        <div><button type="submit" class="btn btn-primary">Hastayı Kaydet</button></div>
      </form>
    </div>

    <div class="card card-body">
      <h2 style="font-size:1.3rem; margin-bottom:14px;">Kayıtlı Hastalar ({len(patients)})</h2>
      <div style="overflow-x:auto;">
        <table class="data-table">
          <thead><tr><th>Kod</th><th>Hasta</th><th>Tedavi Planı</th><th>Doktor</th><th>Süreç</th><th>Durum Güncelle</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
      </div>
    </div>"""
    return render_admin_shell("Hasta Yönetimi", "patients", body, notice, stats)


def render_admin_transfers(transfers, notice="", stats=None):
    rows = ""
    for t in transfers:
        cls = status_pill_class(t["status"])
        rows += f"""
        <tr>
          <td><strong>{esc(t['patient_name'])}</strong></td>
          <td>{esc(t['airport'])}<br/><small>Uçuş: <strong>{esc(t['flight_code'])}</strong></small></td>
          <td>{esc(t['arrival_datetime'])}</td>
          <td>{esc(t['hotel_name'])}</td>
          <td>{esc(t['vehicle_driver'])}</td>
          <td><span class="status-pill {cls}">{esc(t['status'])}</span></td>
          <td style="display:flex; gap:6px; align-items:center;">
            <form method="POST" action="/admin/transfers/status" style="display:flex; gap:6px; align-items:center;">
              <input type="hidden" name="id" value="{t['id']}" />
              <select name="status" class="form-control" style="padding:5px 8px; font-size:0.8rem; width:auto;">
                {''.join(f'<option value="{st}" {"selected" if t["status"] == st else ""}>{st}</option>' for st in ["Planlandı", "Karşılandı", "Otele Bırakıldı", "Kliniğe Getirildi"])}
              </select>
              <button type="submit" class="btn btn-primary btn-sm">Güncelle</button>
            </form>
            <form method="POST" action="/admin/transfers/delete"><input type="hidden" name="id" value="{t['id']}" /><button type="submit" class="btn btn-danger btn-sm">Sil</button></form>
          </td>
        </tr>"""

    body = f"""
    <div class="card card-body" style="margin-bottom:24px;">
      <h2 style="font-size:1.3rem; margin-bottom:14px;">Yeni VIP Transfer &amp; Otel Planı</h2>
      <form method="POST" action="/admin/transfers/add" class="grid-3" style="align-items:start;">
        <div class="form-group"><label>Hasta Adı</label><input type="text" name="patient_name" class="form-control" required /></div>
        <div class="form-group"><label>Havalimanı</label><select name="airport" class="form-control"><option>IST - İstanbul Havalimanı</option><option>SAW - Sabiha Gökçen</option></select></div>
        <div class="form-group"><label>Uçuş Kodu</label><input type="text" name="flight_code" class="form-control" placeholder="TK 1984" required /></div>
        <div class="form-group"><label>Geliş Tarih &amp; Saat</label><input type="text" name="arrival_datetime" class="form-control" placeholder="2026-12-30 15:30" required /></div>
        <div class="form-group"><label>Otel Adı</label><input type="text" name="hotel_name" class="form-control" placeholder="The Stay Nişantaşı" required /></div>
        <div class="form-group"><label>Araç &amp; Şoför</label><input type="text" name="vehicle_driver" class="form-control" value="Mercedes Vito VIP • Murat K." required /></div>
        <div><button type="submit" class="btn btn-primary">Transfer Planla</button></div>
      </form>
    </div>

    <div class="card card-body">
      <h2 style="font-size:1.3rem; margin-bottom:14px;">VIP Transfer &amp; Konaklama Takibi ({len(transfers)})</h2>
      <div style="overflow-x:auto;">
        <table class="data-table">
          <thead><tr><th>Hasta</th><th>Havalimanı &amp; Uçuş</th><th>Geliş</th><th>Otel</th><th>Araç &amp; Şoför</th><th>Durum</th><th>Güncelle</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
      </div>
    </div>"""
    return render_admin_shell("VIP Transfer & Konaklama", "transfers", body, notice, stats)
