# Arabic Islamic Toolkit

Prayer times, Hijri dates and Quran text for Arabic users, as a local MCP server. Python 3 standard library only, no API key.

Every value comes from a named public source and the result names it. Nothing is generated from a model's memory, and no tafsir or interpretation is produced.

## Sources

| What | Source | Endpoint |
|---|---|---|
| Prayer times | Aladhan API (https://aladhan.com/prayer-times-api) | `api.aladhan.com/v1/timingsByCity` |
| Hijri date | Aladhan conversion (same docs) | `api.aladhan.com/v1/gToH` |
| Quran text | Quran.com API v4 (https://api-docs.quran.com/) | `api.quran.com/api/v4/verses/by_key` |

Both services are free and need no key. Nothing is scraped and nothing is cached from a model.

## What each tool does

**`prayer_times`** — calculated times for a city on a date. The calculation method is **fixed per country** when you pass `country_code` (EG → Egyptian General Authority of Survey, SA → Umm Al-Qura, AE → Gulf Region, and 12 more), so two callers get the same method for the same country instead of an estimate picked per request. The response says the times are calculated, not observed, and that a local mosque or the country's authority may differ by minutes.

**`hijri_date`** — Gregorian to Hijri, marked `calculated: true`, because a local calendar that follows moon sighting can differ by a day. The conversion method is returned too.

**`quran_verse`** — text for `surah:ayah` from Quran.com with the `verse_key`, the surah name in Arabic and a quran.com link. Text only: no tafsir, no interpretation, no translation is written by the plugin.

## What it does not do

- No hadith tool. No free, key-less hadith source with a reliable grade field was verified for this version, and a hadith quoted without its grade is worse than none.
- No tafsir, no fatwa, no religious ruling.
- No offline fallback: if a source does not answer, the tool returns `SOURCE_UNAVAILABLE` rather than estimating.

## Install

```json
{"mcpServers": {"islamic": {"type": "stdio", "command": "python3", "args": ["<repo>/server/islamic_mcp.py"]}}}
```

## Test

```bash
python3 tests/test_client.py
```

It speaks MCP over stdio and calls all three tools for Cairo on 2026-12-26. Last run: prayer times 05:16 / 11:56 / 14:43 / 17:02 / 18:25 (Africa/Cairo, Egyptian General Authority of Survey, fixed by country), Hijri 17 Rajab 1448 AH (calculated, HJCoSA), and Al-Baqarah 2:255 with its text and quran.com link.

## Licence

MIT. Needs `python3` and network access to the two sources.
