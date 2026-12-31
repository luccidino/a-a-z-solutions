"""Met à jour outils/irl.json avec les indices IRL publiés par l'INSEE, puis régénère les pages d'outils."""
import json, re, pathlib, urllib.request, datetime, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
URL = "https://bdm.insee.fr/series/sdmx/data/SERIES_BDM/001515333"  # IRL France métropolitaine
xml = urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "a-a-z-solutions.fr"}), timeout=60).read().decode()
obs = re.findall(r'<Obs\b[^>]*TIME_PERIOD="(\d{4})-Q([1-4])"[^>]*OBS_VALUE="([\d.]+)"', xml)
if len(obs) < 8:
    sys.exit("Réponse INSEE inattendue")
irl = {}
for y, q, v in obs:
    irl.setdefault(y, [None] * 4)[int(q) - 1] = round(float(v), 2)
irl = {y: [x for x in v if x is not None] for y, v in sorted(irl.items())}
f = ROOT / "outils" / "irl.json"
old = json.loads(f.read_text()) if f.exists() else {}
if old.get("irl") == irl:
    print("Aucun nouvel indice"); sys.exit(0)
mois = ["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"]
d = datetime.date.today()
f.write_text(json.dumps({"source": URL, "maj": f"{d.day} {mois[d.month-1]} {d.year}", "irl": irl}, ensure_ascii=False, indent=1) + "\n")
subprocess.run([sys.executable, str(ROOT / ".github/scripts/outils.py")], check=True)
print("Indices mis à jour")
