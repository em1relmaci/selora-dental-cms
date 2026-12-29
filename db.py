import sqlite3
import os
import hashlib

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cms.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def hash_pw(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS site_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS pages (
            slug TEXT PRIMARY KEY,
            title_tr TEXT NOT NULL,
            title_en TEXT NOT NULL,
            subtitle_tr TEXT NOT NULL,
            subtitle_en TEXT NOT NULL,
            body_tr TEXT NOT NULL,
            body_en TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title_tr TEXT NOT NULL,
            title_en TEXT NOT NULL,
            desc_tr TEXT NOT NULL,
            desc_en TEXT NOT NULL,
            image_url TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            title_tr TEXT NOT NULL,
            title_en TEXT NOT NULL,
            bio_tr TEXT NOT NULL,
            bio_en TEXT NOT NULL,
            image_url TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS gallery (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            media_type TEXT NOT NULL DEFAULT 'photo',
            title_tr TEXT NOT NULL,
            title_en TEXT NOT NULL,
            desc_tr TEXT NOT NULL,
            desc_en TEXT NOT NULL,
            media_url TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title_tr TEXT NOT NULL,
            title_en TEXT NOT NULL,
            category_tr TEXT NOT NULL,
            category_en TEXT NOT NULL,
            tags_tr TEXT NOT NULL,
            tags_en TEXT NOT NULL,
            content_tr TEXT NOT NULL,
            content_en TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            message TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT NOT NULL,
            country TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT NOT NULL,
            department TEXT NOT NULL,
            doctor TEXT NOT NULL,
            app_date TEXT NOT NULL,
            app_time TEXT NOT NULL,
            needs_transfer INTEGER DEFAULT 0,
            notes TEXT,
            status TEXT NOT NULL DEFAULT 'Beklemede',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_code TEXT NOT NULL,
            full_name TEXT NOT NULL,
            country TEXT NOT NULL,
            treatment_plan TEXT NOT NULL,
            doctor TEXT NOT NULL,
            stage TEXT NOT NULL DEFAULT 'Ön Değerlendirme'
        );

        CREATE TABLE IF NOT EXISTS transfers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT NOT NULL,
            airport TEXT NOT NULL,
            flight_code TEXT NOT NULL,
            arrival_datetime TEXT NOT NULL,
            hotel_name TEXT NOT NULL,
            vehicle_driver TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Planlandı'
        );
        """
    )

    # Default Admin User
    cur.execute("SELECT COUNT(*) FROM users")
    if cur.fetchone()[0] == 0:
        cur.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            ("admin", hash_pw("123456")),
        )

    # Default Site Settings (Health Tourism: Oral & Dental Health)
    settings_seed = {
        "brand_name": "Selora Dental",
        "logo_url": "/static/images/logo.svg",
        "slogan": "Right Choice Turkiye",
        "domain": "www.rightchoiceturkiye.com",
        "email": "ahmetelmaci00@gmail.com",
        "phone": "+90 (544) 235 87 93",
        "address_tr": "Konyaaltı / Antalya, Türkiye",
        "address_en": "Konyaalti / Antalya, Turkiye",
        "home_video_url": "/static/videos/clinic-intro.mp4",
    }
    for k, v in settings_seed.items():
        cur.execute("INSERT OR IGNORE INTO site_settings (key, value) VALUES (?, ?)", (k, v))

    # Default Pages (TR & EN)
    cur.execute("SELECT COUNT(*) FROM pages")
    if cur.fetchone()[0] == 0:
        pages_seed = [
            (
                "home",
                "Sağlık Turizminde Ağız ve Diş Sağlığı",
                "Oral & Dental Health in Medical Tourism",
                "Türkiye'nin önde gelen uluslararası ağız ve diş sağlığı merkezi ile güvenli ve konforlu tedavi deneyimi.",
                "Safe and comfortable international dental care at Turkiye's premier oral health center.",
                "Uluslararası sağlık turizmi yetki belgeli kliniğimizde, dünyanın dört bir yanından gelen hastalarımıza dijital gülüş tasarımı, dental implantoloji ve koruyucu diş hekimliği alanlarında A sınıfı hizmet sunuyoruz. VIP havalimanı transferi, çok dilli hasta koordinatörleri ve 3D dijital teşhis altyapımızla tüm tedavi sürecinizi konforla planlıyoruz.",
                "At our internationally accredited health tourism clinic, we deliver Class-A care in digital smile architecture, dental implantology, and restorative dentistry for patients worldwide. With VIP airport transfers, multilingual coordinators, and 3D diagnostic technology, we plan your entire treatment journey seamlessly.",
            ),
            (
                "corporate",
                "Kurumsal Yapımız ve Kalite Standartlarımız",
                "Corporate Profile & Quality Standards",
                "Uluslararası Sağlık Turizmi Yetki Belgeli Ağız ve Diş Sağlığı Kuruluşu.",
                "Internationally Accredited Health Tourism Oral & Dental Care Institution.",
                "Kliniğimiz, Sağlık Bakanlığı Uluslararası Sağlık Turizmi Yetki Belgesi kapsamında hizmet veren, JCI ve ISO 9001 kalite protokollerini uygulayan tam donanımlı bir ağız ve diş sağlığı merkezidir. Amacımız yalnızca estetik ve fonksiyonel tedaviler sunmak değil, hastalarımıza İstanbul'da güvenli ve şeffaf bir sağlık yolculuğu yaşatmaktır.",
                "Our clinic operates under the Ministry of Health International Health Tourism Authorization Certificate, following JCI and ISO 9001 quality protocols. Our mission is not only to provide aesthetic and functional dental treatments, but also to deliver a transparent, safe medical journey in Istanbul.",
            ),
            (
                "services",
                "Tıbbi Birimlerimiz",
                "Medical Departments",
                "Ağız ve diş sağlığının her alanında uzmanlaşmış dijital tıbbi birimler.",
                "Specialized digital dental departments covering every field of oral healthcare.",
                "Tüm tıbbi birimlerimiz kendi alanlarında doktora ve uzmanlık derecesine sahip hekimler tarafından yönetilmektedir.",
                "All our medical departments are led by board-certified specialists and PhD-level dental surgeons.",
            ),
            (
                "doctors",
                "Doktorlarımız",
                "Our Doctors",
                "Uluslararası deneyime sahip uzman diş hekimi kadromuz.",
                "Our internationally experienced board of dental specialists.",
                "Multidisipliner konsey yaklaşımıyla her hastamız için en uygun tedavi planını birlikte oluşturuyoruz.",
                "Using a multidisciplinary board approach, our specialists collaborate on every personalized treatment plan.",
            ),
            (
                "gallery",
                "Klinik ve Vaka Galerisi",
                "Clinic & Case Gallery",
                "Modern tedavi süitlerimiz, 3D görüntüleme altyapımız ve gülüş dönüşümlerimiz.",
                "Our modern treatment suites, 3D imaging infrastructure, and smile transformations.",
                "Kliniğimizdeki steril tedavi odalarını, dijital cihazlarımızı ve hasta deneyimimizi inceleyin.",
                "Explore our sterile treatment suites, digital equipment, and patient experience.",
            ),
            (
                "articles",
                "Sağlık Rehberi ve Makaleler",
                "Dental Health Articles",
                "Uzman doktorlarımız tarafından hazırlanan güncel ağız ve diş sağlığı yazıları.",
                "Up-to-date oral and dental health articles authored by our specialists.",
                "Tedavi öncesi ve sonrası bilmeniz gereken tüm bilimsel bilgiler.",
                "Everything you need to know before and after your dental treatment.",
            ),
            (
                "contact",
                "İletişim ve Randevu",
                "Contact & Consultation",
                "Uluslararası hasta danışma ekibimizle 7/24 iletişime geçebilirsiniz.",
                "Reach our international patient coordination team 24/7.",
                "Ücretsiz ön değerlendirme ve tedavi planlaması için bize mesaj bırakın.",
                "Send us a message for a complimentary pre-evaluation and treatment plan.",
            ),
        ]
        cur.executemany(
            "INSERT INTO pages (slug, title_tr, title_en, subtitle_tr, subtitle_en, body_tr, body_en) VALUES (?, ?, ?, ?, ?, ?, ?)",
            pages_seed,
        )

    # Default Medical Departments (Services)
    cur.execute("SELECT COUNT(*) FROM services")
    if cur.fetchone()[0] == 0:
        services_seed = [
            (
                "Dental İmplantoloji Birimi",
                "Dental Implantology Department",
                "Eksik dişlerin yerine çene kemiğiyle tam biyouyumlu İsviçre ve Alman menşeli titanyum implantlar yerleştirilir. 3D CBCT tomografi rehberliğinde dikişsiz ve hızlı iyileşen cerrahi protokoller uygulanarak hastalarımızın konforlu şekilde doğal çiğneme fonksiyonuna kavuşması sağlanır.",
                "Missing teeth are replaced using Swiss and German biocompatible titanium implants. Guided by 3D CBCT tomography, flapless and rapid-recovery surgical protocols restore natural chewing function with minimal discomfort.",
                "/static/images/clinic-hero.jpg",
            ),
            (
                "Estetik Diş Hekimliği & Gülüş Tasarımı",
                "Aesthetic Dentistry & Smile Design",
                "Yüz oranlarınıza ve dudak dinamiğinize özel olarak dijital ortamda tasarlanan porselen lamina (yaprak diş) ve monolitik zirkonyum kaplamalarla doğal parlaklık kazandırılır. Tedavi öncesinde 3D mock-up ile yeni gülüşünüzü önceden deneyimleyebilirsiniz.",
                "Custom-designed porcelain veneers and monolithic zirconia crowns crafted to match your facial proportions and lip dynamics. With 3D digital mock-ups, you can preview your new smile before treatment begins.",
                "/static/images/smile-aesthetic.jpg",
            ),
            (
                "Mikroskobik Endodonti (Kanal Tedavisi)",
                "Microscopic Endodontics",
                "İleri düzey çürük ve kök enfeksiyonlarında dental mikroskop altında yüksek büyütme ile hassas kanal temizliği yapılır. Biyoseramik dolgu materyalleri sayesinde doğal dişin ağızda uzun yıllar sağlıklı şekilde korunması hedeflenir.",
                "High-magnification dental microscopy enables precise root canal disinfection in complex decay cases. Bioceramic sealing materials preserve your natural tooth structure for decades.",
                "/static/images/clinic-pov-seated.jpg",
            ),
            (
                "Dijital Ortodonti ve Şeffaf Plak",
                "Digital Orthodontics & Clear Aligners",
                "Ağız içi 3D optik tarayıcılarla alınan ölçüler üzerinden kişiye özel şeffaf plaklar üretilir. Metal tel görüntüsü olmadan, çıkarılabilir ve hijyenik plaklarla her yaş grubunda çapraşıklık tedavisi konforla tamamlanır.",
                "Custom clear aligners are fabricated from 3D intraoral optical scans. Removable, virtually invisible aligners correct malocclusion comfortably for patients of all ages without metal brackets.",
                "/static/images/smile-before.jpg",
            ),
        ]
        cur.executemany(
            "INSERT INTO services (title_tr, title_en, desc_tr, desc_en, image_url) VALUES (?, ?, ?, ?, ?)",
            services_seed,
        )

    # Default Doctors (Ekip)
    cur.execute("SELECT COUNT(*) FROM doctors")
    if cur.fetchone()[0] == 0:
        doctors_seed = [
            (
                "Dt. Elif Karahan",
                "Estetik Diş Hekimi & Gülüş Tasarımı",
                "Aesthetic Dentist & Smile Designer",
                "İstanbul Üniversitesi Diş Hekimliği Fakültesi mezunu. Porselen lamina ve 3D gülüş tasarımında 14 yıllık uluslararası hasta deneyimi.",
                "Graduate of Istanbul University Faculty of Dentistry. 14 years of international patient experience in porcelain veneers and 3D smile design.",
                "/static/images/doctor-elif.jpg",
            ),
            (
                "Uzm. Dt. Kerem Yalçın",
                "Ağız, Diş ve Çene Cerrahisi Uzmanı",
                "Oral & Maxillofacial Surgeon",
                "3D rehberli implant cerrahisi, sinüs lifting ve ileri kemik ogmentasyonu operasyonlarında 16 yıllık klinik tecrübe.",
                "16 years of clinical expertise in 3D guided implant surgery, sinus lifting, and advanced bone augmentation procedures.",
                "/static/images/doctor-kerem.jpg",
            ),
            (
                "Doç. Dr. Selin Demirtaş",
                "Endodonti & Restoratif Tedavi Uzmanı",
                "Endodontics & Restorative Specialist",
                "Dental mikroskop eşliğinde zorlu kanal tedavileri ve biyomimetik restoratif uygulamalar konusunda akademik uzman.",
                "Academic specialist in microscopic root canal therapy and biomimetic restorative dental procedures.",
                "/static/images/doctor-selin.jpg",
            ),
        ]
        cur.executemany(
            "INSERT INTO doctors (name, title_tr, title_en, bio_tr, bio_en, image_url) VALUES (?, ?, ?, ?, ?, ?)",
            doctors_seed,
        )

    # Default Gallery (At least 8 photos + 1 video)
    cur.execute("SELECT COUNT(*) FROM gallery")
    if cur.fetchone()[0] == 0:
        gallery_seed = [
            ("photo", "VIP Tedavi Süiti", "VIP Treatment Suite", "Doğal gün ışığı alan ergonomik muayene ve tedavi odamız.", "Our naturally lit ergonomic examination and treatment suite.", "/static/images/clinic-hero.jpg"),
            ("photo", "Dijital Klinik Üniti", "Digital Clinical Unit", "Hasta konforu için tasarlanmış entegre monitörlü diş üniti.", "Integrated dental unit with overhead monitor for patient comfort.", "/static/images/clinic-pov-seated.jpg"),
            ("photo", "Estetik Gülüş Tasarımı", "Aesthetic Smile Design", "Porselen lamina ve beyazlatma sonrası doğal gülüş sonucu.", "Natural smile outcome following porcelain veneers and whitening.", "/static/images/smile-aesthetic.jpg"),
            ("photo", "Tedavi Öncesi Değerlendirme", "Pre-Treatment Evaluation", "Gülüş tasarımı öncesi renk ve form analiz aşaması.", "Shade and form analysis prior to digital smile design.", "/static/images/smile-before.jpg"),
            ("photo", "Estetik Hekimlik Konsültasyonu", "Aesthetic Consultation", "Dt. Elif Karahan ile kişiye özel gülüş planlama süreci.", "Personalized smile planning session with Dr. Elif Karahan.", "/static/images/doctor-elif.jpg"),
            ("photo", "İmplant Cerrahi Ekibi", "Implant Surgical Team", "Uzm. Dt. Kerem Yalçın ile dijital implant planlaması.", "Digital implant planning led by Dr. Kerem Yalcin.", "/static/images/doctor-kerem.jpg"),
            ("photo", "Mikroskobik Endodonti", "Microscopic Endodontics", "Doç. Dr. Selin Demirtaş ile hassas kök kanal tedavisi.", "Precision root canal care with Assoc. Prof. Selin Demirtas.", "/static/images/doctor-selin.jpg"),
            ("photo", "3D CBCT Tomografi Odası", "3D CBCT Tomography Suite", "Yüksek çözünürlüklü dijital panoramik röntgen ve ağız içi tarama odamız.", "Our high-resolution digital panoramic X-ray and intraoral scanning suite.", "/static/images/cbct-room.jpg"),
            ("photo", "VIP Karşılama Salonu", "VIP Reception Lounge", "Uluslararası hastalarımız için traverten detaylı huzurlu bekleme alanı.", "Serene travertine-detailed reception lounge for international patients.", "/static/images/reception-lounge.jpg"),
            ("photo", "Multidisipliner Diş Konseyi", "Multidisciplinary Dental Board", "Sağlık turizmi hastalarımız için ortak tedavi değerlendirmesi.", "Collaborative treatment evaluation for international patients.", "/static/images/doctors-team.jpg"),
            ("video", "Klinik Tanıtım Videosu", "Clinic Introduction Video", "İstanbul'daki merkezimizin 3D dijital altyapısı ve hasta yolculuğu.", "Tour of our Istanbul center's 3D digital infrastructure and patient journey.", "/static/videos/clinic-intro.mp4"),
        ]
        cur.executemany(
            "INSERT INTO gallery (media_type, title_tr, title_en, desc_tr, desc_en, media_url) VALUES (?, ?, ?, ?, ?, ?)",
            gallery_seed,
        )

    # Default Articles (At least 2 articles with category & tags in TR and EN)
    cur.execute("SELECT COUNT(*) FROM articles")
    if cur.fetchone()[0] == 0:
        articles_seed = [
            (
                "Diş Tedavisinde Dikkat Edilmesi Gerekenler",
                "Essential Guidelines Before and After Dental Treatment",
                "Diş Tedavisi",
                "Dental Treatment",
                "implant, diş, tedavi",
                "implant, dental, treatment",
                "Diş tedavisine başlamadan önce 3D panoramik röntgen veya tomografi ile kemik yoğunluğunun ve kök yapısının detaylı incelenmesi büyük önem taşır. Özellikle implant ve porselen lamina gibi işlemlerde sistemik sağlık geçmişiniz (diyabet, kan sulandırıcı kullanımı vb.) hekiminizle mutlaka paylaşılmalıdır. Tedavi sonrasında ilk 24 saat aşırı sıcak-soğuk gıdalardan kaçınmak, önerilen antiseptik gargaraları kullanmak ve 6 aylık rutin kontrolleri aksatmamak kalıcı başarı sağlar.",
                "Before starting any dental procedure, a detailed evaluation of bone density and root anatomy using 3D panoramic imaging or CBCT is essential. For implantology and porcelain veneers, always inform your specialist about systemic conditions or medications. During the first 24 hours post-treatment, avoid extreme temperatures, follow prescribed oral hygiene protocols, and attend semi-annual check-ups for long-term success.",
            ),
            (
                "Sağlık Turizminde Dental İmplant ve Gülüş Tasarımı Süreci",
                "Dental Implants & Smile Design Process in Medical Tourism",
                "Sağlık Turizmi",
                "Medical Tourism",
                "sağlık turizmi, zirkonyum, gülüş tasarımı",
                "medical tourism, zirconia, smile design",
                "Yurt dışından İstanbul'a gelen hastalarımız için tüm tedavi süreci dijital randevu öncesi gönderilen röntgenlerle planlanır. İlk gün 3D ağız içi tarama yapılarak ölçü aşaması saniyeler içinde tamamlanır. İmplant cerrahisi veya zirkonyum/lamina uygulamaları ortalama 5 ila 7 gün içerisinde tamamlanarak hastalarımızın ülkelerine sağlıklı ve estetik bir gülüşle dönmeleri sağlanır.",
                "For international patients traveling to Istanbul, treatment planning begins prior to arrival using digital radiographs. On day one, 3D intraoral optical scanning replaces traditional impressions within seconds. Guided implant placements or zirconia/veneer restorations are typically completed within 5 to 7 days, allowing patients to return home with a healthy, confident smile.",
            ),
            (
                "Doğru Diş Fırçalama ve Diş İpi Kullanımı Rehberi",
                "Complete Guide to Brushing & Flossing Techniques",
                "Ağız Bakımı",
                "Oral Hygiene",
                "diş fırçalama, diş ipi, koruyucu bakım",
                "brushing, flossing, preventive care",
                "Diş sağlığını korumanın temeli günde en az iki kez 2 dakika boyunca Modifiye Bass Tekniği ile fırçalamaktır. Fırçayı diş eti çizgisine 45 derece açıyla yerleştirip nazik dairesel hareketler uygulamak mineyi aşındırmadan plağı temizler. Fırçanın ulaşamadığı arayüz bölgeleri için ise günde bir kez diş ipi veya arayüz fırçası kullanmak arayüz çürüklerini %80 oranında azaltır.",
                "The foundation of lifelong dental health is brushing twice daily for two minutes using the Modified Bass Technique. Angling a soft-bristled brush at 45 degrees toward the gumline removes plaque without abrading enamel. Because brushing only cleans 60% of tooth surfaces, daily flossing or interdental brushing reduces interproximal cavities by up to 80%.",
            ),
            (
                "Diş Teli mi Şeffaf Plak mı? Ortodontik Tedavi Seçimi",
                "Braces vs. Clear Aligners: Choosing the Right Orthodontic Path",
                "Ortodonti",
                "Orthodontics",
                "diş teli, şeffaf plak, ortodonti",
                "braces, clear aligners, orthodontics",
                "Çapraşık dişlerin hizalanmasında hem klasik metal/porselen diş telleri hem de çıkarılabilir şeffaf plaklar yüksek başarı sunar. İleri düzey çene kapanış bozukluklarında sabit braket sistemleri hızlı sonuç verirken; estetik kaygısı olan yetişkin hastalarda 3D dijital tarama ile üretilen görünmez şeffaf plaklar yemek ve temizlik sırasında çıkarılabilme konforu sağlar.",
                "Both traditional metal/ceramic braces and removable clear aligners achieve predictable dental alignment. Fixed bracket systems excel in complex bite corrections, while 3D-printed clear aligners offer adults an invisible, removable option that simplifies eating and daily oral hygiene.",
            ),
            (
                "Diş Eti Kanaması Neden Olur ve Nasıl Önlenir?",
                "Why Do Gums Bleed and How Can It Be Prevented?",
                "Periodontoloji",
                "Periodontology",
                "diş eti, diş taşı, küretaj",
                "gums, tartar, curettage",
                "Fırçalama veya sert gıda ısırma sırasında görülen diş eti kanaması sağlıklı değildir; genellikle diş taşı birikimine bağlı gingivitis (diş eti iltihabı) belirtisidir. 6 ayda bir yapılan profesyonel ultrasonik diş taşı temizliği ve Airflow bakımı ile iltihap erken evrede durdurulabilir. İlerlemiş vakalarda lazer destekli küretaj işlemi ile diş eti cepleri sağlığına kavuşturulur.",
                "Bleeding while brushing or eating is never normal—it is typically an early sign of gingivitis caused by tartar buildup along the gumline. Semi-annual ultrasonic scaling and Airflow polishing halt inflammation early, while advanced cases benefit from laser-assisted periodontal curettage.",
            ),
        ]
        cur.executemany(
            "INSERT INTO articles (title_tr, title_en, category_tr, category_en, tags_tr, tags_en, content_tr, content_en) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            articles_seed,
        )

    # Default Appointments, Patients & VIP Transfers (Health Tourism)
    cur.execute("SELECT COUNT(*) FROM appointments")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO appointments (patient_name, country, phone, email, department, doctor, app_date, app_time, needs_transfer, notes, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                ("Sarah Jenkins", "United Kingdom", "+44 7700 900412", "sarah.j@example.co.uk", "Estetik Diş Hekimliği & Gülüş Tasarımı", "Dt. Elif Karahan", "2026-12-30", "10:30", 1, "Üst çene 8 porselen lamina ön görüşme.", "Onaylandı"),
                ("Lukas Weber", "Germany", "+49 170 5552310", "lukas.weber@example.de", "Dental İmplantoloji Birimi", "Uzm. Dt. Kerem Yalçın", "2026-12-31", "14:00", 1, "2 adet implant + zirkonyum kuron planı.", "Beklemede"),
                ("Amira Al-Mansoor", "UAE", "+971 50 442 8819", "amira.m@example.ae", "Mikroskobik Endodonti (Kanal Tedavisi)", "Doç. Dr. Selin Demirtaş", "2027-01-02", "11:30", 0, "Sağ alt azı dişi ağrı kontrolü.", "Tedavide"),
            ],
        )

    cur.execute("SELECT COUNT(*) FROM patients")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO patients (patient_code, full_name, country, treatment_plan, doctor, stage) VALUES (?, ?, ?, ?, ?, ?)",
            [
                ("RCT-2026-104", "Sarah Jenkins", "United Kingdom", "Üst 8 Porselen Lamina + Lazer Beyazlatma", "Dt. Elif Karahan", "İstanbul'da Tedavide"),
                ("RCT-2026-105", "Lukas Weber", "Germany", "2x Dental İmplant (Straumann) + Sinüs Lifting", "Uzm. Dt. Kerem Yalçın", "Ön Değerlendirme"),
                ("RCT-2026-106", "Amira Al-Mansoor", "UAE", "Mikroskobik Kanal Tedavisi + Zirkonyum", "Doç. Dr. Selin Demirtaş", "Taburcu / Takip"),
            ],
        )

    cur.execute("SELECT COUNT(*) FROM transfers")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO transfers (patient_name, airport, flight_code, arrival_datetime, hotel_name, vehicle_driver, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                ("Sarah Jenkins", "IST - İstanbul Havalimanı", "BA 676", "2026-12-29 16:40", "The Stay Nişantaşı", "Mercedes Vito VIP • Murat K.", "Karşılandı"),
                ("Lukas Weber", "IST - İstanbul Havalimanı", "LH 1300", "2026-12-30 19:15", "Vali Konağı Residence", "Mercedes Sprinter • Hakan Y.", "Planlandı"),
                ("Amira Al-Mansoor", "SAW - Sabiha Gökçen", "EK 121", "2026-12-27 13:20", "St. Regis İstanbul", "Mercedes Vito VIP • Murat K.", "Kliniğe Getirildi"),
            ],
        )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully at", DB_PATH)
