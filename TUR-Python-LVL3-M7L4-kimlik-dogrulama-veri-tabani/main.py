import truststore
truststore.inject_into_ssl()
import discord
from discord.ext import commands
from discord import app_commands
import sqlite3
import json
import os
from dotenv import load_dotenv

load_dotenv()
SUNUCU_ID = 1478100542361309234
TOKEN = os.getenv("DISCORD_TOKEN")
DB_NAME = "findora.db"

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)



def init_database():
    with sqlite3.connect(DB_NAME) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS profiles (
                user_id INTEGER PRIMARY KEY,
                answers TEXT NOT NULL,
                recommendations TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS skill_progress (
                user_id INTEGER NOT NULL,
                career_name TEXT NOT NULL,
                completed TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                PRIMARY KEY (user_id, career_name)
            )
        """)


def save_profile(user_id, answers, recommendations):
    with sqlite3.connect(DB_NAME) as db:
        db.execute("""
            INSERT OR REPLACE INTO profiles
            (user_id, answers, recommendations, updated_at)
            VALUES (?, ?, ?, datetime('now'))
        """, (
            user_id,
            json.dumps(answers, ensure_ascii=False),
            json.dumps(recommendations, ensure_ascii=False)
        ))


def get_profile(user_id):
    with sqlite3.connect(DB_NAME) as db:
        return db.execute("""
            SELECT answers, recommendations, updated_at
            FROM profiles WHERE user_id = ?
        """, (user_id,)).fetchone()
    
def get_skill_progress(user_id, career_name):
    with sqlite3.connect(DB_NAME) as db:
        result = db.execute("""
            SELECT completed FROM skill_progress
            WHERE user_id = ? AND career_name = ?
        """, (user_id, career_name)).fetchone()

    return json.loads(result[0]) if result else []


def save_skill_progress(user_id, career_name, completed):
    with sqlite3.connect(DB_NAME) as db:
        db.execute("""
            INSERT OR REPLACE INTO skill_progress
            (user_id, career_name, completed, updated_at)
            VALUES (?, ?, ?, datetime('now'))
        """, (
            user_id,
            career_name,
            json.dumps(completed, ensure_ascii=False)
        ))




CAREERS = {
    "Yazılım Geliştirici": {
        "description": "Bilgisayar programları, uygulamalar ve web siteleri geliştirir.",
        "education": "Bilgisayar Mühendisliği, Yazılım Mühendisliği veya ilgili alanlar.",
        "work": "Teknoloji şirketleri, yazılım ekipleri veya bağımsız çalışma.",
        "tags": {
            "0": ["teknoloji", "bilim"],
            "1": ["mantik", "analiz"],
            "2": ["bagimsiz", "ekip", "ofis"],
            "3": ["matematik", "fen"],
            "4": ["icat", "kesif"]
        }
    },
    "Doktor": {
        "description": "İnsanların sağlık sorunlarını inceler, teşhis ve tedavi süreçlerinde görev alır.",
        "education": "Tıp Fakültesi ve ardından uzmanlık eğitimi.",
        "work": "Hastaneler, klinikler ve sağlık kuruluşları.",
        "tags": {
            "0": ["saglik", "insan"],
            "1": ["analiz", "empati"],
            "2": ["ekip", "saha"],
            "3": ["fen"],
            "4": ["yardim"]
        }
    },
    "Grafik Tasarımcı": {
        "description": "Markalar, reklamlar ve dijital içerikler için görsel tasarımlar hazırlar.",
        "education": "Grafik Tasarımı, Görsel İletişim Tasarımı veya ilgili alanlar.",
        "work": "Reklam ajansları, tasarım stüdyoları veya serbest çalışma.",
        "tags": {
            "0": ["sanat"],
            "1": ["yaraticilik"],
            "2": ["bagimsiz", "ofis", "esnek"],
            "3": ["sanat"],
            "4": ["tasarim"]
        }
    },
    "Psikolog": {
        "description": "İnsan davranışlarını ve duygularını anlamaya, psikolojik destek sunmaya odaklanır.",
        "education": "Psikoloji lisans eğitimi ve çalışma alanına göre ek eğitimler.",
        "work": "Hastaneler, danışmanlık merkezleri, okullar ve araştırma kurumları.",
        "tags": {
            "0": ["insan", "saglik"],
            "1": ["empati", "iletisim"],
            "2": ["ofis", "ekip"],
            "3": ["sosyal"],
            "4": ["yardim"]
        }
    },
    "Bilim İnsanı": {
        "description": "Doğayı, evreni veya toplumu anlamak için araştırmalar ve deneyler yapar.",
        "education": "İlgili bilim alanında üniversite ve çoğu zaman lisansüstü eğitim.",
        "work": "Üniversiteler, laboratuvarlar ve araştırma merkezleri.",
        "tags": {
            "0": ["bilim"],
            "1": ["analiz", "mantik"],
            "2": ["bagimsiz", "ekip"],
            "3": ["fen", "matematik"],
            "4": ["kesif", "icat"]
        }
    },
    "İşletme Yöneticisi": {
        "description": "Bir işletmenin ekiplerini, hedeflerini, kaynaklarını ve süreçlerini yönetir.",
        "education": "İşletme, Ekonomi, Yönetim veya ilgili alanlar.",
        "work": "Şirketler, kurumlar ve girişimler.",
        "tags": {
            "0": ["isletme", "insan"],
            "1": ["organizasyon", "iletisim"],
            "2": ["ekip", "ofis"],
            "3": ["sosyal", "matematik"],
            "4": ["yonetim"]
        }
    },
    "Mimar": {
        "description": "Binaların ve yaşam alanlarının işlevsel, güvenli ve estetik tasarımlarını yapar.",
        "education": "Mimarlık lisans eğitimi.",
        "work": "Mimarlık ofisleri, inşaat şirketleri ve proje ekipleri.",
        "tags": {
            "0": ["sanat", "bilim"],
            "1": ["yaraticilik", "analiz"],
            "2": ["ofis", "saha", "ekip"],
            "3": ["matematik", "sanat"],
            "4": ["tasarim"]
        }
    },
    "Elektrik-Elektronik Mühendisi": {
        "description": "Elektrik sistemleri, elektronik devreler ve teknolojik cihazlar üzerinde çalışır.",
        "education": "Elektrik-Elektronik Mühendisliği.",
        "work": "Teknoloji, enerji, savunma ve üretim sektörleri.",
        "tags": {
            "0": ["teknoloji", "bilim"],
            "1": ["mantik", "analiz"],
            "2": ["ekip", "ofis", "saha"],
            "3": ["matematik", "fen"],
            "4": ["icat"]
        }
    },
    "Veteriner Hekim": {
        "description": "Hayvanların sağlığını korur, hastalıklarını teşhis ve tedavi eder.",
        "education": "Veteriner Fakültesi.",
        "work": "Veteriner klinikleri, hayvan hastaneleri ve çiftlikler.",
        "tags": {
            "0": ["saglik", "insan"],
            "1": ["empati", "analiz"],
            "2": ["saha", "ekip"],
            "3": ["fen"],
            "4": ["yardim"]
        }
    },
    "Oyun Geliştirici": {
        "description": "Bilgisayar, konsol ve mobil oyunların yazılımını ve sistemlerini geliştirir.",
        "education": "Bilgisayar, Yazılım veya Oyun Geliştirme alanları.",
        "work": "Oyun stüdyoları veya bağımsız ekipler.",
        "tags": {
            "0": ["teknoloji", "sanat"],
            "1": ["mantik", "yaraticilik"],
            "2": ["bagimsiz", "ekip"],
            "3": ["matematik", "sanat"],
            "4": ["icat", "tasarim"]
        }
    },
    "Avukat": {
        "description": "Hukuki konularda danışmanlık yapar ve müvekkillerini temsil eder.",
        "education": "Hukuk Fakültesi ve gerekli mesleki süreçler.",
        "work": "Hukuk büroları, şirketler ve kamu kurumları.",
        "tags": {
            "0": ["insan", "isletme"],
            "1": ["analiz", "mantik", "iletisim"],
            "2": ["ofis", "ekip"],
            "3": ["sosyal"],
            "4": ["yardim"]
        }
    },
    "Pilot": {
        "description": "Uçakları kullanır ve uçuş güvenliğini sağlar.",
        "education": "Pilotaj eğitimi ve gerekli uçuş lisansları.",
        "work": "Hava yolu şirketleri ve havacılık kuruluşları.",
        "tags": {
            "0": ["teknoloji", "bilim"],
            "1": ["analiz", "mantik"],
            "2": ["ekip", "saha"],
            "3": ["matematik", "fen"],
            "4": ["kesif"]
        }
    },
    "Gazeteci": {
        "description": "Haber araştırır, doğrular ve kamuoyuna aktarır.",
        "education": "Gazetecilik veya iletişim alanları.",
        "work": "Gazeteler, televizyonlar ve dijital medya.",
        "tags": {
            "0": ["insan", "isletme"],
            "1": ["analiz", "iletisim"],
            "2": ["saha", "ekip"],
            "3": ["sosyal", "dil"],
            "4": ["kesif"]
        }
    },
    "Makine Mühendisi": {
        "description": "Makineler ve mekanik sistemler tasarlar ve geliştirir.",
        "education": "Makine Mühendisliği.",
        "work": "Fabrikalar, otomotiv ve teknoloji şirketleri.",
        "tags": {
            "0": ["teknoloji", "bilim"],
            "1": ["mantik", "analiz"],
            "2": ["ofis", "saha"],
            "3": ["matematik", "fen"],
            "4": ["icat"]
        }
    },
    "İç Mimar": {
        "description": "İç mekânların kullanışlı ve estetik tasarımlarını yapar.",
        "education": "İç Mimarlık eğitimi.",
        "work": "Tasarım ofisleri ve mimarlık şirketleri.",
        "tags": {
            "0": ["sanat"],
            "1": ["yaraticilik"],
            "2": ["ofis", "ekip"],
            "3": ["sanat"],
            "4": ["tasarim"]
        }
    },
    "Diş Hekimi": {
        "description": "Ağız ve diş sağlığını korur ve tedavi eder.",
        "education": "Diş Hekimliği Fakültesi.",
        "work": "Diş klinikleri ve hastaneler.",
        "tags": {
            "0": ["saglik", "insan"],
            "1": ["analiz", "empati"],
            "2": ["ofis", "ekip"],
            "3": ["fen"],
            "4": ["yardim"]
        }
    },
    "Hemşire": {
        "description": "Hastaların bakım ve tedavi süreçlerinde görev alır.",
        "education": "Hemşirelik lisans eğitimi.",
        "work": "Hastaneler, klinikler ve sağlık merkezleri.",
        "tags": {
            "0": ["saglik", "insan"],
            "1": ["empati", "iletisim"],
            "2": ["ekip", "saha"],
            "3": ["fen"],
            "4": ["yardim"]
        }
    },
    "Öğretmen": {
        "description": "Öğrencilere bilgi ve beceri kazandırır.",
        "education": "İlgili öğretmenlik lisans programı.",
        "work": "Okullar ve eğitim kurumları.",
        "tags": {
            "0": ["insan"],
            "1": ["iletisim", "empati"],
            "2": ["ekip"],
            "3": ["sosyal", "fen", "matematik"],
            "4": ["yardim"]
        }
    },
    "Veri Bilimci": {
        "description": "Verileri analiz ederek anlamlı sonuçlar çıkarır.",
        "education": "Veri Bilimi, İstatistik, Matematik veya Bilgisayar alanları.",
        "work": "Teknoloji şirketleri, bankalar ve araştırma kurumları.",
        "tags": {
            "0": ["teknoloji", "bilim"],
            "1": ["analiz", "mantik"],
            "2": ["ofis", "bagimsiz"],
            "3": ["matematik"],
            "4": ["kesif"]
        }
    },
    "Siber Güvenlik Uzmanı": {
        "description": "Bilgisayar sistemlerini ve ağları dijital tehditlere karşı korur.",
        "education": "Bilgisayar, Yazılım veya Siber Güvenlik alanları.",
        "work": "Teknoloji şirketleri, bankalar ve güvenlik ekipleri.",
        "tags": {
            "0": ["teknoloji"],
            "1": ["mantik", "analiz"],
            "2": ["bagimsiz", "ekip"],
            "3": ["matematik", "fen"],
            "4": ["icat"]
        }
    },
    "Endüstriyel Tasarımcı": {
        "description": "Günlük hayatta kullanılan ürünlerin tasarımını yapar.",
        "education": "Endüstriyel Tasarım eğitimi.",
        "work": "Tasarım stüdyoları ve üretim şirketleri.",
        "tags": {
            "0": ["sanat", "teknoloji"],
            "1": ["yaraticilik"],
            "2": ["ofis", "ekip"],
            "3": ["sanat", "matematik"],
            "4": ["tasarim"]
        }
    },
    "Astronom": {
        "description": "Gezegenleri, yıldızları ve evreni araştırır.",
        "education": "Astronomi ve Uzay Bilimleri veya Fizik.",
        "work": "Üniversiteler, gözlemevleri ve araştırma merkezleri.",
        "tags": {
            "0": ["bilim"],
            "1": ["analiz", "mantik"],
            "2": ["bagimsiz", "ekip"],
            "3": ["matematik", "fen"],
            "4": ["kesif"]
        }
    },
    "İçerik Üreticisi": {
        "description": "İnternet platformları için video ve dijital içerikler üretir.",
        "education": "İletişim, medya veya ilgili alanlar.",
        "work": "Dijital platformlar, medya şirketleri veya bağımsız çalışma.",
        "tags": {
            "0": ["sanat", "teknoloji"],
            "1": ["yaraticilik"],
            "2": ["bagimsiz", "esnek"],
            "3": ["sanat", "dil"],
            "4": ["tasarim"]
        }
    },
    "Robotik Mühendisi": {
        "description": "Robotlar ve otomatik sistemler geliştirir.",
        "education": "Mekatronik, Robotik veya ilgili mühendislik alanları.",
        "work": "Teknoloji şirketleri, fabrikalar ve araştırma merkezleri.",
        "tags": {
            "0": ["teknoloji", "bilim"],
            "1": ["mantik", "analiz"],
            "2": ["ekip"],
            "3": ["matematik", "fen"],
            "4": ["icat"]
        }
    },
    "Oyun Tasarımcısı": {
        "description": "Oyunların hikâyesini, kurallarını ve oynanış sistemlerini tasarlar.",
        "education": "Oyun Tasarımı, Dijital Oyun Tasarımı veya ilgili alanlar.",
        "work": "Oyun stüdyoları ve bağımsız oyun ekipleri.",
        "tags": {
            "0": ["teknoloji", "sanat"],
            "1": ["yaraticilik", "mantik"],
            "2": ["ekip", "bagimsiz"],
            "3": ["matematik", "sanat"],
            "4": ["tasarim", "icat"]
        }
    }
}

# Meslek maaşları ve kariyer adımları (Türkiye, 2026; yaklaşık aylık tutarlar)
CAREER_DETAILS = {'Yazılım Geliştirici': {'salary': [('Yeni başlayan (0-1 yıl)', '65.500 TL'), ('Orta seviye', '102.500 TL'), ('Uzman', '172.500 TL')], 'tasks': ['Web sitesi, mobil uygulama veya yazılım geliştirir.', 'Kodları test eder, hataları bulup düzeltir.', 'Ekiplerle teknik çözümler tasarlar.'], 'skills': ['Python, JavaScript veya başka bir programlama dili öğren.', 'Algoritma ve problem çözme pratiği yap.', 'Git/GitHub ile küçük projeler yayınla.'], 'source': 'Personel.com 2026 yazılım maaş araştırması'}, 'Doktor': {'salary': [('Alt seviye', '87.300 TL'), ('Ortalama', '128.700 TL'), ('Üst seviye', '220.100 TL')], 'tasks': ['Hastaları muayene eder ve sağlık durumlarını değerlendirir.', 'Tanı ve tedavi süreçlerini yürütür.', 'Hasta kayıtlarını ve takiplerini düzenler.'], 'skills': ['Fen bilimleri ve biyoloji temelini güçlendir.', 'İletişim, dikkat ve ekip çalışması becerilerini geliştir.', 'Tıp fakültesi ve sonrasında uzmanlık eğitimi gerekir.'], 'source': 'Eleman.net 2026 doktor maaş verileri'}, 'Grafik Tasarımcı': {'salary': [('Yeni başlayan (0-1 yıl)', '39.200 TL'), ('Orta seviye (4-6 yıl)', '55.000 TL'), ('Deneyimli (15+ yıl)', '74.200 TL')], 'tasks': ['Marka, reklam ve sosyal medya görselleri tasarlar.', 'Renk, yazı tipi ve görsel düzen seçer.', 'Müşteri veya ekip geri bildirimlerine göre tasarımları geliştirir.'], 'skills': ['Tasarım ilkeleri ve tipografi öğren.', 'Görsel tasarım araçlarıyla pratik yap.', 'Özgün işlerden oluşan bir portfolyo hazırla.'], 'source': 'Kariyer.net 2026 Grafik Tasarımcı maaş verileri'}, 'Psikolog': {'salary': [('Yeni başlayan (0-1 yıl)', '40.400 TL'), ('Orta seviye (4-6 yıl)', '55.100 TL'), ('Deneyimli (15+ yıl)', '70.300 TL')], 'tasks': ['İnsan davranışları ve duyguları üzerine değerlendirme yapar.', 'Uygun bilimsel yöntemlerle danışanlara destek verir.', 'Görüşme ve değerlendirme kayıtlarını tutar.'], 'skills': ['Psikoloji ve araştırma yöntemlerini öğren.', 'Etkin dinleme ve iletişim becerilerini geliştir.', 'Psikoloji lisans eğitimi ve çalışma alanına uygun ek eğitimler al.'], 'source': 'Kariyer.net 2026 Psikolog maaş verileri'}, 'Bilim İnsanı': {'salary': [('Araştırma görevlisi', '94.329 TL'), ('Doktor öğretim üyesi', '102.468 TL'), ('Profesör', '116.196-125.093 TL')], 'tasks': ['Bilimsel sorular belirler ve araştırma tasarlar.', 'Deney, gözlem veya veri analizi yapar.', 'Bulguları rapor, makale ve sunumlarla paylaşır.'], 'skills': ['İlgilendiğin bilim alanında güçlü temel oluştur.', 'İstatistik, araştırma yöntemleri ve akademik yazım öğren.', 'Üniversite eğitimi ve çoğunlukla lisansüstü eğitim gerekir.'], 'source': '2026 Temmuz-Aralık akademik personel net görev aylığı örnekleri'}, 'İşletme Yöneticisi': {'salary': [('Yeni başlayan (0-1 yıl)', '56.900 TL'), ('Orta seviye (4-6 yıl)', '72.000 TL'), ('Deneyimli (15+ yıl)', '112.900 TL')], 'tasks': ['İşletmenin hedeflerini ve günlük işleyişini planlar.', 'Bütçe, ekip ve kaynakları koordine eder.', 'Sonuçları takip eder ve kararlar alır.'], 'skills': ['İşletme, ekonomi ve temel finans öğren.', 'İletişim, liderlik ve organizasyon becerilerini geliştir.', 'Takım projeleri ve stajlarla deneyim kazan.'], 'source': 'Kariyer.net 2026 İşletme Yöneticisi maaş verileri'}, 'Mimar': {'salary': [('Yeni başlayan (0-1 yıl)', '49.600 TL'), ('Orta seviye (4-6 yıl)', '83.400 TL'), ('Deneyimli (15+ yıl)', '134.300 TL')], 'tasks': ['Bina ve yaşam alanlarının tasarımlarını hazırlar.', 'Plan, kesit ve üç boyutlu modeller oluşturur.', 'Projelerin teknik gerekliliklerini ekiplerle koordine eder.'], 'skills': ['Matematik, geometri ve tasarım becerilerini geliştir.', 'Teknik çizim ve 3D modelleme araçlarını öğren.', 'Mimarlık eğitimi ve proje portfolyosu oluştur.'], 'source': 'Kariyer.net 2026 Mimar maaş verileri'}, 'Elektrik-Elektronik Mühendisi': {'salary': [('Yeni başlayan (0-1 yıl)', '53.500 TL'), ('Orta seviye (4-6 yıl)', '84.100 TL'), ('Deneyimli (15+ yıl)', '117.600 TL')], 'tasks': ['Elektrik ve elektronik sistemleri tasarlar.', 'Devre, kontrol ve enerji sistemlerini test eder.', 'Teknik sorunları analiz edip çözümler geliştirir.'], 'skills': ['Matematik, fizik ve devre temellerini öğren.', 'Programlama ve devre simülasyonu pratiği yap.', 'Elektrik-Elektronik Mühendisliği eğitimi al.'], 'source': 'Kariyer.net 2026 Elektrik-Elektronik Mühendisi maaş verileri'}, 'Veteriner Hekim': {'salary': [('Yeni başlayan (0-1 yıl)', '73.800 TL'), ('Orta seviye (4-6 yıl)', '76.300 TL'), ('Deneyimli (15+ yıl)', '106.500 TL')], 'tasks': ['Hayvanları muayene eder ve sağlıklarını takip eder.', 'Hastalıkların tanı ve tedavi süreçlerinde görev alır.', 'Koruyucu sağlık ve bakım konusunda bilgilendirme yapar.'], 'skills': ['Biyoloji ve kimya temelini güçlendir.', 'Hayvanlarla güvenli ve dikkatli iletişim kurmayı öğren.', 'Veteriner fakültesi eğitimi gerekir.'], 'source': 'Kariyer.net 2026 Veteriner Hekim maaş verileri'}, 'Oyun Geliştirici': {'salary': [('Yeni başlayan (0-1 yıl)', '34.400 TL'), ('Orta seviye (1-3 yıl)', '58.200 TL'), ('Deneyimli (7-9 yıl)', '76.000 TL')], 'tasks': ['Bilgisayar, konsol veya mobil oyunlar geliştirir.', 'Oyun mekaniği, kontroller ve arayüzler kodlar.', 'Hataları test eder ve oyun deneyimini iyileştirir.'], 'skills': ['Python, C# veya C++ öğren.', 'Bir oyun motoruyla küçük oyunlar geliştir.', 'Matematik, algoritma ve ekip çalışması pratiği yap.'], 'source': 'Kariyer.net 2026 Oyun Geliştirici maaş verileri'}}
CAREER_DETAILS.update({
    "Avukat": {
        "salary": [
            ("Yeni başlayan", "45.000–65.000 TL"),
            ("Orta seviye", "65.000–110.000 TL"),
            ("Deneyimli", "110.000–200.000 TL+")
        ],
        "tasks": [
            "Müvekkillerine hukuki danışmanlık verir.",
            "Dava ve sözleşmeler üzerinde çalışır.",
            "Mahkemelerde müvekkillerini temsil eder."
        ],
        "skills": [
            "Hukuk ve mevzuat bilgisi edin.",
            "Araştırma ve etkili yazma becerilerini geliştir.",
            "Hitabet ve mantıklı düşünme pratiği yap."
        ]
    },
    "Pilot": {
        "salary": [
            ("Yeni başlayan", "100.000–180.000 TL"),
            ("Orta seviye", "180.000–300.000 TL"),
            ("Deneyimli", "300.000 TL+")
        ],
        "tasks": [
            "Uçuş öncesi planlama yapar.",
            "Uçağın güvenli şekilde kullanılmasını sağlar.",
            "Uçuş ekibiyle koordineli çalışır."
        ],
        "skills": [
            "İngilizce öğren.",
            "Matematik ve fizik temelini geliştir.",
            "Gerekli pilotluk eğitimlerini tamamla."
        ]
    },
    "Gazeteci": {
        "salary": [
            ("Yeni başlayan", "35.000–50.000 TL"),
            ("Orta seviye", "50.000–75.000 TL"),
            ("Deneyimli", "75.000–120.000 TL")
        ],
        "tasks": [
            "Haber araştırır ve doğrular.",
            "Röportajlar gerçekleştirir.",
            "Haber ve içerik hazırlar."
        ],
        "skills": [
            "Türkçe ve yazım becerilerini geliştir.",
            "Araştırma ve iletişim pratiği yap.",
            "Medya ve dijital yayıncılığı takip et."
        ]
    },
    "Makine Mühendisi": {
        "salary": [
            ("Yeni başlayan", "45.000–65.000 TL"),
            ("Orta seviye", "65.000–100.000 TL"),
            ("Deneyimli", "100.000–160.000 TL")
        ],
        "tasks": [
            "Makine ve üretim sistemleri tasarlar.",
            "Teknik çizimler ve hesaplamalar yapar.",
            "Üretim süreçlerini geliştirir."
        ],
        "skills": [
            "Matematik ve fizik öğren.",
            "CAD ve 3D tasarım araçlarını keşfet.",
            "Problem çözme becerini geliştir."
        ]
    },
    "İç Mimar": {
        "salary": [
            ("Yeni başlayan", "40.000–55.000 TL"),
            ("Orta seviye", "55.000–85.000 TL"),
            ("Deneyimli", "85.000–130.000 TL")
        ],
        "tasks": [
            "İç mekân tasarımları hazırlar.",
            "Mobilya, ışık ve renk seçimleri yapar.",
            "Mekânların kullanımını planlar."
        ],
        "skills": [
            "Çizim ve tasarım pratiği yap.",
            "3D modelleme araçlarını öğren.",
            "Yaratıcılığını geliştir."
        ]
    },
    "Diş Hekimi": {
        "salary": [
            ("Yeni başlayan", "70.000–100.000 TL"),
            ("Orta seviye", "100.000–160.000 TL"),
            ("Deneyimli", "160.000–250.000 TL+")
        ],
        "tasks": [
            "Ağız ve diş sağlığını değerlendirir.",
            "Diş tedavileri uygular.",
            "Hastalara ağız bakımı hakkında bilgi verir."
        ],
        "skills": [
            "Biyoloji ve kimya temelini güçlendir.",
            "Dikkat ve el becerilerini geliştir.",
            "Diş hekimliği eğitimi al."
        ]
    },
    "Hemşire": {
        "salary": [
            ("Yeni başlayan", "50.000–65.000 TL"),
            ("Orta seviye", "65.000–85.000 TL"),
            ("Deneyimli", "85.000–110.000 TL")
        ],
        "tasks": [
            "Hastaların bakımını takip eder.",
            "Sağlık ekibiyle birlikte çalışır.",
            "Tedavi süreçlerine destek verir."
        ],
        "skills": [
            "Biyoloji öğren.",
            "İletişim ve ekip çalışmasını geliştir.",
            "Hemşirelik eğitimi al."
        ]
    },
    "Öğretmen": {
        "salary": [
            ("Yeni başlayan", "55.000–70.000 TL"),
            ("Orta seviye", "65.000–85.000 TL"),
            ("Deneyimli", "75.000–100.000 TL+")
        ],
        "tasks": [
            "Ders planları hazırlar.",
            "Öğrencilere konu anlatır.",
            "Öğrencilerin gelişimini takip eder."
        ],
        "skills": [
            "Alan bilgisini güçlendir.",
            "Anlatım ve iletişim becerilerini geliştir.",
            "Eğitim bilimlerini öğren."
        ]
    },
    "Veri Bilimci": {
        "salary": [
            ("Yeni başlayan", "55.000–80.000 TL"),
            ("Orta seviye", "80.000–130.000 TL"),
            ("Deneyimli", "130.000–200.000 TL+")
        ],
        "tasks": [
            "Verileri analiz eder.",
            "İstatistiksel modeller oluşturur.",
            "Verilerden anlamlı sonuçlar çıkarır."
        ],
        "skills": [
            "Python ve SQL öğren.",
            "İstatistik ve matematik çalış.",
            "Veri analizi projeleri geliştir."
        ]
    },
    "Siber Güvenlik Uzmanı": {
        "salary": [
            ("Yeni başlayan", "45.000–65.000 TL"),
            ("Orta seviye", "65.000–100.000 TL"),
            ("Deneyimli", "100.000–150.000 TL+")
        ],
        "tasks": [
            "Bilgisayar sistemlerinin güvenliğini takip eder.",
            "Güvenlik açıklarını analiz eder.",
            "Kuruluşların verilerini korumaya yardımcı olur."
        ],
        "skills": [
            "Ağ ve işletim sistemi temellerini öğren.",
            "Programlama ve güvenlik bilgisi edin.",
            "Yasal ve güvenli laboratuvarlarda pratik yap."
        ]
    },
    "Endüstriyel Tasarımcı": {
        "salary": [
            ("Yeni başlayan", "40.000–55.000 TL"),
            ("Orta seviye", "55.000–85.000 TL"),
            ("Deneyimli", "85.000–130.000 TL")
        ],
        "tasks": [
            "Ürünlerin tasarımlarını oluşturur.",
            "Kullanıcı ihtiyaçlarını araştırır.",
            "Ürün prototipleri geliştirir."
        ],
        "skills": [
            "Çizim ve 3D modelleme öğren.",
            "Tasarım programlarını keşfet.",
            "Portfolyo hazırla."
        ]
    },
    "Astronom": {
        "salary": [
            ("Yeni başlayan", "50.000–70.000 TL"),
            ("Orta seviye", "70.000–100.000 TL"),
            ("Deneyimli", "100.000–140.000 TL")
        ],
        "tasks": [
            "Gök cisimlerini araştırır.",
            "Teleskop ve gözlem verilerini inceler.",
            "Bilimsel araştırmalar yürütür."
        ],
        "skills": [
            "Matematik ve fizik öğren.",
            "Programlama ve veri analizi geliştir.",
            "Astronomi veya ilgili bilim alanlarında eğitim al."
        ]
    },
    "İçerik Üreticisi": {
        "salary": [
            ("Yeni başlayan", "Değişken"),
            ("Orta seviye", "Değişken"),
            ("Deneyimli", "Değişken")
        ],
        "tasks": [
            "Video, görsel veya yazılı içerik üretir.",
            "İçerik takvimi oluşturur.",
            "İzleyici geri bildirimlerini değerlendirir."
        ],
        "skills": [
            "Video düzenleme öğren.",
            "Hikâye anlatımı ve iletişim geliştir.",
            "Özgün bir içerik portfolyosu oluştur."
        ]
    },
    "Robotik Mühendisi": {
        "salary": [
            ("Yeni başlayan", "50.000–70.000 TL"),
            ("Orta seviye", "70.000–110.000 TL"),
            ("Deneyimli", "110.000–170.000 TL")
        ],
        "tasks": [
            "Robotik sistemler tasarlar.",
            "Sensör ve kontrol sistemleri geliştirir.",
            "Robotların yazılımını ve donanımını test eder."
        ],
        "skills": [
            "Python ve C++ öğren.",
            "Elektronik ve matematik çalış.",
            "Robotik projeler geliştir."
        ]
    },
    "Oyun Tasarımcısı": {
        "salary": [
            ("Yeni başlayan", "40.000–55.000 TL"),
            ("Orta seviye", "55.000–85.000 TL"),
            ("Deneyimli", "85.000–130.000 TL")
        ],
        "tasks": [
            "Oyun fikirleri ve mekanikleri tasarlar.",
            "Seviye ve görev sistemleri oluşturur.",
            "Oyunları test ederek iyileştirir."
        ],
        "skills": [
            "Oyun tasarımının temellerini öğren.",
            "Unity veya Unreal Engine keşfet.",
            "Küçük oyun prototipleri hazırla."
        ]
    }
})
QUESTIONS = [
    {
        "title": "En çok hangi alan ilgini çekiyor?",
        "options": [
            ("Teknoloji", "teknoloji"),
            ("Sağlık", "saglik"),
            ("Sanat ve tasarım", "sanat"),
            ("Bilim", "bilim"),
            ("İşletme", "isletme"),
            ("İnsanlarla iletişim", "insan")
        ]
    },
    {
        "title": "Kendinde en güçlü gördüğün özellik hangisi?",
        "options": [
            ("Mantıklı düşünme", "mantik"),
            ("İletişim", "iletisim"),
            ("Yaratıcılık", "yaraticilik"),
            ("Analiz yapma", "analiz"),
            ("Empati", "empati"),
            ("Organizasyon", "organizasyon")
        ]
    },
    {
        "title": "Hangi çalışma ortamı sana daha uygun?",
        "options": [
            ("Takım çalışması", "ekip"),
            ("Bağımsız çalışma", "bagimsiz"),
            ("Sahada çalışma", "saha"),
            ("Ofis ortamı", "ofis"),
            ("Esnek çalışma", "esnek")
        ]
    },
    {
        "title": "En sevdiğin ders veya alan hangisi?",
        "options": [
            ("Matematik", "matematik"),
            ("Fen bilimleri", "fen"),
            ("Dil", "dil"),
            ("Sosyal bilimler", "sosyal"),
            ("Görsel sanatlar", "sanat")
        ]
    },
    {
        "title": "Bir işte seni en çok ne motive eder?",
        "options": [
            ("İnsanlara yardım etmek", "yardim"),
            ("Yeni şeyler icat etmek", "icat"),
            ("Keşif yapmak", "kesif"),
            ("Yönetmek ve liderlik", "yonetim"),
            ("Bir şeyler tasarlamak", "tasarim")
        ]
    }
]


def calculate_recommendations(answers):
    scores = []

    for career_name, career in CAREERS.items():
        score = 0

        for question_id, answer in answers.items():
            tags = career["tags"].get(question_id, [])

            if answer in tags:
                score += 2

        scores.append((career_name, score))

    scores.sort(key=lambda item: item[1], reverse=True)
    return [name for name, score in scores[:3]]


def career_embed(name):
    career = CAREERS[name]
    detail = CAREER_DETAILS.get(name, {})

    embed = discord.Embed(
        title=f"💼 {name}",
        description=career["description"],
        color=discord.Color.blurple()
    )

    # Maaş tablosu
    salary_rows = detail.get("salary", [])
    if salary_rows:
        salary_table = "```\nDeneyim                 Aylık ortalama\n"
        salary_table += "--------------------------------------\n"
        for level, amount in salary_rows:
            salary_table += f"{level:<23} {amount}\n"
        salary_table += "```"
        embed.add_field(name="💰 Tahmini Aylık Maaşlar (TL)", value=salary_table, inline=False)

    # Mesleğin günlük görevleri
    tasks = detail.get("tasks", [])
    if tasks:
        embed.add_field(
            name="🛠️ Bu meslekte neler yaparsın?",
            value="\n".join(f"• {item}" for item in tasks),
            inline=False
        )

    # Eğitim ve beceri adımları
    skills = detail.get("skills", [])
    if skills:
        embed.add_field(
            name="📚 Nasıl hazırlanabilirsin?",
            value="\n".join(f"• {item}" for item in skills),
            inline=False
        )

    embed.add_field(name="🎓 Eğitim", value=career["education"], inline=False)
    embed.add_field(name="🏢 Çalışma alanı", value=career["work"], inline=False)

    source = detail.get("source", "Genel meslek bilgileri")
    embed.set_footer(
        text=f"Findora • Maaşlar yaklaşık tahmindir; kaynak: {source}. Şirket, şehir ve deneyime göre değişir."
    )
    return embed


def make_profile_embed(user_id):
    profile = get_profile(user_id)

    if not profile:
        return discord.Embed(
            title="👤 Profilin",
            description="Henüz kayıtlı bir kariyer testin yok. Önce Kariyer Analizi yap!",
            color=discord.Color.orange()
        )

    answers = json.loads(profile[0])
    recommendations = json.loads(profile[1])

    embed = discord.Embed(
        title="👤 Findora Profilin",
        description="Son kariyer testi sonuçların burada.",
        color=discord.Color.blurple()
    )

    embed.add_field(
        name=" Sana önerilen meslekler",
        value="\n".join(f"**{i + 1}.** {name}" for i, name in enumerate(recommendations)),
        inline=False
    )

    embed.add_field(
        name=" Son test",
        value=profile[2],
        inline=False
    )

    return embed


class CareerExploreSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label=name, description=career["description"][:95])
            for name, career in CAREERS.items()
        ]

        super().__init__(
            placeholder="İncelemek istediğin mesleği seç...",
            min_values=1,
            max_values=1,
            options=options
        )

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.send_message(
            embed=career_embed(self.values[0]),
            ephemeral=True
        )


class CareerExploreView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)
        self.add_item(CareerExploreSelect())
def skill_embed(user_id, career_name):
    skills = CAREER_DETAILS.get(career_name, {}).get("skills", [])
    completed = get_skill_progress(user_id, career_name)

    total = len(skills)
    done = len(completed)
    percent = int(done / total * 100) if total else 0

    filled = int(percent / 10)
    bar = "🟩" * filled + "⬜" * (10 - filled)

    embed = discord.Embed(
        title=f"📈 {career_name} - Yetenek Gelişimi",
        description=(
            f"**Genel ilerleme: %{percent}**\n"
            f"{bar}\n"
            f"Tamamlanan beceri: {done}/{total}"
        ),
        color=discord.Color.green()
    )

    for index, skill in enumerate(skills):
        status = "✅" if str(index) in completed else "⬜"
        embed.add_field(
            name=f"{status} Beceri {index + 1}",
            value=skill,
            inline=False
        )

    embed.set_footer(
        text="Findora • Gelişimini takip et!"
    )

    return embed


class SkillSelect(discord.ui.Select):
    def __init__(self, user_id, career_name):
        self.user_id = user_id
        self.career_name = career_name

        skills = CAREER_DETAILS.get(career_name, {}).get("skills", [])
        completed = get_skill_progress(user_id, career_name)

        options = [
            discord.SelectOption(
                label=f"Beceri {i + 1}",
                description=skill[:100],
                value=str(i),
                default=str(i) in completed
            )
            for i, skill in enumerate(skills)
        ]

        super().__init__(
            placeholder="Tamamladığın becerileri seç...",
            min_values=0,
            max_values=len(options),
            options=options
        )

    async def callback(self, interaction: discord.Interaction):
        save_skill_progress(
            self.user_id,
            self.career_name,
            self.values
        )

        await interaction.response.edit_message(
            embed=skill_embed(self.user_id, self.career_name),
            view=SkillView(self.user_id, self.career_name)
        )


class SkillView(discord.ui.View):
    def __init__(self, user_id, career_name):
        super().__init__(timeout=300)
        self.add_item(SkillSelect(user_id, career_name))


class SkillCareerSelect(discord.ui.Select):
    def __init__(self, user_id):
        self.user_id = user_id

        options = [
            discord.SelectOption(label=name, value=name)
            for name in CAREERS
        ]

        super().__init__(
            placeholder="Geliştirmek istediğin mesleği seç...",
            min_values=1,
            max_values=1,
            options=options
        )

    async def callback(self, interaction: discord.Interaction):
        career_name = self.values[0]

        await interaction.response.edit_message(
            embed=skill_embed(self.user_id, career_name),
            view=SkillView(self.user_id, career_name)
        )


class SkillCareerView(discord.ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.add_item(SkillCareerSelect(user_id))




class CareerCompareSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label=name, value=name)
            for name in CAREERS
        ]

        super().__init__(
            placeholder="Karşılaştırmak için 2 meslek seç...",
            min_values=2,
            max_values=2,
            options=options
        )

    async def callback(self, interaction: discord.Interaction):
        first = CAREERS[self.values[0]]
        second = CAREERS[self.values[1]]

        embed = discord.Embed(
            title="⚖️ Meslek Karşılaştırması",
            description=f"**{self.values[0]}**  VS  **{self.values[1]}**",
            color=discord.Color.gold()
        )

        embed.add_field(
            name=f"💼 {self.values[0]}",
            value=(
                f"**Açıklama:** {first['description']}\n\n"
                f"**Eğitim:** {first['education']}\n\n"
                f"**Çalışma alanı:** {first['work']}"
            ),
            inline=True
        )

        embed.add_field(
            name=f"💼 {self.values[1]}",
            value=(
                f"**Açıklama:** {second['description']}\n\n"
                f"**Eğitim:** {second['education']}\n\n"
                f"**Çalışma alanı:** {second['work']}"
            ),
            inline=True
        )

        embed.set_footer(text="Findora • Karşılaştırma bir karar vermek zorunda olduğun anlamına gelmez.")
        await interaction.response.send_message(embed=embed, ephemeral=True)


class CareerCompareView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)
        self.add_item(CareerCompareSelect())



class QuestionSelect(discord.ui.Select):
    def __init__(self, test_view):
        self.test_view = test_view
        question = QUESTIONS[test_view.index]

        options = [
            discord.SelectOption(label=label, value=value)
            for label, value in question["options"]
        ]

        super().__init__(
            placeholder="Cevabını seç...",
            min_values=1,
            max_values=1,
            options=options
        )

    async def callback(self, interaction: discord.Interaction):
        self.test_view.answers[str(self.test_view.index)] = self.values[0]

        await interaction.response.edit_message(
            embed=self.test_view.make_embed(),
            view=self.test_view
        )


class CareerTestView(discord.ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id
        self.index = 0
        self.answers = {}
        self.update_select()

    def update_select(self):
        self.clear_items()
        self.add_item(QuestionSelect(self))
        self.add_item(self.back_button)
        self.add_item(self.next_button)

    async def interaction_check(self, interaction: discord.Interaction):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message(
                "Bu kariyer testi başka bir kullanıcıya ait.",
                ephemeral=True
            )
            return False
        return True

    def make_embed(self):
        question = QUESTIONS[self.index]

        embed = discord.Embed(
            title="🧭 Findora Kariyer Analizi",
            description=(
                f"**Soru {self.index + 1}/{len(QUESTIONS)}**\n\n"
                f"{question['title']}\n\n"
                f"Bir cevap seç ve devam et!"
            ),
            color=discord.Color.blurple()
        )

        embed.set_footer(text="Findora • Kendini keşfet, geleceğini tanı.")
        return embed

    @discord.ui.button(label="⬅️ Geri", style=discord.ButtonStyle.secondary)
    async def back_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.index > 0:
            self.index -= 1

        self.update_select()
        await interaction.response.edit_message(
            embed=self.make_embed(),
            view=self
        )

    @discord.ui.button(label="İleri ➡️", style=discord.ButtonStyle.primary)
    async def next_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if str(self.index) not in self.answers:
            await interaction.response.send_message(
                "Önce bir cevap seçmelisin!",
                ephemeral=True
            )
            return

        if self.index < len(QUESTIONS) - 1:
            self.index += 1
            self.update_select()

            await interaction.response.edit_message(
                embed=self.make_embed(),
                view=self
            )
        else:
            await self.show_results(interaction)

    async def show_results(self, interaction):
        recommendations = calculate_recommendations(self.answers)

        save_profile(
            self.user_id,
            self.answers,
            recommendations
        )

        embed = discord.Embed(
            title="🎉 Kariyer Analizin Tamamlandı!",
            description="Cevaplarına göre öne çıkan meslekler:",
            color=discord.Color.green()
        )

        for index, name in enumerate(recommendations):
            embed.add_field(
                name=f"{index + 1}. {name}",
                value=CAREERS[name]["description"],
                inline=False
            )

        embed.set_footer(text="Bu sonuçlar bir başlangıç rehberidir; kesin bir meslek kararı değildir.")

        await interaction.response.edit_message(
            embed=embed,
            view=None
        )



class FindoraMenu(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)

    @discord.ui.button(
        label="Kariyer Analizi",
        emoji="🧭",
        style=discord.ButtonStyle.primary
    )
    async def analysis(self, interaction: discord.Interaction, button: discord.ui.Button):
        view = CareerTestView(interaction.user.id)

        await interaction.response.send_message(
            embed=view.make_embed(),
            view=view,
            ephemeral=True
        )

    @discord.ui.button(
        label="Meslek Keşfet",
        emoji="💼",
        style=discord.ButtonStyle.success
    )
    async def explore(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(
            title="🔎 Meslek Keşfet",
            description="Aşağıdaki listeden merak ettiğin mesleği seç.",
            color=discord.Color.green()
        )

        await interaction.response.send_message(
            embed=embed,
            view=CareerExploreView(),
            ephemeral=True
        )

    @discord.ui.button(
        label="Meslek Karşılaştır",
        emoji="⚖️",
        style=discord.ButtonStyle.secondary
    )
    async def compare(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(
            title="⚖️ Meslek Karşılaştır",
            description="Listeden karşılaştırmak istediğin iki mesleği seç.",
            color=discord.Color.gold()
        )

        await interaction.response.send_message(
            embed=embed,
            view=CareerCompareView(),
            ephemeral=True
        )

    @discord.ui.button(
        label="Profilim",
        emoji="👤",
        style=discord.ButtonStyle.secondary
    )
    async def profile(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(
            embed=make_profile_embed(interaction.user.id),
            ephemeral=True
        )




@bot.event
async def on_ready():
    guild = discord.Object(id=SUNUCU_ID)

    bot.tree.copy_global_to(guild=guild)
    synced = await bot.tree.sync(guild=guild)

    print(f"Findora aktif: {bot.user}")
    print(f"Senkronize edilen komut sayısı: {len(synced)}")
    for command in synced:
        print(f"- /{command.name}")

@bot.tree.command(name="basla", description="Findora kariyer rehberini açar.")
async def basla(interaction: discord.Interaction):
    embed = discord.Embed(
        title="✨ FINDORA",
        description=(
            "**Geleceğini keşfetmeye hazır mısın?**\n\n"
            "Findora, ilgi alanlarını ve güçlü yönlerini keşfetmene yardımcı olur.\n\n"
            "Aşağıdaki menüden bir özellik seç!"
        ),
        color=discord.Color.blurple()
    )

    embed.add_field(
        name="🧭 Kariyer Analizi",
        value="Sana uygun meslekleri keşfet.",
        inline=False
    )
    embed.add_field(
        name="💼 Meslek Keşfet",
        value="Farklı meslekler hakkında bilgi edin.",
        inline=False
    )
    embed.add_field(
        name="⚖️ Meslek Karşılaştır",
        value="İki mesleği yan yana incele.",
        inline=False
    )

    embed.set_footer(text="FINDORA • Geleceğini keşfet.")

    await interaction.response.send_message(
        embed=embed,
        view=FindoraMenu()
    )
@bot.tree.command(
    name="gelisim",
    description="Mesleklere göre yetenek gelişimini takip et."
)
async def gelisim(interaction: discord.Interaction):
    try:
        print(f"/gelisim çalıştırıldı: {interaction.user}")

        await interaction.response.send_message(
            embed=discord.Embed(
                title="📈 Findora Yetenek Gelişimi",
                description="Geliştirmek istediğin mesleği seç.",
                color=discord.Color.green()
            ),
            view=SkillCareerView(interaction.user.id),
            ephemeral=True
        )

        print("Gelişim menüsü gönderildi.")

    except Exception as e:
        print(f"GELİŞİM HATASI: {repr(e)}")

        if not interaction.response.is_done():
            await interaction.response.send_message(
                f"Bir hata oluştu: `{e}`",
                ephemeral=True
            )

@bot.tree.command(name="profilim", description="Kayıtlı kariyer profilini gösterir.")
async def profilim(interaction: discord.Interaction):
    await interaction.response.send_message(
        embed=make_profile_embed(interaction.user.id),
        ephemeral=True
    )



init_database()

if not TOKEN:
    raise RuntimeError(
        "DISCORD_TOKEN bulunamadı. .env dosyandaki token ayarını kontrol et."
    )

bot.run(TOKEN)
