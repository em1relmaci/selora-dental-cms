from urllib.parse import quote
import html

def esc(val):
    return html.escape(str(val or ""))


def render_video_embed(url, title="Clinic Video"):
    u = (url or "").strip()
    if u.lower().endswith((".mp4", ".webm", ".ogg")):
        return f"""<video controls playsinline preload="metadata" poster="/static/images/clinic-hero.jpg" style="width:100%; height:100%; object-fit:cover; display:block;">
          <source src="{esc(u)}" type="video/mp4" />
        </video>"""
    return f'<iframe src="{esc(u)}" title="{esc(title)}" allowfullscreen></iframe>'


NAV_ITEMS = [
    ("/", "Anasayfa", "Home"),
    ("/kurumsal", "Kurumsal", "Corporate"),
    ("/tibbi-birimler", "Tıbbi Birimler", "Medical Units"),
    ("/doktorlar", "Doktorlar", "Doctors"),
    ("/galeri", "Galeri", "Gallery"),
    ("/makaleler", "Makaleler", "Articles"),
    ("/iletisim", "İletişim", "Contact"),
]


def render_layout(title, body_html, settings, lang="tr", active_path="/"):
    is_en = lang == "en"
    other_lang = "tr" if is_en else "en"

    nav_links_html = ""
    for path, tr_label, en_label in NAV_ITEMS:
        label = en_label if is_en else tr_label
        cls = "active" if active_path == path else ""
        nav_links_html += f'<li><a href="{path}?lang={lang}" class="{cls}">{esc(label)}</a></li>\n'

    address = settings.get("address_en" if is_en else "address_tr", "")
    slogan = settings.get("slogan", "Right Choice Turkiye")
    brand = settings.get("brand_name", "Dentaura Dental")
    logo_url = settings.get("logo_url", "/static/images/logo.svg")
    email = settings.get("email", "ahmetelmaci00@gmail.com")
    phone = settings.get("phone", "+90 (544) 235 87 93")
    domain = settings.get("domain", "www.rightchoiceturkiye.com")

    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="description" content="{esc(brand)} - {esc(slogan)}. {'International oral and dental health tourism clinic in Istanbul.' if is_en else 'İstanbul merkezli uluslararası sağlık turizmi ağız ve diş sağlığı kliniği.'}" />
  <title>{esc(title)} | {esc(brand)} - {esc(slogan)}</title>
  <link rel="icon" type="image/svg+xml" href="{esc(logo_url)}" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/static/css/style.css" />
</head>
<body>
  <div class="topbar">
    <div class="container topbar-inner">
      <span class="topbar-slogan">{esc(slogan)}</span>
      <div class="topbar-contact">
        <span>{esc(phone)}</span>
        <span>{esc(email)}</span>
        <span>{esc(domain)}</span>
      </div>
    </div>
  </div>

  <header class="navbar">
    <div class="container nav-inner">
      <a href="/?lang={lang}" class="brand">
        <img src="{esc(logo_url)}" alt="{esc(brand)} Logo" />
        <div>
          <span class="brand-name">{esc(brand)}</span>
          <span class="brand-sub">{esc(slogan)}</span>
        </div>
      </a>

      <ul class="nav-links" id="navLinks">
        {nav_links_html}
      </ul>

      <div class="nav-controls">
        <div class="lang-switch" aria-label="Language Switcher">
          <a href="{active_path}?lang=tr" class="{'active' if not is_en else ''}">TR</a>
          <a href="{active_path}?lang=en" class="{'active' if is_en else ''}">EN</a>
        </div>
        <a href="/admin" class="btn btn-outline btn-sm">{'Admin' if is_en else 'Panel'}</a>
        <button type="button" class="mobile-toggle" id="mobileToggle" aria-label="Menu">☰</button>
      </div>
    </div>
  </header>

  <main>
    {body_html}
  </main>

  <footer class="footer">
    <div class="container">
      <div class="footer-grid">
        <div>
          <div class="brand" style="margin-bottom:12px;">
            <img src="{esc(logo_url)}" alt="{esc(brand)} Logo" style="width:38px; height:38px;" />
            <div>
              <span class="brand-name" style="color:#fff;">{esc(brand)}</span>
              <span class="brand-sub">{esc(slogan)}</span>
            </div>
          </div>
          <p style="font-size:0.88rem;">{esc(address)}</p>
        </div>
        <div>
          <h4 style="color:#fff; margin-bottom:10px;">{'Quick Links' if is_en else 'Hızlı Bağlantılar'}</h4>
          <ul style="list-style:none; display:grid; gap:6px; font-size:0.88rem;">
            <li><a href="/kurumsal?lang={lang}">{'Corporate' if is_en else 'Kurumsal'}</a></li>
            <li><a href="/tibbi-birimler?lang={lang}">{'Medical Units' if is_en else 'Tıbbi Birimler'}</a></li>
            <li><a href="/doktorlar?lang={lang}">{'Doctors' if is_en else 'Doktorlar'}</a></li>
            <li><a href="/makaleler?lang={lang}">{'Articles' if is_en else 'Makaleler'}</a></li>
          </ul>
        </div>
        <div>
          <h4 style="color:#fff; margin-bottom:10px;">{'Contact' if is_en else 'İletişim'}</h4>
          <p style="font-size:0.88rem;">{esc(phone)}<br/>{esc(email)}<br/>{esc(domain)}</p>
        </div>
      </div>
      <div class="footer-bottom">
        <span>&copy; 2026 {esc(brand)} — {esc(slogan)}</span>
        <span>{'Health Tourism Authorized Dental Center' if is_en else 'Sağlık Turizmi Yetkili Ağız ve Diş Sağlığı Merkezi'}</span>
      </div>
    </div>
  </footer>

  <div class="wa-float-dock">
    <a href="/iletisim?lang={lang}" class="wa-float-btn" style="background:var(--bg-dark); box-shadow:0 10px 28px rgba(13,46,47,0.35);">
      {'Quick Booking' if is_en else 'Hızlı Randevu'}
    </a>
    <a href="https://wa.me/905442358793" target="_blank" rel="noopener" class="wa-float-btn">
      WhatsApp
    </a>
  </div>

  <script>
    const toggle = document.getElementById('mobileToggle');
    const links = document.getElementById('navLinks');
    if (toggle && links) {{
      toggle.addEventListener('click', () => links.classList.toggle('open'));
    }}
    const baBox = document.getElementById('baSlider');
    const baAfter = document.getElementById('baAfter');
    const baLine = document.getElementById('baLine');
    if (baBox && baAfter && baLine) {{
      let active = false;
      const move = (x) => {{
        const r = baBox.getBoundingClientRect();
        const pct = Math.max(5, Math.min(95, ((x - r.left) / r.width) * 100));
        baAfter.style.clipPath = `inset(0 0 0 ${{pct}}%)`;
        baLine.style.left = `${{pct}}%`;
      }};
      baBox.addEventListener('pointerdown', (e) => {{ active = true; baBox.setPointerCapture(e.pointerId); move(e.clientX); }});
      baBox.addEventListener('pointermove', (e) => {{ if (active) move(e.clientX); }});
      baBox.addEventListener('pointerup', () => {{ active = false; }});
    }}
  </script>
</body>
</html>"""


def render_home(page, services, gallery_photos, articles, settings, lang="tr"):
    is_en = lang == "en"
    title = page["title_en" if is_en else "title_tr"]
    subtitle = page["subtitle_en" if is_en else "subtitle_tr"]
    body = page["body_en" if is_en else "body_tr"]
    video_url = settings.get("home_video_url", "")
    phone = settings.get("phone", "")
    email = settings.get("email", "")
    address = settings.get("address_en" if is_en else "address_tr", "")

    def unit_key(tr_title):
        t = tr_title.lower()
        if "implant" in t or "İmplant" in tr_title:
            return "implant"
        if "estetik" in t or "gülüş" in t:
            return "veneer"
        if "endodonti" in t or "kanal" in t:
            return "rootcanal"
        if "ortodonti" in t or "tel" in t:
            return "metal_braces"
        if "periodontoloji" in t or "diş eti" in t:
            return "scaling"
        return "surgical_extraction"

    services_cards = ""
    for s in services[:3]:
        st = s["title_en" if is_en else "title_tr"]
        sd = s["desc_en" if is_en else "desc_tr"]
        ukey = unit_key(s["title_tr"])
        services_cards += f"""
        <a href="/tibbi-birimler?lang={lang}&unit={ukey}#dentalPlannerBox" class="card" style="display:flex; flex-direction:column;">
          <img src="{esc(s['image_url'])}" alt="{esc(st)}" class="card-img" loading="lazy" />
          <div class="card-body" style="flex:1; display:flex; flex-direction:column; justify-content:space-between;">
            <div>
              <h3 style="font-size:1.18rem; margin-bottom:8px;">{esc(st)}</h3>
              <p style="font-size:0.9rem; color:var(--text-secondary);">{esc(sd[:135])}...</p>
            </div>
            <span style="margin-top:14px; font-size:0.82rem; font-weight:700; color:var(--accent-teal);">{'Plan This Treatment →' if is_en else 'Bu Tedaviyi Planla →'}</span>
          </div>
        </a>"""

    articles_cards = ""
    for a in articles[:2]:
        at = a["title_en" if is_en else "title_tr"]
        ac = a["category_en" if is_en else "category_tr"]
        acontent = a["content_en" if is_en else "content_tr"]
        articles_cards += f"""
        <a href="/makaleler?lang={lang}#article-{a['id']}" class="card card-body" style="display:flex; flex-direction:column; justify-content:space-between;">
          <div>
            <span class="badge" style="margin-bottom:10px;">{esc(ac)}</span>
            <h3 style="font-size:1.18rem; margin-bottom:8px;">{esc(at)}</h3>
            <p style="font-size:0.88rem; color:var(--text-secondary);">{esc(acontent[:140])}...</p>
          </div>
          <span style="margin-top:14px; font-size:0.82rem; font-weight:700; color:var(--accent-primary);">{'Read Article →' if is_en else 'Makaleyi Oku →'}</span>
        </a>"""

    gallery_cards = ""
    for g in gallery_photos[:4]:
        gt = g["title_en" if is_en else "title_tr"]
        gallery_cards += f"""
        <a href="/galeri?lang={lang}" class="card" style="display:block;">
          <img src="{esc(g['media_url'])}" alt="{esc(gt)}" class="card-img" style="height:190px;" loading="lazy" />
          <div class="card-body" style="padding:14px;">
            <strong style="font-size:0.92rem;">{esc(gt)}</strong>
          </div>
        </a>"""

    content = f"""
    <section class="scrolly-hero" id="scrollyHero" aria-label="Selora Dental Intro">
      <div class="scrolly-sticky">
        <div class="scrolly-chair-layer" id="scrollyChairLayer">
          <img src="/static/images/clinic-hero.jpg" alt="{esc(settings.get('brand_name'))} Dental Suite" />
          <div class="scrolly-vignette"></div>
        </div>
        <div class="scrolly-headline-layer" id="scrollyHeadlineLayer">
          <div class="scrolly-pill">{esc(settings.get('brand_name'))} • {esc(settings.get('slogan'))}</div>
          <div class="scrolly-title-wrap">
            <h2>{'Precision Dentistry, Reimagined' if is_en else 'Kusursuz Diş Hekimliği, Yeniden Tasarlandı'}</h2>
            <p>{'Scroll down to step into our Antalya clinical suite.' if is_en else 'Antalya’daki dijital klinik süitimize adım atmak için aşağı kaydırın.'}</p>
          </div>
          <div class="scrolly-cue">
            <span>{'Scroll to Enter Suite' if is_en else 'Süite Girmek İçin Kaydırın'}</span>
            <div class="scrolly-cue-line"></div>
          </div>
        </div>
        <div class="scrolly-tablet-layer" id="scrollyTabletLayer">
          <div class="scrolly-chrome-arm" id="scrollyArm">
            <div class="scrolly-arm-rod"></div>
            <div class="scrolly-arm-joint"></div>
          </div>
          <div class="scrolly-tablet-shell">
            <div class="scrolly-tablet-bezel" id="scrollyBezel"></div>
            <div class="scrolly-tablet-screen" id="scrollyScreen">
              <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid var(--border-subtle); padding-bottom:12px;">
                <strong style="font-family:var(--font-display); font-size:1.1rem;">{esc(settings.get('brand_name'))}</strong>
                <span class="badge">{esc(settings.get('slogan'))}</span>
              </div>
              <div style="margin:auto 0;">
                <span class="eyebrow">{'Antalya Health Tourism' if is_en else 'Antalya Sağlık Turizmi'}</span>
                <h3 style="font-size:clamp(1.35rem, 2.5vw, 2rem); margin-bottom:8px;">{'32-Tooth Planner & Digital Smile Design' if is_en else '32 Diş Şeması & Dijital Gülüş Tasarımı'}</h3>
                <p style="font-size:0.88rem; color:var(--text-secondary);">{'Keep scrolling to unlock the full clinical portal.' if is_en else 'Klinik portalına girmek için kaydırmaya devam edin.'}</p>
              </div>
              <div style="display:flex; justify-content:space-between; font-size:0.75rem; color:var(--text-muted); border-top:1px solid var(--border-subtle); padding-top:10px;">
                <span>Konyaaltı • Antalya</span>
                <span>{esc(settings.get('phone'))}</span>
              </div>
            </div>
          </div>
        </div>
        <button type="button" class="scrolly-skip-btn" id="scrollySkipBtn">{'Skip Intro ↓' if is_en else 'Girişi Atla ↓'}</button>
      </div>
    </section>

    <section class="hero-banner" id="mainHeroSection">
      <div class="container grid-2">
        <div>
          <span class="badge" style="background:rgba(255,255,255,0.14); color:#F6E6C9; margin-bottom:14px;">{esc(settings.get('slogan', 'Right Choice Turkiye'))}</span>
          <h1>{esc(title)}</h1>
          <p style="color:#CBE0DE; margin-bottom:26px; font-size:1.04rem; max-width:540px;">{esc(subtitle)}</p>
          <div style="display:flex; gap:12px; flex-wrap:wrap;">
            <a href="/tibbi-birimler?lang={lang}" class="btn btn-primary" style="background:var(--accent-teal);">{'Explore Medical Units' if is_en else 'Tıbbi Birimleri İncele'}</a>
            <a href="/iletisim?lang={lang}" class="btn btn-outline" style="color:#fff; border-color:rgba(255,255,255,0.35);">{'Book Consultation & VIP Transfer' if is_en else 'Randevu & VIP Transfer Al'}</a>
          </div>
        </div>
        <div class="hero-visual-card">
          <img src="/static/images/clinic-hero.jpg" alt="{esc(title)}" />
          <div class="hero-stats-pill">
            <div><strong>18.500+</strong><span>{'Happy Patients' if is_en else 'Mutlu Hasta'}</span></div>
            <div><strong>%99.2</strong><span>{'Implant Success' if is_en else 'İmplant Başarısı'}</span></div>
            <div><strong>5–7 {'Days' if is_en else 'Gün'}</strong><span>{'Smile Design' if is_en else 'Gülüş Tasarımı'}</span></div>
          </div>
        </div>
      </div>
    </section>

    <div class="trust-strip">
      <div class="container trust-grid">
        <div class="trust-item">✓ {'Health Tourism Authorized' if is_en else 'Sağlık Turizmi Yetkili'}</div>
        <div class="trust-item">✓ {'VIP Airport & Hotel Transfer' if is_en else 'VIP Havalimanı & Otel'}</div>
        <div class="trust-item">✓ {'3D CBCT Digital Diagnostics' if is_en else '3D Tomografi & Tarama'}</div>
        <div class="trust-item">✓ {'24/7 Multilingual Support' if is_en else '7/24 Çok Dilli Danışman'}</div>
      </div>
    </div>

    <section class="section">
      <div class="container grid-2">
        <div>
          <span class="eyebrow">{'About Our Center' if is_en else 'Hakkımızda'}</span>
          <h2 class="section-title">{'International Oral & Dental Excellence' if is_en else 'Uluslararası Ağız ve Diş Sağlığı Merkezi'}</h2>
          <p style="color:var(--text-secondary); margin-bottom:20px;">{esc(body)}</p>
          <a href="/kurumsal?lang={lang}" class="btn btn-outline">{'Read More Corporate Info' if is_en else 'Kurumsal Sayfaya Git'}</a>
        </div>
        <div class="video-frame">
          {render_video_embed(video_url, "Clinic Intro Video")}
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="container grid-2">
        <div class="ba-box" id="baSlider">
          <div class="ba-layer">
            <img src="/static/images/smile-before.jpg" alt="{'Before Treatment' if is_en else 'Tedavi Öncesi'}" />
            <span class="ba-label left">{'Before' if is_en else 'Öncesi'}</span>
          </div>
          <div class="ba-layer ba-after" id="baAfter">
            <img src="/static/images/smile-aesthetic.jpg" alt="{'After Smile Design' if is_en else 'Gülüş Tasarımı Sonrası'}" />
            <span class="ba-label right">{'After (Veneers)' if is_en else 'Sonrası (Lamina)'}</span>
          </div>
          <div class="ba-line" id="baLine"><div class="ba-knob">&#8596;</div></div>
        </div>
        <div>
          <span class="eyebrow">{'Smile Transformation' if is_en else 'Gülüş Dönüşümü'}</span>
          <h2 class="section-title">{'Drag to Compare Before & After' if is_en else 'Tedavi Öncesi ve Sonrası Farkı Görün'}</h2>
          <p style="color:var(--text-secondary); margin-bottom:20px;">
            {'Preview how ultra-thin 0.3 mm porcelain veneers and laser whitening transform smile harmony while preserving natural tooth enamel.' if is_en else '0.3 mm ultra ince porselen lamina ve lazer beyazlatma ile doğal diş dokusunu koruyarak elde ettiğimiz estetik sonucu kaydırarak inceleyin.'}
          </p>
          <a href="/iletisim?lang={lang}" class="btn btn-primary">{'Request Free Smile Assessment' if is_en else 'Ücretsiz Gülüş Analizi Al'}</a>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <span class="eyebrow">{'4-Step Journey' if is_en else '4 Adımda Sağlık Yolculuğu'}</span>
        <h2 class="section-title">{'Your Dental Journey in Istanbul' if is_en else 'İstanbul’da Tedavi Süreciniz'}</h2>
        <div class="grid-4" style="margin-top:24px;">
          <a href="/iletisim?lang={lang}#cmsXrayBox" class="card card-body"><span class="badge">01</span><h4 style="margin:10px 0 6px;">{'Online X-Ray Review' if is_en else 'Ücretsiz Ön Analiz'}</h4><p style="font-size:0.86rem; color:var(--text-secondary);">{'Send your panoramic scan and receive a transparent treatment plan.' if is_en else 'Röntgeninizi iletin, uzmanlarımız size özel planı çıkarsın.'}</p></a>
          <a href="/iletisim?lang={lang}#cmsTransferCheck" class="card card-body"><span class="badge">02</span><h4 style="margin:10px 0 6px;">{'VIP Transfer & Hotel' if is_en else 'VIP Transfer & Otel'}</h4><p style="font-size:0.86rem; color:var(--text-secondary);">{'Private chauffeur pickup from IST/SAW airport to your hotel.' if is_en else 'Havalimanından özel araçla karşılama ve otel yerleşimi.'}</p></a>
          <a href="/tibbi-birimler?lang={lang}#dentalPlannerBox" class="card card-body"><span class="badge">03</span><h4 style="margin:10px 0 6px;">{'3D Digital Treatment' if is_en else '3D Dijital Tedavi'}</h4><p style="font-size:0.86rem; color:var(--text-secondary);">{'Painless implantology and smile design completed in 5–7 days.' if is_en else '5–7 gün içinde ağrısız implant ve estetik gülüş tasarımı.'}</p></a>
          <a href="/kurumsal?lang={lang}#qualityList" class="card card-body"><span class="badge">04</span><h4 style="margin:10px 0 6px;">{'Warranty & Follow-Up' if is_en else 'Garanti & Takip'}</h4><p style="font-size:0.86rem; color:var(--text-secondary);">{'Written international warranty and remote post-care support.' if is_en else 'Yazılı uluslararası garanti ve dönüş sonrası dijital takip.'}</p></a>
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="container">
        <span class="eyebrow">{'Medical Units' if is_en else 'Tıbbi Birimlerimiz'}</span>
        <h2 class="section-title">{'Specialized Dental Departments' if is_en else 'Öne Çıkan Tedavi Birimleri'}</h2>
        <div class="grid-3" style="margin-top:28px;">
          {services_cards}
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div style="display:flex; justify-content:space-between; align-items:end; flex-wrap:wrap; gap:12px; margin-bottom:24px;">
          <div>
            <span class="eyebrow">{'Gallery Highlights' if is_en else 'Galeriden Örnekler'}</span>
            <h2 class="section-title" style="margin-bottom:0;">{'Inside Our Clinic' if is_en else 'Kliniğimizden Kareler'}</h2>
          </div>
          <a href="/galeri?lang={lang}" class="btn btn-outline btn-sm">{'View Full Gallery' if is_en else 'Tüm Galeriyi Gör'}</a>
        </div>
        <div class="grid-4">{gallery_cards}</div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="container">
        <div style="display:flex; justify-content:space-between; align-items:end; flex-wrap:wrap; gap:12px; margin-bottom:24px;">
          <div>
            <span class="eyebrow">{'Oral Health Guide' if is_en else 'Ağız ve Diş Sağlığı Rehberi'}</span>
            <h2 class="section-title" style="margin-bottom:0;">{'Latest Clinical Articles' if is_en else 'Güncel Sağlık Makaleleri'}</h2>
          </div>
          <a href="/makaleler?lang={lang}" class="btn btn-outline btn-sm">{'All Articles' if is_en else 'Tüm Makaleler'}</a>
        </div>
        <div class="grid-2">{articles_cards}</div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div style="text-align:center; max-width:640px; margin:0 auto 28px;">
          <span class="eyebrow">{'Patient Stories' if is_en else 'Uluslararası Hasta Yorumları'}</span>
          <h2 class="section-title">{'Trusted by Patients Worldwide' if is_en else 'Dünyanın Dört Bir Yanından Memnuniyet'}</h2>
        </div>
        <div class="grid-3">
          <div class="card card-body">
            <div class="review-stars">★★★★★</div>
            <p style="font-size:0.9rem; color:var(--text-secondary); margin-bottom:12px;">"{'From Antalya airport pickup to my 8 porcelain veneers, every detail was effortless and painless.' if is_en else 'Antalya havalimanı karşılamasından 8 porselen laminama kadar her detay kusursuz ve ağrısızdı.'}"</p>
            <strong>Sarah Jenkins</strong><br/><small style="color:var(--text-muted);">London, United Kingdom</small>
          </div>
          <div class="card card-body">
            <div class="review-stars">★★★★★</div>
            <p style="font-size:0.9rem; color:var(--text-secondary); margin-bottom:12px;">"{'3D guided implants were completed in 5 days with zero swelling. Truly world-class hygiene.' if is_en else '3D rehberli implantlarım 5 günde şişlik olmadan tamamlandı. Gerçekten dünya standartlarında hijyen.'}"</p>
            <strong>Lukas Weber</strong><br/><small style="color:var(--text-muted);">Munich, Germany</small>
          </div>
          <div class="card card-body">
            <div class="review-stars">★★★★★</div>
            <p style="font-size:0.9rem; color:var(--text-secondary); margin-bottom:12px;">"{'Warm hospitality in Konyaalti and transparent pricing. My smile looks completely natural.' if is_en else 'Konyaaltı’nda harika misafirperverlik ve şeffaf fiyatlandırma. Gülüşüm tamamen doğal görünüyor.'}"</p>
            <strong>Amira Al-Mansoor</strong><br/><small style="color:var(--text-muted);">Dubai, UAE</small>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="container">
        <div style="text-align:center; max-width:640px; margin:0 auto;">
          <span class="eyebrow">{'FAQ' if is_en else 'Sıkça Sorulan Sorular'}</span>
          <h2 class="section-title">{'Frequently Asked Questions' if is_en else 'Sağlık Turizmi Hakkında Merak Edilenler'}</h2>
        </div>
        <div class="faq-list">
          <details class="faq-item" open>
            <summary>{'How many days does dental treatment in Antalya take?' if is_en else 'Antalya’da diş tedavisi ortalama kaç gün sürer?'}</summary>
            <p>{'Smile design (veneers or zirconia crowns) is completed within 5 to 7 days. Implant treatments require 3–5 days for surgical placement.' if is_en else 'Porselen lamina ve zirkonyum gülüş tasarımı 5–7 gün içinde tamamlanır. İmplant cerrahisi için ilk gelişte 3–5 gün yeterlidir.'}</p>
          </details>
          <details class="faq-item">
            <summary>{'Are VIP airport transfer and hotel included?' if is_en else 'VIP havalimanı transferi ve otel organizasyonu dahil mi?'}</summary>
            <p>{'Yes. Our private chauffeur greets you at Antalya Airport (AYT) and coordinates your hotel and clinic transfers.' if is_en else 'Evet. Antalya Havalimanı (AYT) varışınızda özel aracımız sizi karşılar; otel ve klinik arası tüm transferleriniz tarafımızdan organize edilir.'}</p>
          </details>
          <details class="faq-item">
            <summary>{'Do treatments come with an international warranty?' if is_en else 'Yapılan implant ve kaplamalar garanti kapsamında mı?'}</summary>
            <p>{'All Swiss/German implants carry a lifetime manufacturer warranty and our zirconia/veneer restorations include a written clinical warranty.' if is_en else 'Kullandığımız tüm İsviçre/Alman menşeli implantlar ömür boyu üretici garantili, zirkonyum ve lamina restorasyonlar ise yazılı klinik garanti kapsamındadır.'}</p>
          </details>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container grid-3">
        <div class="card card-body">
          <h4>{'Address' if is_en else 'Adres'}</h4>
          <p style="font-size:0.9rem; color:var(--text-secondary); margin-top:6px;">{esc(address)}</p>
        </div>
        <div class="card card-body">
          <h4>{'Phone' if is_en else 'Telefon'}</h4>
          <p style="font-size:0.9rem; color:var(--text-secondary); margin-top:6px;">{esc(phone)}</p>
        </div>
        <div class="card card-body">
          <h4>{'Email' if is_en else 'E-Posta'}</h4>
          <p style="font-size:0.9rem; color:var(--text-secondary); margin-top:6px;">{esc(email)}</p>
        </div>
      </div>
    </section>
  <script>
      document.addEventListener('DOMContentLoaded', () => {{
        const sec = document.getElementById('scrollyHero');
        const chair = document.getElementById('scrollyChairLayer');
        const head = document.getElementById('scrollyHeadlineLayer');
        const tab = document.getElementById('scrollyTabletLayer');
        const arm = document.getElementById('scrollyArm');
        const bez = document.getElementById('scrollyBezel');
        const scr = document.getElementById('scrollyScreen');
        const skip = document.getElementById('scrollySkipBtn');
        if (!sec || !chair || !tab) return;

        const mapR = (v, a, b, c, d) => c + (d - c) * Math.max(0, Math.min(1, (v - a) / (b - a)));
        let cur = 0, tgt = 0, raf = null;

        function render() {{
          cur += (tgt - cur) * 0.14;
          if (Math.abs(tgt - cur) < 0.0005) cur = tgt;
          const p = cur;

          const cS = p < 0.35 ? mapR(p, 0, 0.35, 1, 1.08) : mapR(p, 0.35, 0.95, 1.08, 1.85);
          const cY = mapR(p, 0, 0.75, 0, -5);
          const cO = p < 0.75 ? 1 : mapR(p, 0.75, 0.98, 1, 0.15);
          chair.style.transform = `scale(${{cS.toFixed(4)}}) translateY(${{cY.toFixed(2)}}%)`;
          chair.style.opacity = cO.toFixed(3);

          if (head) {{
            head.style.opacity = mapR(p, 0.05, 0.34, 1, 0).toFixed(3);
            head.style.transform = `translateY(${{mapR(p, 0, 0.34, 0, -48).toFixed(1)}}px)`;
          }}

          const tY = p < 0.72 ? mapR(p, 0.30, 0.72, -120, 0) : 0;
          const tS = p < 0.72 ? mapR(p, 0.30, 0.72, 0.72, 1) : mapR(p, 0.72, 1.0, 1, 3.6);
          const tR = p < 0.72 ? mapR(p, 0.30, 0.72, 16, 0) : 0;
          tab.style.transform = `translateY(${{tY.toFixed(2)}}%) scale(${{tS.toFixed(4)}}) rotateX(${{tR.toFixed(2)}}deg)`;

          if (arm) arm.style.opacity = (p < 0.72 ? mapR(p, 0.32, 0.50, 0, 1) : mapR(p, 0.74, 0.86, 1, 0)).toFixed(3);
          if (bez) bez.style.opacity = mapR(p, 0.78, 0.94, 1, 0).toFixed(3);
          if (scr) scr.style.opacity = (p < 0.72 ? mapR(p, 0.45, 0.72, 0.5, 1) : mapR(p, 0.88, 1.0, 1, 0)).toFixed(3);

          if (Math.abs(tgt - cur) >= 0.0005) raf = requestAnimationFrame(render);
          else raf = null;
        }}

        function onScroll() {{
          const r = sec.getBoundingClientRect();
          const sc = sec.offsetHeight - window.innerHeight;
          if (sc > 0) tgt = Math.max(0, Math.min(1, -r.top / sc));
          if (!raf) raf = requestAnimationFrame(render);
        }}

        window.addEventListener('scroll', onScroll, {{ passive: true }});
        onScroll();

        if (skip) {{
          skip.addEventListener('click', () => {{
            const mh = document.getElementById('mainHeroSection');
            if (mh) mh.scrollIntoView({{ behavior: 'smooth' }});
          }});
        }}
      }});
    </script>"""

    return render_layout(title, content, settings, lang, "/")


def render_corporate(page, settings, lang="tr"):
    is_en = lang == "en"
    title = page["title_en" if is_en else "title_tr"]
    subtitle = page["subtitle_en" if is_en else "subtitle_tr"]
    body = page["body_en" if is_en else "body_tr"]

    equipment_rows = (
        [
            ("3D CBCT Dental Tomography", "Germany", "Low-dose 3D bone & root imaging"),
            ("iTero / 3Shape Intraoral Scanner", "Denmark", "0.02mm tray-free optical impression"),
            ("Zeiss Endodontic Microscope", "Germany", "25x magnification root canal precision"),
            ("CAD/CAM Zirconia Milling Unit", "Switzerland", "Same-day custom ceramic restorations"),
        ]
        if is_en
        else [
            ("3D CBCT Dental Tomografi", "Almanya", "Düşük dozlu 3 boyutlu kemik ve kök görüntüleme"),
            ("3Shape Ağız İçi Optik Tarayıcı", "Danimarka", "0.02 mm hassasiyetli ölçüsüz dijital tarama"),
            ("Zeiss Endodontik Mikroskop", "Almanya", "25x büyütme ile hassas kanal tedavisi"),
            ("CAD/CAM Zirkonyum Üretim Ünitesi", "İsviçre", "Aynı gün kişiye özel seramik restorasyon"),
        ]
    )

    rows_html = "".join(
        f"<tr><td><strong>{esc(r[0])}</strong></td><td>{esc(r[1])}</td><td>{esc(r[2])}</td></tr>"
        for r in equipment_rows
    )

    ol_items = (
        [
            "Online pre-evaluation with panoramic X-ray submission",
            "VIP airport transfer and boutique hotel check-in in Istanbul",
            "Day 1: 3D CBCT scan and specialist board consultation",
            "Treatment execution and post-care digital follow-up",
        ]
        if is_en
        else [
            "Panoramik röntgen ile ücretsiz ön değerlendirme ve planlama",
            "İstanbul havalimanı VIP transfer ve anlaşmalı otel yerleşimi",
            "1. Gün: 3D tomografi taraması ve uzman konsey muayenesi",
            "Tedavi uygulaması ve ülke dönüşü dijital kontrol takibi",
        ]
    )

    ul_items = (
        [
            "Ministry of Health International Health Tourism Authorization",
            "Class-A autoclave sterilization and single-use surgical kits",
            "Multilingual patient coordinators (Turkish, English, Arabic, German)",
            "Written international warranty on implants and zirconia crowns",
        ]
        if is_en
        else [
            "T.C. Sağlık Bakanlığı Uluslararası Sağlık Turizmi Yetki Belgesi",
            "A sınıfı otoklav sterilizasyon ve tek kullanımlık cerrahi setler",
            "Çok dilli uluslararası hasta koordinasyon ekibi",
            "İmplant ve zirkonyum restorasyonlarda yazılı uluslararası garanti",
        ]
    )

    ol_html = "".join(f"<li>{esc(i)}</li>" for i in ol_items)
    ul_html = "".join(f"<li>{esc(i)}</li>" for i in ul_items)

    content = f"""
    <section class="page-banner">
      <div class="container">
        <h1>{esc(title)}</h1>
        <p>{esc(subtitle)}</p>
      </div>
    </section>

    <section class="section">
      <div class="container grid-2">
        <div>
          <img src="/static/images/reception-lounge.jpg" alt="{esc(title)}" style="border-radius:20px; width:100%; height:360px; object-fit:cover; box-shadow:var(--shadow-md);" />
        </div>
        <div>
          <span class="eyebrow">{'Corporate Identity' if is_en else 'Kurumsal Tanıtım'}</span>
          <h2 class="section-title">{esc(settings.get('brand_name'))} — {esc(settings.get('slogan'))}</h2>
          <p style="color:var(--text-secondary);">{esc(body)}</p>
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="container">
        <span class="eyebrow">{'Infrastructure' if is_en else 'Teknik Altyapı'}</span>
        <h2 class="section-title">{'Equipment & Medical Devices' if is_en else 'Donanım ve Teçhizat Tablosu'}</h2>
        <div style="overflow-x:auto; margin-top:20px;">
          <table class="data-table">
            <thead>
              <tr>
                <th>{'Device / System' if is_en else 'Cihaz / Sistem'}</th>
                <th>{'Origin' if is_en else 'Menşei'}</th>
                <th>{'Clinical Purpose' if is_en else 'Klinik Kullanım Amacı'}</th>
              </tr>
            </thead>
            <tbody>{rows_html}</tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container grid-2">
        <div class="card card-body">
          <h3 style="margin-bottom:14px;">{'Patient Journey Steps (Ordered List)' if is_en else 'Sağlık Turizmi Tedavi Süreci (Sıralı Liste)'}</h3>
          <ol class="styled-list">{ol_html}</ol>
        </div>
        <div class="card card-body" id="qualityList">
          <h3 style="margin-bottom:14px;">{'Quality & Accreditation (Unordered List)' if is_en else 'Kalite ve Akreditasyon Standartları (Sırasız Liste)'}</h3>
          <ul class="styled-list">{ul_html}</ul>
        </div>
      </div>
    </section>"""

    return render_layout(title, content, settings, lang, "/kurumsal")


def render_services(page, services, settings, lang="tr"):
    is_en = lang == "en"
    title = page["title_en" if is_en else "title_tr"]
    subtitle = page["subtitle_en" if is_en else "subtitle_tr"]

    cards = ""
    for s in services:
        st = s["title_en" if is_en else "title_tr"]
        sd = s["desc_en" if is_en else "desc_tr"]
        cards += f"""
        <article class="card" style="display:flex; flex-direction:column;">
          <img src="{esc(s['image_url'])}" alt="{esc(st)}" class="card-img" style="height:260px;" loading="lazy" />
          <div class="card-body" style="flex:1; display:flex; flex-direction:column; justify-content:space-between;">
            <div>
              <h3 style="font-size:1.35rem; margin-bottom:10px;">{esc(st)}</h3>
              <p style="color:var(--text-secondary);">{esc(sd)}</p>
            </div>
            <div style="margin-top:16px;">
              <a href="#dentalPlannerBox" class="btn btn-outline btn-sm">{'Select on Tooth Chart ↓' if is_en else '32 Diş Şemasında Seç ↓'}</a>
            </div>
          </div>
        </article>"""

    content = f"""
    <section class="page-banner">
      <div class="container">
        <h1>{esc(title)}</h1>
        <p>{esc(subtitle)}</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="grid-2">{cards}</div>

        <!-- Interactive 32-Tooth Treatment Planner -->
        <div class="dental-planner-box" id="dentalPlannerBox" data-lang="{lang}">
          <div class="planner-head">
            <div>
              <h2 style="font-size:1.45rem; color:#fff;">{'Interactive 32-Tooth Treatment Planner' if is_en else 'İnteraktif 32 Diş Tedavi Planlayıcısı'}</h2>
              <p style="font-size:0.86rem; color:#B9D1CF;">{'Click any tooth to assign a treatment and book a complimentary clinical assessment.' if is_en else 'İstediğiniz dişe tıklayıp yapılacak işlemi seçin ve ücretsiz ön muayene randevusuna aktarın.'}</p>
            </div>
            <button type="button" class="btn btn-outline btn-sm" id="plannerXrayBtn" style="color:#7DD3FC; border-color:rgba(125,211,252,0.45);">
              {'Panoramic X-Ray Mode' if is_en else 'Panoramik Röntgen Modu'}
            </button>
          </div>
          <div class="planner-grid">
            <div class="planner-chart" id="plannerChartArea">
              <div class="fullmouth-bar" id="fullMouthBar">
                <span style="font-size:0.74rem; font-weight:700; text-transform:uppercase; color:var(--accent-primary);">{'Full-Mouth:' if is_en else 'Tüm Ağız İşlemleri:'}</span>
              </div>
              <div class="palette-row" id="plannerPalette"></div>
              <div class="jaw-box">
                <div style="font-size:0.72rem; font-weight:700; text-transform:uppercase; color:var(--text-muted); margin-bottom:8px;">{'Upper Jaw (18–28)' if is_en else 'Üst Çene (18–28)'}</div>
                <div class="arch-grid" id="upperArch"></div>
              </div>
              <div class="jaw-box">
                <div class="arch-grid" id="lowerArch"></div>
                <div style="font-size:0.72rem; font-weight:700; text-transform:uppercase; color:var(--text-muted); margin-top:8px;">{'Lower Jaw (48–38)' if is_en else 'Alt Çene (48–38)'}</div>
              </div>
            </div>
            <aside class="planner-side">
              <div style="background:var(--bg-secondary); padding:16px; border-radius:12px;">
                <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
                  <span class="badge" id="selectedToothLabel" style="font-size:0.95rem; padding:6px 12px;">#16</span>
                  <strong>{'Selected Tooth Treatment' if is_en else 'Seçili Diş İşlemi'}</strong>
                </div>
                <select id="toothTreatmentSelect" class="form-control"></select>
              </div>
              <div style="display:flex; justify-content:space-between; align-items:center;">
                <span style="font-weight:700; font-size:0.94rem;">{'Your Planned Treatments' if is_en else 'Seçilen Tedavi Planı'}</span>
                <button type="button" id="clearAllPlanBtn" style="background:none; border:none; color:var(--accent-coral); font-size:0.8rem; font-weight:700; cursor:pointer;">{'Clear All' if is_en else 'Tümünü Temizle'}</button>
              </div>
              <div id="selectedPlanList" style="display:grid; gap:8px; max-height:220px; overflow-y:auto;"></div>
              <div style="margin-top:auto; padding-top:14px; border-top:1px solid var(--border-subtle);">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
                  <span style="font-size:0.86rem; color:var(--text-secondary);">{'Plan Summary:' if is_en else 'Plan Özeti:'}</span>
                  <strong id="selectedPlanTotal" style="font-size:0.92rem; color:var(--accent-primary);">0 Seçili</strong>
                </div>
                <a href="/iletisim?lang={lang}" id="bookWithPlanBtn" class="btn btn-primary" style="width:100%;">{'Book Appointment With This Plan' if is_en else 'Bu Planla Randevu Oluştur'}</a>
              </div>
            </aside>
          </div>
        </div>
      </div>
    </section>
    <script src="/static/js/dental-planner.js"></script>"""

    return render_layout(title, content, settings, lang, "/tibbi-birimler")


def render_doctors(page, doctors, settings, lang="tr"):
    is_en = lang == "en"
    title = page["title_en" if is_en else "title_tr"]
    subtitle = page["subtitle_en" if is_en else "subtitle_tr"]

    cards = ""
    for d in doctors:
        dt = d["title_en" if is_en else "title_tr"]
        db = d["bio_en" if is_en else "bio_tr"]
        cards += f"""
        <article class="card" style="display:flex; flex-direction:column;">
          <a href="/doktor/{d['id']}?lang={lang}" style="display:block;">
            <img src="{esc(d['image_url'])}" alt="{esc(d['name'])}" class="doctor-img" loading="lazy" />
          </a>
          <div class="card-body" style="flex:1; display:flex; flex-direction:column; justify-content:space-between;">
            <div>
              <a href="/doktor/{d['id']}?lang={lang}"><h3 style="font-size:1.25rem;">{esc(d['name'])}</h3></a>
              <span class="badge" style="margin:6px 0 10px;">{esc(dt)}</span>
              <p style="font-size:0.92rem; color:var(--text-secondary);">{esc(db)}</p>
            </div>
            <div style="margin-top:16px; display:grid; grid-template-columns:1fr 1fr; gap:8px;">
              <a href="/doktor/{d['id']}?lang={lang}" class="btn btn-primary btn-sm">{'View Profile' if is_en else 'Özgeçmişi Oku'}</a>
              <a href="/iletisim?lang={lang}&doctor={quote(d['name'])}" class="btn btn-outline btn-sm">{'Book →' if is_en else 'Randevu →'}</a>
            </div>
          </div>
        </article>"""

    content = f"""
    <section class="page-banner">
      <div class="container">
        <h1>{esc(title)}</h1>
        <p>{esc(subtitle)}</p>
      </div>
    </section>
    <section class="section">
      <div class="container grid-3">{cards}</div>
    </section>"""

    return render_layout(title, content, settings, lang, "/doktorlar")


def render_doctor_detail(doctor, settings, lang="tr"):
    is_en = lang == "en"
    dt = doctor["title_en" if is_en else "title_tr"]
    db = doctor["bio_en" if is_en else "bio_tr"]

    extra_details = (
        f"{esc(doctor['name'])} actively serves international health tourism patients at Selora Dental Antalya, combining 3D digital diagnostics, CBCT-guided planning, and minimally invasive clinical protocols."
        if is_en
        else f"{esc(doctor['name'])}, Selora Dental Konyaaltı/Antalya merkezinde uluslararası sağlık turizmi hastalarına 3D dijital teşhis, CBCT rehberli planlama ve minimal invaziv tedavi protokolleriyle hizmet vermektedir."
    )

    highlights = (
        [
            "International Patient Consultation & 3D Treatment Planning",
            "Fluent Clinical Communication (Turkish & English)",
            "ISO & Ministry of Health Accredited Clinical Protocols",
        ]
        if is_en
        else [
            "Uluslararası Hasta Konsültasyonu ve 3D Dijital Planlama",
            "Türkçe ve İngilizce Akıcı Klinik İletişim",
            "Sağlık Bakanlığı Sağlık Turizmi Yetkili Klinik Protokolleri",
        ]
    )
    hl_html = "".join(f"<li>{esc(h)}</li>" for h in highlights)

    content = f"""
    <section class="page-banner">
      <div class="container">
        <a href="/doktorlar?lang={lang}" style="display:inline-block; color:#A7F3D0; font-size:0.86rem; font-weight:600; margin-bottom:12px;">← {'Back to All Doctors' if is_en else 'Tüm Doktorlara Dön'}</a>
        <h1>{esc(doctor['name'])}</h1>
        <p>{esc(dt)}</p>
      </div>
    </section>
    <section class="section">
      <div class="container grid-2" style="align-items:start;">
        <div class="card">
          <img src="{esc(doctor['image_url'])}" alt="{esc(doctor['name'])}" style="width:100%; max-height:520px; object-fit:cover; object-position:center top;" />
        </div>
        <div class="card card-body" style="padding:32px;">
          <span class="badge" style="margin-bottom:12px;">{esc(dt)}</span>
          <h2 style="font-size:1.75rem; margin-bottom:14px;">{'About the Specialist' if is_en else 'Hekim Özgeçmişi ve Uzmanlık'}</h2>
          <p style="color:var(--text-secondary); margin-bottom:14px;">{esc(db)}</p>
          <p style="color:var(--text-secondary); margin-bottom:20px;">{extra_details}</p>

          <h4 style="margin-bottom:10px;">{'Clinical Focus & Standards' if is_en else 'Klinik Odak ve Standartlar'}</h4>
          <ul class="styled-list" style="margin-bottom:26px;">{hl_html}</ul>

          <div style="display:flex; gap:12px; flex-wrap:wrap;">
            <a href="/iletisim?lang={lang}&doctor={quote(doctor['name'])}" class="btn btn-primary">{'Book Appointment with This Doctor →' if is_en else 'Bu Doktordan Randevu Al →'}</a>
            <a href="/tibbi-birimler?lang={lang}#dentalPlannerBox" class="btn btn-outline">{'Open 32-Tooth Planner' if is_en else '32 Diş Şemasını Aç'}</a>
          </div>
        </div>
      </div>
    </section>"""

    return render_layout(doctor["name"], content, settings, lang, f"/doktor/{doctor['id']}")


def render_gallery(page, items, settings, lang="tr"):
    is_en = lang == "en"
    title = page["title_en" if is_en else "title_tr"]
    subtitle = page["subtitle_en" if is_en else "subtitle_tr"]

    photos = [i for i in items if i["media_type"] == "photo"]
    videos = [i for i in items if i["media_type"] == "video"]

    photo_html = ""
    for p in photos:
        pt = p["title_en" if is_en else "title_tr"]
        pd = p["desc_en" if is_en else "desc_tr"]
        photo_html += f"""
        <article class="card">
          <img src="{esc(p['media_url'])}" alt="{esc(pt)}" class="card-img" />
          <div class="card-body">
            <h3 style="font-size:1.08rem; margin-bottom:6px;">{esc(pt)}</h3>
            <p style="font-size:0.86rem; color:var(--text-secondary);">{esc(pd)}</p>
          </div>
        </article>"""

    video_html = ""
    for v in videos:
        vt = v["title_en" if is_en else "title_tr"]
        vd = v["desc_en" if is_en else "desc_tr"]
        video_html += f"""
        <article class="card" style="padding:24px;">
          <div class="video-frame" style="margin-bottom:16px;">
            {render_video_embed(v['media_url'], vt)}
          </div>
          <h3 style="font-size:1.25rem; margin-bottom:6px;">{esc(vt)}</h3>
          <p style="font-size:0.92rem; color:var(--text-secondary);">{esc(vd)}</p>
        </article>"""

    content = f"""
    <section class="page-banner">
      <div class="container">
        <h1>{esc(title)}</h1>
        <p>{esc(subtitle)}</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <span class="eyebrow">{'Photo Gallery' if is_en else 'Fotoğraf Galerisi'} ({len(photos)})</span>
        <div class="grid-4" style="margin-top:16px; margin-bottom:48px;">{photo_html}</div>

        <span class="eyebrow">{'Clinic Video' if is_en else 'Tanıtım Videosu'}</span>
        <div style="margin-top:16px;">{video_html}</div>
      </div>
    </section>"""

    return render_layout(title, content, settings, lang, "/galeri")


def render_articles(page, articles, settings, lang="tr"):
    is_en = lang == "en"
    title = page["title_en" if is_en else "title_tr"]
    subtitle = page["subtitle_en" if is_en else "subtitle_tr"]

    categories = []
    for a in articles:
        cat = a["category_en" if is_en else "category_tr"]
        if cat not in categories:
            categories.append(cat)

    filter_chips = f'<button type="button" class="p-chip active" data-cat="all">{"All" if is_en else "Tümü"}</button>'
    filter_chips += "".join(f'<button type="button" class="p-chip" data-cat="{esc(c)}">{esc(c)}</button>' for c in categories)

    cards = ""
    for a in articles:
        at = a["title_en" if is_en else "title_tr"]
        ac = a["category_en" if is_en else "category_tr"]
        tags_raw = a["tags_en" if is_en else "tags_tr"]
        acontent = a["content_en" if is_en else "content_tr"]
        tags_html = "".join(f'<span class="tag">#{esc(t.strip())}</span>' for t in tags_raw.split(",") if t.strip())
        cards += f"""
        <article class="card card-body article-card-item" data-cat="{esc(ac)}" id="article-{a['id']}" style="padding:28px;">
          <div style="margin-bottom:10px;">
            <span class="badge">{esc(ac)}</span>
          </div>
          <h2 style="font-size:1.55rem; margin-bottom:12px;">{esc(at)}</h2>
          <p style="color:var(--text-secondary); margin-bottom:14px;">{esc(acontent)}</p>
          <div>{tags_html}</div>
        </article>"""

    content = f"""
    <section class="page-banner">
      <div class="container">
        <h1>{esc(title)}</h1>
        <p>{esc(subtitle)}</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div id="articleFilterBar" style="display:flex; flex-wrap:wrap; gap:8px; margin-bottom:24px;">{filter_chips}</div>
        <div style="display:grid; gap:24px;">{cards}</div>
      </div>
    </section>
    <script>
      document.addEventListener('DOMContentLoaded', () => {{
        const chips = document.querySelectorAll('#articleFilterBar .p-chip');
        const items = document.querySelectorAll('.article-card-item');
        chips.forEach(ch => ch.addEventListener('click', () => {{
          chips.forEach(c => c.classList.remove('active'));
          ch.classList.add('active');
          const cat = ch.dataset.cat;
          items.forEach(it => {{
            it.style.display = (cat === 'all' || it.dataset.cat === cat) ? 'block' : 'none';
          }});
        }}));
      }});
    </script>"""

    return render_layout(title, content, settings, lang, "/makaleler")


def render_contact(page, settings, lang="tr", sent=False, prefill_plan="", prefill_doctor=""):
    is_en = lang == "en"
    title = page["title_en" if is_en else "title_tr"]
    subtitle = page["subtitle_en" if is_en else "subtitle_tr"]
    address = settings.get("address_en" if is_en else "address_tr", "")
    phone = settings.get("phone", "")
    email = settings.get("email", "")
    domain = settings.get("domain", "")

    success_banner = (
        f'<div style="padding:14px 16px; border-radius:10px; background:#DCFCE7; color:#166534; font-weight:600; margin-bottom:16px;">{"Your message has been saved successfully. Our team will contact you shortly." if is_en else "Mesajınız başarıyla kaydedildi. Ekibimiz en kısa sürede dönüş yapacaktır."}</div>'
        if sent
        else ""
    )

    content = f"""
    <section class="page-banner">
      <div class="container">
        <span class="badge" style="background:rgba(255,255,255,0.14); color:#F6E6C9; margin-bottom:10px;">{esc(settings.get('slogan', 'Right Choice Turkiye'))}</span>
        <h1>{esc(title)}</h1>
        <p>{esc(subtitle)}</p>
      </div>
    </section>

    <section class="section">
      <div class="container contact-layout">
        <!-- Left Column: Dark Luxury Clinic Card + Map -->
        <div style="display:grid; gap:22px;">
          <div class="contact-dark-card">
            <img src="/static/images/reception-lounge.jpg" alt="{esc(settings.get('brand_name'))} VIP Reception" />
            <div style="padding:24px;">
              <span style="font-size:0.72rem; font-weight:700; letter-spacing:0.16em; text-transform:uppercase; color:#6EE7B7;">{'VIP Patient Concierge' if is_en else 'VIP Hasta Danışma'}</span>
              <h3 style="font-size:1.45rem; color:#fff; margin:6px 0 10px;">{esc(settings.get('brand_name'))} — Antalya</h3>
              <p style="font-size:0.88rem; color:#C4D8D6;">{'Free panoramic review, airport chauffeur pickup, and multilingual clinical coordination.' if is_en else 'Ücretsiz ön değerlendirme, havalimanı VIP karşılama ve 7/24 hasta koordinasyon desteği.'}</p>

              <div class="contact-info-grid">
                <div class="contact-mini-box">
                  <small>{'Phone / WhatsApp' if is_en else 'Telefon / WhatsApp'}</small>
                  <span>{esc(phone)}</span>
                </div>
                <div class="contact-mini-box">
                  <small>{'Email' if is_en else 'E-Posta'}</small>
                  <span>{esc(email)}</span>
                </div>
                <div class="contact-mini-box">
                  <small>{'Working Hours' if is_en else 'Çalışma Saatleri'}</small>
                  <span>{'Mon–Sat: 09:00–20:00' if is_en else 'Pzt–Cmt: 09:00–20:00'}</span>
                </div>
                <div class="contact-mini-box">
                  <small>{'Address' if is_en else 'Adres'}</small>
                  <span>{esc(address)}</span>
                </div>
              </div>
            </div>
          </div>

          <div class="card" style="overflow:hidden; height:320px;">
            <iframe
              title="Clinic Location Map"
              width="100%"
              height="100%"
              style="border:0;"
              loading="lazy"
              src="https://maps.google.com/maps?q=Konyaalti%20Antalya&t=&z=13&ie=UTF8&iwloc=&output=embed">
            </iframe>
          </div>
        </div>

        <!-- Right Column: Step-by-Step Booking & Transfer Panel -->
        <div class="booking-form-panel">
          <span class="eyebrow">{'Online Booking & Contact' if is_en else 'Online Randevu & Transfer'}</span>
          <h2 style="font-size:1.75rem; margin-bottom:6px;">{'Reserve Your Dental Suite' if is_en else 'Randevunuzu Hemen Oluşturun'}</h2>
          <p style="font-size:0.88rem; color:var(--text-secondary); margin-bottom:14px;">{'Select your preferred day, time slot, and optional VIP transfer below.' if is_en else 'Uygun gün ve saati seçin; dilerseniz diş filminizi ve VIP transfer talebinizi ekleyin.'}</p>

          {success_banner}

          <form method="POST" action="/iletisim?lang={lang}">
            <input type="hidden" name="app_time" id="cmsAppTime" value="10:30" />

            <div class="form-step-title">01 • {'Patient Details' if is_en else 'Hasta Bilgileri'}</div>
            <div class="grid-2" style="gap:12px;">
              <div class="form-group">
                <label>{'Full Name' if is_en else 'Adınız Soyadınız'} *</label>
                <input type="text" name="name" class="form-control" placeholder="{'e.g. Sarah Jenkins' if is_en else 'Örn: Ahmet Yılmaz'}" required />
              </div>
              <div class="form-group">
                <label>{'Country' if is_en else 'Ülke'}</label>
                <input type="text" name="country" class="form-control" placeholder="{'United Kingdom' if is_en else 'Türkiye / Almanya'}" />
              </div>
            </div>
            <div class="grid-2" style="gap:12px;">
              <div class="form-group">
                <label>{'Email Address' if is_en else 'E-Posta Adresiniz'} *</label>
                <input type="email" name="email" class="form-control" placeholder="name@example.com" required />
              </div>
              <div class="form-group">
                <label>{'Phone / WhatsApp' if is_en else 'Telefon / WhatsApp'}</label>
                <input type="text" name="phone" class="form-control" placeholder="+90 5XX XXX XX XX" />
              </div>
            </div>

            <div class="form-step-title">02 • {'Doctor, Day & Time Slot' if is_en else 'Doktor, Gün ve Saat Seçimi'}</div>
            <div class="grid-2" style="gap:12px;">
              <div class="form-group">
                <label>{'Preferred Doctor' if is_en else 'Tercih Edilen Doktor'}</label>
                <select name="doctor" class="form-control">
                  <option value="İlk Müsait Uzman">{'First Available Specialist' if is_en else 'İlk Müsait Uzman'}</option>
                  <option value="Dt. Elif Karahan" {'selected' if prefill_doctor == 'Dt. Elif Karahan' else ''}>Dt. Elif Karahan ({'Aesthetic' if is_en else 'Estetik & Gülüş'})</option>
                  <option value="Uzm. Dt. Kerem Yalçın" {'selected' if prefill_doctor == 'Uzm. Dt. Kerem Yalçın' else ''}>Uzm. Dt. Kerem Yalçın ({'Implant' if is_en else 'İmplant & Cerrahi'})</option>
                  <option value="Doç. Dr. Selin Demirtaş" {'selected' if prefill_doctor == 'Doç. Dr. Selin Demirtaş' else ''}>Doç. Dr. Selin Demirtaş ({'Endodontics' if is_en else 'Kanal & Dolgu'})</option>
                </select>
              </div>
              <div class="form-group">
                <label>{'Selected Date' if is_en else 'Seçili Tarih'}</label>
                <input type="date" name="app_date" id="cmsAppDate" class="form-control" />
              </div>
            </div>

            <div class="day-strip-cms" id="cmsDayStrip"></div>

            <div class="form-group">
              <label>{'Available Time Slots' if is_en else 'Müsait Saatler'}</label>
              <div id="cmsTimeSlots" style="display:flex; flex-wrap:wrap; gap:8px;">
                <button type="button" class="p-chip" data-time="09:30">09:30</button>
                <button type="button" class="p-chip active" data-time="10:30">10:30</button>
                <button type="button" class="p-chip" data-time="11:30" disabled style="opacity:0.45; text-decoration:line-through; cursor:not-allowed;">11:30 ({'Booked' if is_en else 'Dolu'})</button>
                <button type="button" class="p-chip" data-time="14:00">14:00</button>
                <button type="button" class="p-chip" data-time="15:30">15:30</button>
                <button type="button" class="p-chip" data-time="17:00">17:00</button>
              </div>
            </div>

            <div class="form-step-title">03 • {'X-Ray Upload & VIP Transfer' if is_en else 'Diş Filmi & VIP Transfer'}</div>
            <div class="form-group">
              <div class="xray-drop-box" id="cmsXrayBox">
                <input type="file" id="cmsXrayInput" accept=".jpg,.jpeg,.png,.pdf" hidden />
                <strong style="display:block; font-size:0.86rem; color:var(--accent-primary);">{'Upload Panoramic X-Ray / Dental Scan (Optional)' if is_en else 'Yeni Çekilmiş Diş Filmi / Röntgen Yükle (Opsiyonel)'}</strong>
                <span id="cmsXrayInfo" style="font-size:0.78rem; color:var(--text-muted);">{'Click to select JPG, PNG or PDF file' if is_en else 'JPG, PNG veya PDF seçmek için tıklayın'}</span>
              </div>
            </div>

            <div class="form-group" style="background:var(--accent-teal-light); padding:14px; border-radius:12px; border:1px solid rgba(42,157,143,0.25);">
              <label style="display:flex; align-items:center; gap:8px; cursor:pointer; margin:0;">
                <input type="checkbox" name="needs_transfer" id="cmsTransferCheck" value="1" />
                <span>{'Request VIP Airport & Hotel Transfer' if is_en else 'VIP Havalimanı & Otel Transferi İstiyorum'}</span>
              </label>
              <div id="cmsFlightFields" style="display:none; grid-template-columns:1fr 1fr; gap:8px; margin-top:10px;">
                <select name="airport" class="form-control" style="font-size:0.84rem;">
                  <option value="AYT - Antalya Havalimanı">{'AYT - Antalya Airport' if is_en else 'AYT - Antalya Havalimanı'}</option>
                  <option value="IST - İstanbul Havalimanı">{'IST - Istanbul Airport' if is_en else 'IST - İstanbul Havalimanı'}</option>
                  <option value="SAW - Sabiha Gökçen">{'SAW - Sabiha Gokcen Airport' if is_en else 'SAW - Sabiha Gökçen'}</option>
                </select>
                <input type="text" name="flight_code" class="form-control" placeholder="{'Flight Code (e.g. TK1984)' if is_en else 'Uçuş Kodu (Örn: TK1984)'}" style="font-size:0.84rem;" />
              </div>
            </div>

            <div class="form-group">
              <label>{'Your Message / Treatment Request' if is_en else 'Mesajınız / Tedavi Talebiniz'} *</label>
              <textarea name="message" rows="3" class="form-control" required>{esc(f"Planlanan Diş Tedavisi: {prefill_plan}" if prefill_plan else "")}</textarea>
            </div>
            <button type="submit" class="btn btn-primary" style="width:100%; padding:14px;">{'Confirm Appointment & Send' if is_en else 'Randevuyu Onayla ve Gönder'}</button>
          </form>
        </div>
      </div>
    </section>
  <script>
      document.addEventListener('DOMContentLoaded', () => {{
        const isEnPage = "{lang}" === "en";
        const dateIn = document.getElementById('cmsAppDate');
        const dayStrip = document.getElementById('cmsDayStrip');
        const days = isEnPage ? ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'] : ['Paz','Pzt','Sal','Çar','Per','Cum','Cmt'];

        const toIso = (d) => d.toISOString().split('T')[0];
        const start = new Date(); start.setDate(start.getDate() + 1);
        if (start.getDay() === 0) start.setDate(start.getDate() + 1);
        if (dateIn && !dateIn.value) dateIn.value = toIso(start);

        function renderDays() {{
          if (!dayStrip || !dateIn) return;
          dayStrip.innerHTML = '';
          const now = new Date();
          for (let i = 1; i <= 7; i++) {{
            const d = new Date(now); d.setDate(now.getDate() + i);
            const iso = toIso(d);
            const isSun = d.getDay() === 0;
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.disabled = isSun;
            btn.className = `day-pill-cms ${{dateIn.value === iso ? 'active' : ''}} ${{isSun ? 'closed' : ''}}`;
            btn.innerHTML = `<strong>${{d.getDate()}} ${{days[d.getDay()]}}</strong><small>${{isSun ? (isEnPage ? 'Closed' : 'Nöbet') : (isEnPage ? '5 Open' : '5 Müsait')}}</small>`;
            btn.addEventListener('click', () => {{ dateIn.value = iso; renderDays(); }});
            dayStrip.appendChild(btn);
          }}
        }}
        if (dateIn) dateIn.addEventListener('change', renderDays);
        renderDays();

        const timeIn = document.getElementById('cmsAppTime');
        document.querySelectorAll('#cmsTimeSlots .p-chip:not([disabled])').forEach(btn => {{
          btn.addEventListener('click', () => {{
            document.querySelectorAll('#cmsTimeSlots .p-chip').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            if (timeIn) timeIn.value = btn.dataset.time;
          }});
        }});
        const trCheck = document.getElementById('cmsTransferCheck');
        const flFields = document.getElementById('cmsFlightFields');
        if (trCheck && flFields) {{
          trCheck.addEventListener('change', () => {{
            flFields.style.display = trCheck.checked ? 'grid' : 'none';
          }});
        }}
        const xrayBox = document.getElementById('cmsXrayBox');
        const xrayIn = document.getElementById('cmsXrayInput');
        const xrayInfo = document.getElementById('cmsXrayInfo');
        if (xrayBox && xrayIn && xrayInfo) {{
          xrayBox.addEventListener('click', () => xrayIn.click());
          xrayIn.addEventListener('change', () => {{
            if (xrayIn.files[0]) {{
              xrayInfo.textContent = '✓ ' + xrayIn.files[0].name;
              xrayInfo.style.color = 'var(--accent-teal)';
              xrayInfo.style.fontWeight = '700';
            }}
          }});
        }}
      }});
    </script>"""

    return render_layout(title, content, settings, lang, "/iletisim")
