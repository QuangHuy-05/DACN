"""Build the human gold-check package for the TB729 rows answered by any frozen A14 system (P0, report 47).

The reviewer compares each transcribed row with the crop of the scanned page. The package is blind: it does not
show which system answered or whether the answer was right. Output stays in data/interim (gitignored), because the
rows are real addresses and the repository is public.

    python -m scripts.96_prepare_tb729_gold_check
"""
from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import html
import io
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from PIL import Image  # noqa: E402

from src.evaluation import t2_external_tb729 as X  # noqa: E402
from src.evaluation import t2_lookup as L  # noqa: E402

CANDIDATES = Path("data/interim/annotation/sprint04/tb729_candidates_20261019_v2/candidates.csv")
A14_ROWS = Path("data/processed/evaluation/sprint04/t2_tb729_external_20261104_v1/tables/a14_rows.csv")
GAZETTEER_DIR = Path("data/processed/gazetteer/s3_v4_nso_dual_snapshot_release2")
OUT_DIR = Path("data/interim/annotation/sprint04/tb729_gold_check_20261104_v1")
ROW_MARGIN = 0.006  # normalised page height kept above and below the row box


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise FileNotFoundError(path)
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def answered_rows(a14_rows: list[dict[str, str]]) -> list[str]:
    """Scored rows answered (RIGHT or WRONG) by at least one system that may abstain (DEFAULT-MAIN excluded)."""
    systems = [k for k in a14_rows[0] if k.startswith("outcome:") and "DEFAULT-MAIN" not in k]
    return [r["row_id"] for r in a14_rows
            if r["scored"] == "True" and any(r[s] in ("RIGHT", "WRONG") for s in systems)]


def crop_row(image_path: Path, bbox: list[float]) -> bytes:
    """Full page width (unit and address columns), the row's height plus a small margin."""
    with Image.open(image_path) as im:
        w, h = im.size
        y0 = max(0.0, bbox[1] - ROW_MARGIN) * h
        y1 = min(1.0, bbox[3] + ROW_MARGIN) * h
        buf = io.BytesIO()
        im.crop((0, int(y0), w, int(y1))).convert("RGB").save(buf, format="PNG")
        return buf.getvalue()


PAGE = """<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Kiểm đáp án TB729</title>
<style>
body{{font-family:system-ui,sans-serif;margin:24px;max-width:1400px}}
.card{{border:1px solid #ccc;border-radius:8px;padding:12px;margin:16px 0}}
.card.done{{border-color:#2a7;background:#f4fbf7}}
img{{max-width:100%;border:1px solid #ddd}}
table{{border-collapse:collapse;margin:8px 0}} td{{padding:3px 8px;vertical-align:top}}
td.k{{color:#555;white-space:nowrap}} .gold{{font-weight:600}}
textarea{{width:100%;height:42px}} #bar{{position:sticky;top:0;background:#fff;padding:8px 0;border-bottom:1px solid #ccc}}
</style></head><body>
<div id="bar"><b>Kiểm đáp án TB729</b>: {n} dòng. Đã kiểm <span id="cnt">0</span>/{n}.
<button onclick="dl()">Tải kết quả (CSV)</button> <small>Kết quả lưu tạm trong trình duyệt; nhớ bấm tải khi xong.</small></div>
<p>Với mỗi dòng, so <b>ảnh gốc</b> với <b>bản chép</b>. Chọn:
<b>ĐÚNG</b> nếu tên phường/xã cũ và quận/huyện cũ (dòng in đậm) và phần địa chỉ mới khớp ảnh;
<b>SAI</b> nếu có chữ chép sai (ghi lại bản đúng vào ô ghi chú);
<b>KHÔNG RÕ</b> nếu ảnh không đọc được hoặc văn bản tự mâu thuẫn.</p>
{cards}
<script>
const KEY="{key}";
let st=JSON.parse(localStorage.getItem(KEY)||"{{}}");
function save(){{localStorage.setItem(KEY,JSON.stringify(st));
 let c=0;document.querySelectorAll(".card").forEach(e=>{{const r=st[e.id];const ok=r&&r.v;e.classList.toggle("done",!!ok);if(ok)c++;}});
 document.getElementById("cnt").textContent=c;}}
function setv(id,v){{st[id]=st[id]||{{}};st[id].v=v;save();}}
function setn(id,t){{st[id]=st[id]||{{}};st[id].n=t;save();}}
function dl(){{let rows=[["row_id","ket_qua","ghi_chu"]];
 document.querySelectorAll(".card").forEach(e=>{{const r=st[e.id]||{{}};rows.push([e.id,r.v||"",(r.n||"").replace(/"/g,'""')]);}});
 const csv="\\ufeff"+rows.map(r=>r.map(x=>'"'+x+'"').join(",")).join("\\n");
 const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([csv],{{type:"text/csv"}}));
 a.download="{fname}";a.click();}}
window.onload=()=>{{for(const id in st){{const r=st[id];
 if(r.v){{const el=document.querySelector(`input[name="${{id}}"][value="${{r.v}}"]`);if(el)el.checked=true;}}
 if(r.n){{const t=document.getElementById("n_"+id);if(t)t.value=r.n;}}}} save();}};
</script></body></html>"""

CARD = """<div class="card" id="{rid}"><div><b>{i}. {rid}</b> (trang {page})</div>
<img src="data:image/png;base64,{img}" alt="ảnh dòng {rid}">
<table>
<tr><td class="k">Đơn vị mới (cột trái)</td><td>{unit}</td></tr>
<tr><td class="k">Địa chỉ mới (bản chép)</td><td>{new}</td></tr>
<tr><td class="k">Địa chỉ cũ (bản chép)</td><td>{old}</td></tr>
<tr><td class="k">Đáp án máy rút ra</td><td class="gold">{gold}</td></tr>
</table>
<label><input type="radio" name="{rid}" value="DUNG" onchange="setv('{rid}','DUNG')"> ĐÚNG</label>
<label><input type="radio" name="{rid}" value="SAI" onchange="setv('{rid}','SAI')"> SAI</label>
<label><input type="radio" name="{rid}" value="KHONG_RO" onchange="setv('{rid}','KHONG_RO')"> KHÔNG RÕ</label>
<textarea id="n_{rid}" placeholder="Ghi chú / bản đúng nếu SAI" oninput="setn('{rid}',this.value)"></textarea></div>"""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    ap.add_argument("--ids-file", type=Path,
                    help="CSV with a row_id column: check these rows instead of the A14 answered rows (e.g. B1, report 54)")
    args = ap.parse_args()
    out = REPO / args.out_dir
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"refuse to overwrite {out}; choose a new --out-dir")

    cand = {r["row_id"]: r for r in read_csv(REPO / CANDIDATES)}
    for col in ("row_id", "page", "image_path", "bbox_normalized", "unit_col", "new_address_part", "old_address_part"):
        if col not in next(iter(cand.values())):
            raise SystemExit(f"missing column {col} in {CANDIDATES}")
    if args.ids_file:  # still blind: no answer shown, order by row_id
        ids = sorted({r["row_id"] for r in read_csv(REPO / args.ids_file)})
    else:
        ids = sorted(answered_rows(read_csv(REPO / A14_ROWS)))  # blind order: by row_id, no outcome shown
    table = L.T2Table.load(REPO / GAZETTEER_DIR)

    cards, sheet = [], []
    for i, rid in enumerate(ids, 1):
        r = cand[rid]
        g = X.parse_old_gold(table, r["old_address_part"])
        gold = f"{g.ward}, {g.district}" if g.ward else f"({g.status})"
        img = crop_row(REPO / r["image_path"], json.loads(r["bbox_normalized"]))
        cards.append(CARD.format(rid=rid, i=i, page=r["page"], img=base64.b64encode(img).decode(),
                                 unit=html.escape(r["unit_col"]), new=html.escape(r["new_address_part"]),
                                 old=html.escape(r["old_address_part"]), gold=html.escape(gold)))
        sheet.append({"row_id": rid, "page": r["page"], "gold_status": g.status, "gold_ward": g.ward,
                      "gold_district": g.district})

    out.mkdir(parents=True)
    (out / "review.html").write_text(PAGE.format(n=len(ids), cards="\n".join(cards), key=out.name,
                                                         fname=f"{out.name}_result.csv"), encoding="utf-8")
    with (out / "rows.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sheet[0]))
        w.writeheader()
        w.writerows(sheet)
    manifest = {"purpose": "P0 human gold check of TB729 rows answered by A14 systems (report 47)",
                "blind": "no system outcome shown; order by row_id",
                "rows": len(ids),
                "inputs": {str(CANDIDATES): sha256(REPO / CANDIDATES), str(A14_ROWS): sha256(REPO / A14_ROWS)},
                "outputs": {n: sha256(out / n) for n in ("review.html", "rows.csv")}}
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(ids)} rows -> {out / 'review.html'}")


if __name__ == "__main__":
    main()
