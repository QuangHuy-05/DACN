"""A15 stage 3: blind gold-check package for the owner (report 48, section 6).  Output only in data/interim.

Reads the check list written by `scripts/99_run_t2_bank_external.py --answers-only` (rows answered by any system
that may abstain, plus 20 random others) and shows, for each row, the source image next to the transcription and the
old unit the parser takes as gold.  It does NOT show which system answered, or whether an answer was right.

* S2 (VIB, text layer): the row is cropped from the page around the transcribed old address.
* S1 (Techcombank, scans): the whole page is shown (pages are rotated in the scan; the page has rotate buttons).

PyMuPDF is in the Windows Python only:  python scripts/100_prepare_bank_gold_check.py
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from src.evaluation import t2_external_bank as K  # noqa: E402
from src.evaluation import t2_lookup as L  # noqa: E402

BANK_DIR = Path("data/interim/annotation/sprint04/bank_branches_s4_v1")
RAW = Path("data/raw/bank_notices")
RAW_A19 = Path("data/raw/bank_notices_a19")
PDF = {
    "S1_TECHCOMBANK": RAW / "techcombank_qd0418_2025_appendix.pdf",
    "S2_VIB": RAW / "vib_25tinh_20250701_appendix.pdf",
    "V_VIETINBANK": RAW_A19 / "vietinbank_20250701_appendix.pdf",
    "S_SACOMBANK": RAW_A19 / "sacombank_20250717_appendix.pdf",
}
GAZETTEER_DIR = Path("data/processed/gazetteer/s3_v4_nso_dual_snapshot_release2")
OUT = BANK_DIR / "gold_check_v1"


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read_rows(p: Path) -> list[dict]:
    if not p.exists():
        raise SystemExit(f"missing {p}")
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


PAGE = """<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Kiểm đáp án A15</title>
<style>
body{{font-family:system-ui,sans-serif;margin:24px;max-width:1500px}}
.card{{border:1px solid #ccc;border-radius:8px;padding:12px;margin:16px 0}} .card.done{{border-color:#2a7;background:#f4fbf7}}
.img{{overflow:auto;max-height:720px;border:1px solid #ddd}} img{{max-width:100%;transition:transform .2s}}
table{{border-collapse:collapse;margin:8px 0}} td{{padding:3px 8px;vertical-align:top}} td.k{{color:#555;white-space:nowrap}}
.gold{{font-weight:600}} textarea{{width:100%;height:42px}}
#bar{{position:sticky;top:0;background:#fff;padding:8px 0;border-bottom:1px solid #ccc;z-index:2}}
</style></head><body>
<div id="bar"><b>Kiểm đáp án A15 (phụ lục ngân hàng)</b>: {n} dòng. Đã kiểm <span id="cnt">0</span>/{n}.
<button onclick="dl()">Tải kết quả (CSV)</button> <small>Kết quả lưu tạm trong trình duyệt; nhớ bấm tải khi xong.</small></div>
<p>Mỗi dòng: tìm dòng theo <b>STT</b> trên ảnh gốc, so với <b>bản chép</b>. Chọn <b>ĐÚNG</b> nếu cả hai cột địa chỉ khớp ảnh
(nhất là phường/xã, quận/huyện, tỉnh của địa chỉ cũ và phường/xã, tỉnh của địa chỉ mới); <b>SAI</b> nếu có chữ chép sai (ghi bản đúng
vào ô ghi chú); <b>KHÔNG RÕ</b> nếu ảnh không đọc được. Dòng in đậm là đơn vị cũ máy rút ra từ bản chép: nếu bản chép đúng mà dòng
in đậm sai ý văn bản, ghi vào ô ghi chú (vẫn chọn ĐÚNG). Ảnh Techcombank bị xoay: dùng nút xoay.</p>
{cards}
<script>
const KEY="{key}";let st=JSON.parse(localStorage.getItem(KEY)||"{{}}");
function save(){{localStorage.setItem(KEY,JSON.stringify(st));let c=0;document.querySelectorAll(".card").forEach(e=>{{const r=st[e.id];
 const ok=r&&r.v;e.classList.toggle("done",!!ok);if(ok)c++;}});document.getElementById("cnt").textContent=c;}}
function setv(id,v){{st[id]=st[id]||{{}};st[id].v=v;save();}} function setn(id,t){{st[id]=st[id]||{{}};st[id].n=t;save();}}
function rot(id,d){{const im=document.getElementById("im_"+id);const a=((parseInt(im.dataset.a||"0")+d)%360+360)%360;
 im.dataset.a=a;im.style.transform="rotate("+a+"deg)";}}
function dl(){{let rows=[["row_id","ket_qua","ghi_chu"]];document.querySelectorAll(".card").forEach(e=>{{const r=st[e.id]||{{}};
 rows.push([e.id,r.v||"",(r.n||"").replace(/"/g,'""')]);}});const csv="\\ufeff"+rows.map(r=>r.map(x=>'"'+x+'"').join(",")).join("\\n");
 const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([csv],{{type:"text/csv"}}));a.download="{fname}";a.click();}}
window.onload=()=>{{for(const id in st){{const r=st[id];if(r.v){{const el=document.querySelector(`input[name="${{id}}"][value="${{r.v}}"]`);
 if(el)el.checked=true;}}if(r.n){{const t=document.getElementById("n_"+id);if(t)t.value=r.n;}}}}save();}};
</script></body></html>"""

CARD = """<div class="card" id="{rid}"><div><b>{i}. {rid}</b> ({src}, trang {page}, STT {stt}, {unit})
{rot}</div><div class="img"><img id="im_{rid}" src="{img}" alt="ảnh {rid}"></div>
<table><tr><td class="k">Địa chỉ cũ (bản chép)</td><td>{old}</td></tr>
<tr><td class="k">Địa chỉ mới (bản chép)</td><td>{new}</td></tr>
<tr><td class="k">Đơn vị cũ máy rút ra</td><td class="gold">{gold}</td></tr>
<tr><td class="k">Phường mới máy rút ra</td><td>{neww}</td></tr></table>
<label><input type="radio" name="{rid}" value="DUNG" onchange="setv('{rid}','DUNG')"> ĐÚNG</label>
<label><input type="radio" name="{rid}" value="SAI" onchange="setv('{rid}','SAI')"> SAI</label>
<label><input type="radio" name="{rid}" value="KHONG_RO" onchange="setv('{rid}','KHONG_RO')"> KHÔNG RÕ</label>
<textarea id="n_{rid}" placeholder="Ghi chú / bản đúng nếu SAI" oninput="setn('{rid}',this.value)"></textarea></div>"""
ROT = ('<button onclick="rot(\'{rid}\',-90)">⟲ xoay</button> <button onclick="rot(\'{rid}\',90)">⟳ xoay</button> '
       '<button onclick="rot(\'{rid}\',180)">lộn ngược</button>')


def main() -> None:
    import fitz

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--bank-dir", type=Path, default=BANK_DIR)
    ap.add_argument("--out-dir", type=Path, default=OUT)
    ap.add_argument("--check-file", type=Path, default=None)
    ap.add_argument("--result-name", default="bank_gold_check_result.csv", help="file name of the downloaded result")
    args = ap.parse_args()
    bank_dir = args.bank_dir
    check_file = args.check_file or (bank_dir / "check_rows.csv")
    out = REPO / args.out_dir
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"refuse to overwrite {out}")
    (out / "img").mkdir(parents=True)
    cand = {r["row_id"]: r for r in read_rows(REPO / bank_dir / "candidates.csv")}
    check = read_rows(REPO / check_file)
    table = L.T2Table.load(REPO / GAZETTEER_DIR)
    used_sources = {r["source"] for r in cand.values()}
    docs = {k: fitz.open(REPO / p) for k, p in PDF.items() if k in used_sources}
    cards, done_pages = [], set()
    for i, c in enumerate(check, 1):
        r = cand[c["row_id"]]
        page = docs[r["source"]][int(r["page"]) - 1]
        if r["source"] == "S2_VIB":
            hits = page.search_for(r["old_text"][:28]) or page.search_for(r["new_text"][:28])
            if hits:
                y0 = max(0, hits[0].y0 - 14)
                clip = fitz.Rect(0, y0, page.rect.width, min(page.rect.height, y0 + 110))
            else:
                clip = page.rect
            name = f"img/{r['row_id']}.png"
            page.get_pixmap(matrix=fitz.Matrix(2, 2), clip=clip).save(out / name)
            rot = ""
        else:
            prefix = "tcb" if r["source"] == "S1_TECHCOMBANK" else r["source"].lower()
            name = f"img/{prefix}_page{int(r['page']):02d}.jpg"
            if name not in done_pages:
                page.get_pixmap(matrix=fitz.Matrix(1.6, 1.6)).save(out / name, jpg_quality=80)
                done_pages.add(name)
            rot = ROT.format(rid=r["row_id"])
        g, _ = K.parse_old_gold(table, r["old_text"])
        q, _ = K.new_query(r["new_text"])
        gold = ", ".join(x for x in (g.ward, g.district, g.province) if x) + ("" if g.status == "RESOLVED" else f" ({g.status})")
        cards.append(CARD.format(rid=r["row_id"], i=i, src=r["source"], page=r["page"], stt=html.escape(r["stt"]),
                                 unit=html.escape(r["unit_name"][:60]), rot=rot, img=name, old=html.escape(r["old_text"]),
                                 new=html.escape(r["new_text"]), gold=html.escape(gold or "—"),
                                 neww=html.escape(f"{q.ward}, {q.province}" if q.ward else "—")))
    (out / "review.html").write_text(PAGE.format(n=len(check), cards="\n".join(cards), key=f"{bank_dir.name}_{out.name}",
                                                 fname=args.result_name), encoding="utf-8")
    (out / "manifest.json").write_text(json.dumps({
        "purpose": "blind gold check", "rows": len(check), "blind": "no system outcome shown",
        "inputs": {str(bank_dir / "candidates.csv"): sha256(REPO / bank_dir / "candidates.csv"),
                   str(check_file): sha256(REPO / check_file)},
        "review_html_sha256": sha256(out / "review.html")}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(check)} rows -> {out / 'review.html'}")


if __name__ == "__main__":
    main()
