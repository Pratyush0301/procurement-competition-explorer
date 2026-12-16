"""Milestone 2c: check the API's list alignment against the notice XML for one day.

Downloads one official daily package from TED (about 15 MB, kept under data/raw/xml_check) and
compares, for every award notice published that day, the flattened bid statistics from the XML
with the API lists, and the shape rule used in clean.lot_rows.
"""

import collections
import sys
import tarfile
from datetime import date

import requests
from lxml import etree

from tedrisk import ted
from tedrisk.config import load_config, resolve
from tedrisk.profile import non_empty

issue, day = sys.argv[1], sys.argv[2]  # e.g. 202500200 20251017
T = load_config()["ted"]
dest = resolve("data/raw/xml_check")
dest.mkdir(parents=True, exist_ok=True)
pkg = dest / f"{issue}.tar.gz"
if not pkg.exists():
    pkg.write_bytes(
        requests.get(f"https://ted.europa.eu/packages/daily/{issue}", timeout=300).content
    )


def ln(e):
    return e.tag.split("}")[-1] if isinstance(e.tag, str) else ""


xml = {}
tf = tarfile.open(pkg)
for m in tf.getmembers():
    if not m.isfile():
        continue
    b = tf.extractfile(m).read()
    if b"ContractAwardNotice" not in b[:3000]:
        continue
    num, year = m.name.split("/")[-1].replace(".xml", "").split("_")
    flat, per_lot = [], []
    for lr in etree.fromstring(b).iter():
        if ln(lr) != "LotResult":
            continue
        stats = []
        for s in lr:
            if ln(s) == "ReceivedSubmissionsStatistics":
                c = [x.text for x in s.iter() if ln(x) == "StatisticsCode"]
                v = [x.text for x in s.iter() if ln(x) == "StatisticsNumeric"]
                stats.append((c[0] if c else None, str(int(float(v[0]))) if v else None))
        flat += stats
        per_lot.append(len(stats))
    xml[f"{int(num)}-{year}"] = (flat, per_lot)

d = date(int(day[:4]), int(day[4:6]), int(day[6:]))
query = f"{T['award_query']} AND publication-date={d:%Y%m%d}"
fields = ["publication-number", "result-lot-identifier", "BT-759-LotResult", "BT-760-LotResult"]
api = {n["publication-number"]: n for b in ted.pages(T, query, fields) for n in b}
res = collections.Counter()
for k in set(api) & set(xml):
    n, (flat, per_lot) = api[k], xml[k]
    counts = [str(x) for x in non_empty(n.get("BT-759-LotResult"))]
    types = [str(x) for x in non_empty(n.get("BT-760-LotResult"))]
    if not counts and not flat:
        res["no statistics in either"] += 1
        continue
    lots = len(non_empty(n.get("result-lot-identifier")))
    same = flat == list(zip(types, counts, strict=False))
    uniform = len(set(per_lot)) == 1
    accepted = bool(lots) and len(counts) == len(types) and len(counts) % lots == 0
    if accepted:
        per = len(counts) // lots
        accepted = len({tuple(types[i * per : (i + 1) * per]) for i in range(lots)}) == 1
    res[(("API order = XML" if same else "API order differs"),
         ("XML uniform" if uniform else "XML not uniform"),
         ("rule accepts" if accepted else "rule rejects"))] += 1  # fmt: skip
print(f"{len(api)} API award notices, {len(xml)} in package, {len(set(api) & set(xml))} in both")
for k, v in sorted(res.items(), key=str):
    print(v, k)
