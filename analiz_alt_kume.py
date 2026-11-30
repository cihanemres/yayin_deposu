"""Robustness: Turkish G1 restricted to education journals vs English G1.
Usage (from repo root): python analiz_alt_kume.py
Reads veri/HAM_OLCUMLER.csv and veri/G1_KAYNAKCA_DOI.csv; writes sonuclar/alt_kume_egitim.json"""
import csv, json, re, sys, collections
from scipy.stats import fisher_exact, mannwhitneyu
from math import sqrt
def proportion_confint(k, n, method="wilson", z=1.959963984540054):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)

ham, kay, out = "veri/HAM_OLCUMLER.csv", "veri/G1_KAYNAKCA_DOI.csv", "sonuclar/alt_kume_egitim.json"
rows = list(csv.DictReader(open(kay, encoding="utf-8-sig")))
EDU = re.compile(r"eğitim|egitim|education|yükseköğretim|öğretim", re.I)
TOPIC = re.compile(r"öğren|öğret|eğitim|öğrenci|uzaktan|ders|okul|akademisyen|üniversite|teknoloji|dijital|çevrimiçi|çevrim içi|internet|bilgisayar|sosyal medya", re.I)
meta = {}
for r in rows:
    tid = r["metin_id"]
    meta[tid] = dict(lang=r["dil"], journal=r["dergi"], title=r["baslik"],
                     edu_journal=bool(EDU.search(r["dergi"] or "")),
                     edu_topic=bool(TOPIC.search((r["baslik"] or "") + " " + (r["dergi"] or ""))))
# sanity: language from xlsx must match csv
scores = collections.defaultdict(dict)
for r in csv.DictReader(open(ham, encoding="utf-8")):
    if r["grup"] != "G1_Insan":
        continue
    assert meta[r["metin_id"]]["lang"] == r["dil"], r["metin_id"]
    scores[r["arac"]][r["metin_id"]] = float(r["yz_olasilik"])

def fpr(tool, ids):
    v = [scores[tool][i] for i in ids if i in scores[tool]]
    k = sum(x > 50 for x in v)
    lo, hi = proportion_confint(k, len(v), method="wilson") if v else (None, None)
    return dict(k=k, n=len(v), rate=k / len(v) if v else None, ci=[lo, hi], scores=v)

sets = {
    "TUR_all": [i for i, m in meta.items() if m["lang"] == "TUR"],
    "TUR_edu_journal": [i for i, m in meta.items() if m["lang"] == "TUR" and m["edu_journal"]],
    "TUR_other_journal": [i for i, m in meta.items() if m["lang"] == "TUR" and not m["edu_journal"]],
    "TUR_edu_topic": [i for i, m in meta.items() if m["lang"] == "TUR" and m["edu_topic"]],
    "ENG_all": [i for i, m in meta.items() if m["lang"] == "ENG"],
}
res = {"n": {k: len(v) for k, v in sets.items()},
       "edu_journals": sorted({meta[i]["journal"] for i in sets["TUR_edu_journal"]}),
       "tools": {}}
for tool in ["GPTZero", "ZeroGPT", "Copyleaks", "Sapling", "Originality_ai", "Pangram"]:
    t = {k: fpr(tool, ids) for k, ids in sets.items()}
    def fe(a, b):
        A, B = t[a], t[b]
        if not A["n"] or not B["n"]:
            return None
        return fisher_exact([[A["k"], A["n"] - A["k"]], [B["k"], B["n"] - B["k"]]])[1]
    def mw(a, b):
        if len(t[a]["scores"]) < 3 or len(t[b]["scores"]) < 3:
            return None
        return mannwhitneyu(t[a]["scores"], t[b]["scores"], alternative="two-sided").pvalue
    res["tools"][tool] = {
        "fpr": {k: {kk: vv for kk, vv in d.items() if kk != "scores"} for k, d in t.items()},
        "median_score": {k: (sorted(d["scores"])[len(d["scores"]) // 2] if d["scores"] else None) for k, d in t.items()},
        "fisher_eduTUR_vs_ENG": fe("TUR_edu_journal", "ENG_all"),
        "fisher_eduTUR_vs_otherTUR": fe("TUR_edu_journal", "TUR_other_journal"),
        "fisher_topicTUR_vs_ENG": fe("TUR_edu_topic", "ENG_all"),
        "mw_eduTUR_vs_ENG": mw("TUR_edu_journal", "ENG_all"),
    }
json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res["n"]), len(res["edu_journals"]))
for tool, d in res["tools"].items():
    f = d["fpr"]
    print(f"{tool:15s} TURall {f['TUR_all']['k']}/{f['TUR_all']['n']}  TURedu {f['TUR_edu_journal']['k']}/{f['TUR_edu_journal']['n']}  TURoth {f['TUR_other_journal']['k']}/{f['TUR_other_journal']['n']}  TURtopic {f['TUR_edu_topic']['k']}/{f['TUR_edu_topic']['n']}  ENG {f['ENG_all']['k']}/{f['ENG_all']['n']}  p(edu vs ENG)={d['fisher_eduTUR_vs_ENG']}  p(edu vs oth)={d['fisher_eduTUR_vs_otherTUR']}  p(topic vs ENG)={d['fisher_topicTUR_vs_ENG']}")
