#!/usr/bin/env python3
"""MCP server (JSON-RPC 2.0 over stdio) for arabic-islamic-toolkit.

Tools:
  prayer_times  - calculated prayer times for a city, with the fixed calculation method named.
  hijri_date    - Gregorian to Hijri conversion, marked as calculated.
  quran_verse   - Quran text by surah:ayah from Quran.com, with the reference and a link.

Every value comes from a documented free service named in the result. Nothing is
generated from model memory, and no tafsir or interpretation is produced.
"""
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sources import SOURCES, COUNTRY_METHOD, DEFAULT_METHOD, DISCLAIMERS  # noqa: E402

SERVER_INFO = {"name": "arabic-islamic-toolkit", "version": "1.0.0"}
TIMEOUT = 12


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "arabic-islamic-toolkit/1.0"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return json.load(r)


def _norm_date(s):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(str(s).strip(), fmt).strftime("%d-%m-%Y")
        except ValueError:
            continue
    raise ValueError("BAD_DATE")


def prayer_times(args):
    city = (args.get("city") or "").strip()
    country = (args.get("country") or "").strip()
    date = _norm_date(args.get("date") or datetime.now().strftime("%Y-%m-%d"))
    if not city or not country:
        return {"ok": False, "error": "CITY_AND_COUNTRY_REQUIRED",
                "message_en": "Give city and country, e.g. city=Cairo, country=Egypt.",
                "message_ar": "اكتب المدينة والدولة، مثال: city=Cairo و country=Egypt."}
    code = (args.get("country_code") or "").upper()
    if code and code in COUNTRY_METHOD:
        mid, mname = COUNTRY_METHOD[code]
        method_fixed = True
    elif args.get("method"):
        mid = int(args["method"])
        mname = None
        method_fixed = False
    else:
        mid, mname = DEFAULT_METHOD
        method_fixed = False
    url = (f"https://api.aladhan.com/v1/timingsByCity/{date}"
           f"?city={urllib.parse.quote(city)}&country={urllib.parse.quote(country)}&method={mid}")
    try:
        d = _get(url)
    except Exception as e:
        return {"ok": False, "error": "SOURCE_UNAVAILABLE", "detail": str(e)[:200],
                "message_en": "The prayer times source did not answer. Nothing is estimated here.",
                "message_ar": "مصدر المواقيت ماردّش. مش بنقدّر مواقيت من عندنا."}
    if d.get("code") != 200:
        return {"ok": False, "error": "SOURCE_ERROR", "detail": d.get("status")}
    data = d["data"]
    t = data["timings"]
    meta = data.get("meta", {})
    return {
        "ok": True,
        "city": city,
        "country": country,
        "date_gregorian": data["date"]["gregorian"]["date"],
        "times": {k: t[k] for k in ("Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha")},
        "timezone": meta.get("timezone"),
        "calculation_method": {
            "id": mid,
            "name": (meta.get("method") or {}).get("name") or mname,
            "fixed_per_country": method_fixed,
        },
        "source": SOURCES["prayer_times"],
        "disclaimer_ar": DISCLAIMERS["prayer_times_ar"],
        "disclaimer_en": DISCLAIMERS["prayer_times_en"],
    }


def hijri_date(args):
    date = _norm_date(args.get("date") or datetime.now().strftime("%Y-%m-%d"))
    try:
        d = _get(f"https://api.aladhan.com/v1/gToH/{date}")
    except Exception as e:
        return {"ok": False, "error": "SOURCE_UNAVAILABLE", "detail": str(e)[:200],
                "message_en": "The Hijri conversion source did not answer. Nothing is estimated here.",
                "message_ar": "مصدر التحويل الهجري ماردّش. مش بنقدّر تاريخ من عندنا."}
    if d.get("code") != 200:
        return {"ok": False, "error": "SOURCE_ERROR", "detail": d.get("status")}
    h = d["data"]["hijri"]
    g = d["data"]["gregorian"]
    return {
        "ok": True,
        "gregorian": g["date"],
        "hijri": {
            "day": int(h["day"]),
            "month_ar": h["month"]["ar"],
            "month_en": h["month"]["en"],
            "month_number": h["month"]["number"],
            "year": int(h["year"]),
            "formatted_ar": f"{h['day']} {h['month']['ar']} {h['year']} هـ",
            "formatted_en": f"{h['day']} {h['month']['en']} {h['year']} AH",
        },
        "weekday_ar": h["weekday"]["ar"],
        "calculated": True,
        "conversion_method": h.get("method"),
        "source": SOURCES["hijri"],
        "disclaimer_ar": DISCLAIMERS["hijri_ar"],
        "disclaimer_en": DISCLAIMERS["hijri_en"],
    }


def quran_verse(args):
    surah = args.get("surah")
    ayah = args.get("ayah")
    count = int(args.get("count") or 1)
    if surah is None or ayah is None:
        return {"ok": False, "error": "SURAH_AND_AYAH_REQUIRED",
                "message_en": "Give surah (1-114) and ayah numbers.",
                "message_ar": "اكتب رقم السورة (١-١١٤) ورقم الآية."}
    try:
        s, a = int(surah), int(ayah)
    except (TypeError, ValueError):
        return {"ok": False, "error": "BAD_NUMBERS"}
    if not (1 <= s <= 114) or a < 1:
        return {"ok": False, "error": "OUT_OF_RANGE",
                "message_en": "Surah must be 1-114 and ayah 1 or more.",
                "message_ar": "السورة من ١ لـ١١٤ والآية من ١ وأكثر."}
    verses = []
    for i in range(max(1, min(count, 10))):
        key = f"{s}:{a + i}"
        try:
            d = _get(f"https://api.quran.com/api/v4/verses/by_key/{key}?fields=text_uthmani&language=ar")
        except Exception as e:
            return {"ok": False, "error": "SOURCE_UNAVAILABLE", "detail": str(e)[:200],
                    "message_en": "The Quran text source did not answer. Nothing is quoted from memory here.",
                    "message_ar": "مصدر نص القرآن ماردّش. مش بننقل نص من الذاكرة."}
        v = d.get("verse") or {}
        if not v.get("text_uthmani"):
            return {"ok": False, "error": "VERSE_NOT_FOUND", "key": key}
        verses.append({"verse_key": v["verse_key"], "text_uthmani": v["text_uthmani"],
                       "url": f"https://quran.com/{s}/{a + i}"})
    try:
        ch = _get(f"https://api.quran.com/api/v4/chapters/{s}?language=ar")["chapter"]
        surah_name_ar = ch["name_arabic"]
    except Exception:
        surah_name_ar = None
    return {
        "ok": True,
        "surah": {"number": s, "name_ar": surah_name_ar},
        "verses": verses,
        "source": SOURCES["quran"],
        "disclaimer_ar": DISCLAIMERS["quran_ar"],
        "disclaimer_en": DISCLAIMERS["quran_en"],
    }


TOOLS = [
    {
        "name": "prayer_times",
        "description": ("Calculated prayer times for a city on a date, from the Aladhan API, with the "
                        "calculation method named. The method is fixed per country when country_code is given "
                        "(EG: Egyptian General Authority of Survey, SA: Umm Al-Qura, AE: Gulf Region, and so on), "
                        "so two callers get the same method for the same country. Times are calculated, not "
                        "observed, and the result says so."),
        "inputSchema": {"type": "object", "properties": {
            "city": {"type": "string"}, "country": {"type": "string"},
            "country_code": {"type": "string", "description": "ISO code such as EG or SA; picks the fixed method."},
            "date": {"type": "string", "description": "YYYY-MM-DD. Defaults to today."},
            "method": {"type": "integer", "description": "Aladhan method id, used only when country_code is absent."}},
            "required": ["city", "country"]},
    },
    {
        "name": "hijri_date",
        "description": ("Convert a Gregorian date to the Hijri date using the Aladhan conversion service. "
                        "The result is marked as calculated, because a local calendar based on moon sighting can "
                        "differ by a day."),
        "inputSchema": {"type": "object", "properties": {
            "date": {"type": "string", "description": "YYYY-MM-DD. Defaults to today."}}},
    },
    {
        "name": "quran_verse",
        "description": ("Return Quran text for a surah:ayah from the Quran.com API, with the verse reference, "
                        "the surah name and a quran.com link. Text only: no tafsir, no interpretation, no "
                        "translation is generated here."),
        "inputSchema": {"type": "object", "properties": {
            "surah": {"type": "integer"}, "ayah": {"type": "integer"},
            "count": {"type": "integer", "description": "How many consecutive verses to return, 1-10."}},
            "required": ["surah", "ayah"]},
    },
]

HANDLERS = {"prayer_times": prayer_times, "hijri_date": hijri_date, "quran_verse": quran_verse}


def handle(req):
    method = req.get("method")
    rid = req.get("id")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {"protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}}, "serverInfo": SERVER_INFO}}
    if method in ("notifications/initialized", "initialized"):
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        p = req.get("params") or {}
        fn = HANDLERS.get(p.get("name"))
        if not fn:
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32602, "message": f"Unknown tool: {p.get('name')}"}}
        try:
            out = fn(p.get("arguments") or {})
        except ValueError as e:
            out = {"ok": False, "error": str(e)}
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False, indent=2)}], "isError": False}}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": rid, "result": {}}
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None,
                                         "error": {"code": -32700, "message": "Parse error"}}) + "\n")
            sys.stdout.flush()
            continue
        resp = handle(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
