---
name: arabic-islamic-toolkit
description: Prayer times, Hijri dates and Quran text for Arabic users, each from a named public source. Use when someone asks for مواقيت الصلاة في مدينة, a Hijri date, today's date in هجري, or a Quran verse with its surah and ayah reference.
---

# Arabic Islamic toolkit

Three tools on the `islamic` MCP server: `prayer_times`, `hijri_date`, `quran_verse`.

## prayer_times

Pass `city`, `country`, and `country_code` (ISO, such as `EG` or `SA`). `country_code` matters: it selects a **fixed calculation method** for that country, so the same city does not come back with two different Fajr times on two days.

- Egypt → Egyptian General Authority of Survey
- Saudi Arabia → Umm Al-Qura, Makkah
- UAE → Gulf Region, Kuwait → Kuwait, Qatar → Qatar, Jordan, Morocco, Algeria, Tunisia, Turkey, Pakistan, India, Indonesia, Malaysia, US, GB are mapped too.
- No country code and no method → Muslim World League, and the result says the method was not fixed by country.

Always say the times are **calculated, not observed**, and that a local mosque or the country's official authority may differ by minutes. Never present these as an adhan or iqama schedule.

## hijri_date

Returns the Hijri date for a Gregorian date. It is marked `calculated: true` because a local calendar that follows moon sighting can differ by a day. Say that plainly instead of presenting it as the local date.

## quran_verse

Pass `surah` (1-114) and `ayah`, and optionally `count` (1-10) for consecutive verses. The text comes from the Quran.com API with `verse_key` and a quran.com link, plus the surah name in Arabic.

Never add tafsir, interpretation, or a translation of your own. If someone asks what a verse means, say the tool returns the text and its reference, and they should consult a scholar or a tafsir.

## When a source is down

Each tool returns `SOURCE_UNAVAILABLE` rather than an estimate. Tell the person the source did not answer; never fill in prayer times, a Hijri date or verse text from memory.

## What is not included

There is no hadith tool. No free, key-less hadith source with a reliable grade field was verified for this version, and quoting a hadith without its grade would be worse than not quoting it.
