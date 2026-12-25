#!/usr/bin/env python3
"""Speak real MCP to the toolkit and print real answers for Cairo on a real date."""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVER = os.path.join(ROOT, "server", "islamic_mcp.py")

calls = [
    ("prayer_times", {"city": "Cairo", "country": "Egypt", "country_code": "EG", "date": "2026-12-26"}),
    ("hijri_date", {"date": "2026-12-26"}),
    ("quran_verse", {"surah": 2, "ayah": 255}),
]
proc = subprocess.Popen([sys.executable, SERVER], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
payloads = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}]
for i, (n, a) in enumerate(calls, 10):
    payloads.append({"jsonrpc": "2.0", "id": i, "method": "tools/call", "params": {"name": n, "arguments": a}})
for p in payloads:
    proc.stdin.write(json.dumps(p) + "\n")
proc.stdin.close()
out = [json.loads(l) for l in proc.stdout if l.strip()]
proc.wait()
print("server:", out[0]["result"]["serverInfo"])
print("tools:", [t["name"] for t in out[1]["result"]["tools"]])
for resp in out[2:]:
    d = json.loads(resp["result"]["content"][0]["text"])
    if not d.get("ok"):
        print("\nFAILED:", d)
        continue
    if "times" in d:
        print(f"\nprayer_times {d['city']} {d['date_gregorian']} ({d['timezone']})")
        print("  method:", d["calculation_method"]["name"], "| fixed:", d["calculation_method"]["fixed_per_country"])
        print("  ", d["times"])
        print("  source:", d["source"]["url"])
    elif "hijri" in d:
        print(f"\nhijri_date {d['gregorian']} -> {d['hijri']['formatted_ar']} / {d['hijri']['formatted_en']}")
        print("   calculated:", d["calculated"], "| method:", d["conversion_method"])
    else:
        print(f"\nquran_verse {d['surah']['name_ar']} {d['verses'][0]['verse_key']}")
        print("  ", d["verses"][0]["text_uthmani"][:70], "...")
        print("   url:", d["verses"][0]["url"])
