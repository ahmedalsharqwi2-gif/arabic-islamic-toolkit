"""Fixed source layer for arabic-islamic-toolkit.

Every value this plugin returns comes from one of these documented, free,
key-less services, and every result names the source it came from. Nothing is
produced from a model's memory.

  Prayer times  Aladhan API  https://api.aladhan.com/v1/timingsByCity/{DD-MM-YYYY}
                documented at https://aladhan.com/prayer-times-api
  Hijri date    Aladhan API  https://api.aladhan.com/v1/gToH/{DD-MM-YYYY}
  Quran text    Quran.com API v4  https://api.quran.com/api/v4/verses/by_key/{surah}:{ayah}
                documented at https://api-docs.quran.com/

Calculation method is fixed per country, not chosen per request, because two
methods give different Fajr and Isha times for the same city.
"""

SOURCES = {
    "prayer_times": {
        "name": "Aladhan prayer times API",
        "url": "https://aladhan.com/prayer-times-api",
        "endpoint": "https://api.aladhan.com/v1/timingsByCity/{date}?city={city}&country={country}&method={method}",
    },
    "hijri": {
        "name": "Aladhan Hijri date conversion",
        "url": "https://aladhan.com/prayer-times-api",
        "endpoint": "https://api.aladhan.com/v1/gToH/{date}",
    },
    "quran": {
        "name": "Quran.com API v4",
        "url": "https://api-docs.quran.com/",
        "endpoint": "https://api.quran.com/api/v4/verses/by_key/{key}",
    },
}

# country code -> Aladhan calculation method id, fixed per country
COUNTRY_METHOD = {
    "EG": (5, "Egyptian General Authority of Survey"),
    "SA": (4, "Umm Al-Qura University, Makkah"),
    "AE": (8, "Gulf Region"),
    "KW": (9, "Kuwait"),
    "QA": (10, "Qatar"),
    "JO": (23, "Ministry of Awqaf, Islamic Affairs and Holy Places, Jordan"),
    "MA": (21, "Ministry of Habous and Islamic Affairs, Morocco"),
    "DZ": (19, "Algerian Ministry of Religious Affairs and Wakfs"),
    "TN": (18, "Tunisian Ministry of Religious Affairs"),
    "TR": (13, "Diyanet İşleri Başkanlığı, Turkey"),
    "PK": (1, "University of Islamic Sciences, Karachi"),
    "IN": (1, "University of Islamic Sciences, Karachi"),
    "ID": (20, "KEMENAG, Indonesia"),
    "MY": (17, "JAKIM, Malaysia"),
    "US": (2, "Islamic Society of North America (ISNA)"),
    "GB": (3, "Muslim World League"),
}
DEFAULT_METHOD = (3, "Muslim World League")

DISCLAIMERS = {
    "prayer_times_ar": (
        "المواقيت دي محسوبة فلكيًا بطريقة الحساب المذكورة، مش مواقيت مرصودة. "
        "المسجد المحلي أو الجهة الرسمية في بلدك قد تختلف بدقائق. مش إقامة ولا أذان."
    ),
    "prayer_times_en": (
        "These times are calculated astronomically with the stated method, not observed. "
        "A local mosque or the official authority in your country may differ by minutes. "
        "This is not an adhan or iqama schedule."
    ),
    "hijri_ar": (
        "التاريخ الهجري هنا محسوب وقد يختلف يومًا عن التقويم المحلي المعتمد على رؤية الهلال."
    ),
    "hijri_en": (
        "This Hijri date is calculated and may differ by a day from a local calendar that follows moon sighting."
    ),
    "quran_ar": (
        "النص من Quran.com كما هو. مفيش تفسير ولا اجتهاد ولا ترجمة من عندنا."
    ),
    "quran_en": (
        "The text is Quran.com's as-is. No tafsir, no interpretation and no translation is produced here."
    ),
}
