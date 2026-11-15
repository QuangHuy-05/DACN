"""Build a self-contained HTML dashboard tracking T2 new -> old experiments from t2_tracker.json.

Usage:
    python scripts/107_build_t2_tracker.py
    python scripts/107_build_t2_tracker.py --out docs/sprints/sprint_04/tracker/index.html
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = Path("docs/sprints/sprint_04/tracker/t2_tracker.json")
DEFAULT_OUTPUT = Path("docs/sprints/sprint_04/tracker/index.html")


def resolve_path(path_arg: Path) -> Path:
    return path_arg if path_arg.is_absolute() else (REPO_ROOT / path_arg)


def load_tracker_data(json_path: Path) -> dict:
    if not json_path.exists():
        raise FileNotFoundError(f"Tracker JSON not found: {json_path}")
    text = json_path.read_text(encoding="utf-8")
    data = json.loads(text)
    validate_tracker_data(data)
    return data


def validate_tracker_data(data: dict) -> None:
    required_top = ("schema_version", "title", "updated", "datasets", "packages", "failure_buckets", "plan", "weaknesses")
    for key in required_top:
        if key not in data:
            raise ValueError(f"Missing top-level key in tracker JSON: {key}")
    for pkg in data["packages"]:
        for req in ("id", "report", "verdict"):
            if req not in pkg or not str(pkg[req]).strip():
                raise ValueError(f"Package missing required field {req!r}: {pkg}")


def render_static_package_nos(data: dict) -> str:
    """Render static noscript/print fallback cards containing all package IDs and metadata."""
    cards: list[str] = []
    for pkg in data.get("packages", []):
        pkg_id = html.escape(str(pkg["id"]))
        date = html.escape(str(pkg.get("date", "")))
        report = html.escape(str(pkg["report"]))
        title = html.escape(str(pkg.get("title", "")))
        kind = html.escape(str(pkg.get("kind", "")))
        verdict = html.escape(str(pkg["verdict"]))
        weakness = html.escape(str(pkg.get("weakness", "")))
        cause = html.escape(str(pkg.get("cause", "")))
        cards.append(
            f'<article class="static-pkg-card" data-pkg-id="{pkg_id}" data-kind="{kind}">'
            f"<strong>{pkg_id}</strong> ({date}, Báo cáo {report}) — {title} [{verdict}] "
            f"| Điểm yếu: {weakness} | Nguyên nhân: {cause}"
            f"</article>"
        )
    return "\n".join(cards)


def build_html(data: dict) -> str:
    # Ensure embedded JSON cannot close the script tag or leak forbidden paths
    raw_json = json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/")
    if "data/interim" in raw_json:
        raise ValueError("Tracker JSON must not reference data/interim")

    title_escaped = html.escape(str(data.get("title", "T2 mới → cũ: bảng theo dõi")))
    updated_escaped = html.escape(str(data.get("updated", "")))
    note_escaped = html.escape(str(data.get("note", "")))
    static_cards = render_static_package_nos(data)

    html_doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title_escaped}</title>
<style>
  :root {{
    --bg: #f8fafc;
    --surface: #ffffff;
    --surface-alt: #f1f5f9;
    --border: #cbd5e1;
    --border-light: #e2e8f0;
    --text: #0f172a;
    --text-muted: #475569;
    --navy: #0f2b46;
    --green: #16a34a;
    --green-bg: #dcfce7;
    --green-text: #166534;
    --red: #dc2626;
    --red-bg: #fee2e2;
    --red-text: #991b1b;
    --blue: #2563eb;
    --blue-bg: #dbeafe;
    --blue-text: #1e40af;
    --amber: #d97706;
    --amber-bg: #fef3c7;
    --amber-text: #92400e;
    --gray: #94a3b8;
    --gray-bg: #e2e8f0;
    --gray-text: #334155;
    --purple: #7c3aed;
    --purple-bg: #ede9fe;
    --purple-text: #5b21b6;
  }}

  * {{
    box-sizing: border-box;
  }}

  body {{
    margin: 0;
    padding: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.5;
    font-size: 14px;
  }}

  .container {{
    max-width: 1320px;
    margin: 0 auto;
    padding: 20px 24px 48px;
  }}

  header.page-header {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-top: 4px solid var(--navy);
    border-radius: 8px;
    padding: 18px 22px;
    margin-bottom: 16px;
  }}

  .header-top {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: baseline;
    gap: 12px;
  }}

  h1 {{
    margin: 0;
    font-size: 22px;
    color: var(--navy);
  }}

  .updated-badge {{
    display: inline-block;
    background: var(--surface-alt);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 4px 10px;
    font-weight: 600;
    font-size: 13px;
    color: var(--text);
  }}

  .fixed-notice {{
    margin-top: 12px;
    padding: 10px 14px;
    background: var(--amber-bg);
    border-left: 4px solid var(--amber);
    color: var(--amber-text);
    font-weight: 600;
    border-radius: 4px;
  }}

  .header-note {{
    margin: 8px 0 0;
    color: var(--text-muted);
    font-size: 13px;
  }}

  .legend-bar {{
    display: flex;
    flex-wrap: wrap;
    gap: 16px;
    align-items: center;
    margin-top: 12px;
    padding-top: 10px;
    border-top: 1px solid var(--border-light);
    font-size: 13px;
  }}

  .legend-item {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }}

  .swatch {{
    width: 13px;
    height: 13px;
    border-radius: 3px;
    display: inline-block;
  }}

  .swatch.correct {{ background: var(--green); }}
  .swatch.error {{ background: var(--red); }}
  .swatch.set {{ background: var(--blue); }}
  .swatch.abstain {{ background: var(--gray); }}

  section.panel {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 18px 20px;
    margin-bottom: 18px;
    page-break-inside: avoid;
  }}

  .panel-header {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    margin-bottom: 14px;
    padding-bottom: 8px;
    border-bottom: 1px solid var(--border-light);
  }}

  .panel-header h2 {{
    margin: 0;
    font-size: 17px;
    color: var(--navy);
  }}

  .panel-subtitle {{
    color: var(--text-muted);
    font-size: 13px;
    margin: 0;
  }}

  .filter-group {{
    display: inline-flex;
    flex-wrap: wrap;
    gap: 6px;
  }}

  .filter-btn {{
    background: var(--surface-alt);
    border: 1px solid var(--border);
    color: var(--text);
    padding: 5px 11px;
    border-radius: 6px;
    font-size: 13px;
    cursor: pointer;
    font-weight: 500;
  }}

  .filter-btn.active {{
    background: var(--navy);
    color: #ffffff;
    border-color: var(--navy);
  }}

  .has-tip {{
    border-bottom: 1px dotted var(--text-muted);
    cursor: help;
  }}

  /* Datasets overview */
  .datasets-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
    gap: 12px;
    margin-bottom: 16px;
  }}

  .ds-card {{
    background: var(--surface-alt);
    border: 1px solid var(--border-light);
    border-radius: 6px;
    padding: 10px 12px;
  }}

  .ds-card-title {{
    font-weight: 700;
    color: var(--navy);
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
  }}

  .ds-meta {{
    font-size: 12.5px;
    color: var(--text-muted);
    margin-top: 4px;
  }}

  /* Timeline cards */
  .timeline-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(295px, 1fr));
    gap: 12px;
  }}

  .pkg-card {{
    border: 1px solid var(--border);
    border-radius: 7px;
    padding: 12px 14px;
    background: var(--surface);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 8px;
  }}

  .pkg-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
  }}

  .pkg-id {{
    font-weight: 700;
    font-size: 15px;
    color: var(--navy);
  }}

  .pkg-date {{
    font-size: 12px;
    color: var(--text-muted);
  }}

  .pkg-title {{
    font-weight: 600;
    margin: 2px 0;
  }}

  .badge {{
    display: inline-block;
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 11.5px;
    font-weight: 700;
    white-space: nowrap;
  }}

  .badge-green {{ background: var(--green-bg); color: var(--green-text); }}
  .badge-red {{ background: var(--red-bg); color: var(--red-text); }}
  .badge-amber {{ background: var(--amber-bg); color: var(--amber-text); }}
  .badge-blue {{ background: var(--blue-bg); color: var(--blue-text); }}
  .badge-gray {{ background: var(--gray-bg); color: var(--gray-text); }}
  .badge-purple {{ background: var(--purple-bg); color: var(--purple-text); }}

  .pkg-detail {{
    font-size: 12.5px;
    color: var(--text);
    background: var(--surface-alt);
    padding: 7px 9px;
    border-radius: 5px;
  }}

  .pkg-detail div + div {{
    margin-top: 4px;
  }}

  .pkg-results-mini {{
    font-size: 12px;
    color: var(--text-muted);
    border-top: 1px dashed var(--border);
    padding-top: 6px;
  }}

  /* Tables */
  table.data-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
  }}

  table.data-table th,
  table.data-table td {{
    border: 1px solid var(--border-light);
    padding: 8px 10px;
    text-align: left;
    vertical-align: middle;
  }}

  table.data-table th {{
    background: var(--surface-alt);
    color: var(--navy);
    font-weight: 600;
  }}

  table.data-table td.num,
  table.data-table th.num {{
    text-align: right;
    font-variant-numeric: tabular-nums;
  }}

  /* Stacked horizontal bar */
  .stacked-bar-wrap {{
    min-width: 210px;
  }}

  .stacked-bar {{
    display: flex;
    width: 100%;
    height: 18px;
    border-radius: 4px;
    overflow: hidden;
    background: var(--gray-bg);
    border: 1px solid var(--border);
  }}

  .bar-seg {{
    height: 100%;
    display: inline-block;
  }}

  .bar-seg.correct {{ background: var(--green); }}
  .bar-seg.error {{ background: var(--red); }}
  .bar-seg.set {{ background: var(--blue); }}
  .bar-seg.abstain {{ background: var(--gray); }}

  .bar-caption {{
    font-size: 11.5px;
    color: var(--text-muted);
    margin-top: 3px;
    display: flex;
    justify-content: space-between;
  }}

  /* Risk-coverage & Failure buckets layout */
  .two-col {{
    display: grid;
    grid-template-columns: 1.15fr 1fr;
    gap: 18px;
  }}

  @media (max-width: 980px) {{
    .two-col {{
      grid-template-columns: 1fr;
    }}
  }}

  .svg-container {{
    width: 100%;
    overflow-x: auto;
    background: #ffffff;
    border: 1px solid var(--border-light);
    border-radius: 6px;
    padding: 8px;
  }}

  /* Failure bucket bars */
  .fb-row {{
    margin-bottom: 14px;
  }}

  .fb-header {{
    display: flex;
    justify-content: space-between;
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 4px;
  }}

  .fb-bar {{
    display: flex;
    height: 24px;
    border-radius: 4px;
    overflow: hidden;
    border: 1px solid var(--border);
  }}

  .fb-legend {{
    display: flex;
    flex-wrap: wrap;
    gap: 10px 16px;
    margin-top: 12px;
    font-size: 12.5px;
  }}

  /* Criteria cards */
  .criteria-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 12px;
  }}

  .crit-card {{
    border: 1px solid var(--border);
    border-radius: 7px;
    padding: 12px 14px;
    background: var(--surface-alt);
  }}

  .crit-value {{
    font-size: 22px;
    font-weight: 700;
    margin: 6px 0 4px;
    font-variant-numeric: tabular-nums;
  }}

  /* Kanban */
  .kanban-board {{
    display: grid;
    grid-template-columns: repeat(5, minmax(190px, 1fr));
    gap: 10px;
    overflow-x: auto;
  }}

  .kanban-col {{
    background: var(--surface-alt);
    border: 1px solid var(--border-light);
    border-radius: 6px;
    padding: 10px;
    min-height: 160px;
  }}

  .kanban-col-header {{
    font-weight: 700;
    font-size: 12.5px;
    color: var(--navy);
    margin-bottom: 8px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}

  .kanban-item {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 5px;
    padding: 8px 10px;
    margin-bottom: 8px;
    font-size: 12.5px;
  }}

  .kanban-item-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 4px;
    margin-bottom: 4px;
  }}

  .perm-tag {{
    background: var(--red-bg);
    color: var(--red-text);
    border: 1px solid #fca5a5;
    padding: 1px 6px;
    border-radius: 4px;
    font-size: 11px;
    font-weight: 700;
  }}

  .sr-only-static {{
    display: none;
  }}

  @media print {{
    body {{
      background: #ffffff;
      font-size: 12px;
    }}
    .container {{
      max-width: 100%;
      padding: 0;
    }}
    section.panel {{
      break-inside: avoid;
      border-color: #94a3b8;
    }}
    .filter-group {{
      display: none;
    }}
  }}
</style>
</head>
<body>
<div class="container">
  <header class="page-header">
    <div class="header-top">
      <h1 id="page-title">{title_escaped}</h1>
      <span class="updated-badge has-tip" title="Ngày cập nhật của t2_tracker.json (schema v{int(data.get('schema_version', 1))})">
        Cập nhật: <span id="updated-date">{updated_escaped}</span>
      </span>
    </div>
    <div class="fixed-notice">
      Ghi chú cố định: A15, TB729, A19 nay là tập phát triển; chỉ tập dự trữ là kiểm tra ngoài.
    </div>
    <p class="header-note">{note_escaped}</p>
    <div class="legend-bar">
      <strong>Quy ước màu:</strong>
      <span class="legend-item"><span class="swatch correct"></span> Đúng (xanh lá)</span>
      <span class="legend-item"><span class="swatch error"></span> Sai (đỏ)</span>
      <span class="legend-item"><span class="swatch set"></span> Trả lời dạng tập (xanh dương)</span>
      <span class="legend-item"><span class="swatch abstain"></span> Từ chối / chưa trả lời (xám)</span>
      <span style="margin-left:auto;color:var(--text-muted);">Rê chuột vào bất kỳ số nào để xem báo cáo nguồn và mã gói.</span>
    </div>
  </header>

  <!-- Tập dữ liệu -->
  <section class="panel" id="sec-datasets">
    <div class="panel-header">
      <div>
        <h2>Tổng quan các tập dữ liệu T2 mới → cũ</h2>
        <p class="panel-subtitle">Vai trò hiện hành, số dòng, số cụm phường mới và độ chính xác của DEFAULT-MAIN.</p>
      </div>
    </div>
    <div id="datasets-container" class="datasets-grid"></div>
  </section>

  <!-- 1. Dòng thời gian các gói -->
  <section class="panel" id="sec-timeline">
    <div class="panel-header">
      <div>
        <h2>1. Dòng thời gian các gói (WP1 → A20)</h2>
        <p class="panel-subtitle">Mỗi thẻ gồm ngày, tiêu đề, kết luận (verdict), điểm yếu và nguyên nhân gốc.</p>
      </div>
      <div class="filter-group" id="timeline-filters">
        <button type="button" class="filter-btn active" data-kind="all">Tất cả</button>
        <button type="button" class="filter-btn" data-kind="method">Phương pháp (method)</button>
        <button type="button" class="filter-btn" data-kind="evaluation">Đánh giá ngoài (evaluation)</button>
        <button type="button" class="filter-btn" data-kind="baseline">Cơ sở (baseline)</button>
      </div>
    </div>
    <div id="timeline-container" class="timeline-grid"></div>
    <div class="sr-only-static" aria-hidden="true">
      {static_cards}
    </div>
  </section>

  <!-- 2. Bảng so sánh hệ theo tập dữ liệu -->
  <section class="panel" id="sec-comparison">
    <div class="panel-header">
      <div>
        <h2>2. Bảng so sánh hệ theo tập dữ liệu</h2>
        <p class="panel-subtitle">Thanh xếp chồng Đúng / Sai / Tập / Từ chối; độ chính xác khi trả lời = correct / answered; độ phủ và độ phủ thông tin.</p>
      </div>
      <div class="filter-group" id="dataset-tabs">
        <button type="button" class="filter-btn active" data-ds="A19">A19 (536 dòng)</button>
        <button type="button" class="filter-btn" data-ds="A15">A15 (331 dòng)</button>
        <button type="button" class="filter-btn" data-ds="TB729">TB729 (188 dòng)</button>
        <button type="button" class="filter-btn" data-ds="DATA07">DATA07 (600 dòng)</button>
        <button type="button" class="filter-btn" data-ds="ALL">Tất cả tập</button>
      </div>
    </div>
    <div id="comparison-container"></div>
  </section>

  <!-- 3 & 4. Biểu đồ risk-coverage và Phân rã lý do thất bại -->
  <div class="two-col">
    <section class="panel" id="sec-risk-coverage">
      <div class="panel-header">
        <div>
          <h2>3. Biểu đồ Risk – Coverage</h2>
          <p class="panel-subtitle">Trục X = độ phủ đơn (coverage); trục Y = tỷ lệ lỗi trong câu trả lời (errors / answered). Hình dạng theo tập dữ liệu.</p>
        </div>
      </div>
      <div id="risk-coverage-container" class="svg-container"></div>
    </section>

    <section class="panel" id="sec-failure-buckets">
      <div class="panel-header">
        <div>
          <h2>4. Phân rã lý do thất bại (Failure Buckets)</h2>
          <p class="panel-subtitle">Cột 100% xếp chồng theo từng tập dữ liệu.</p>
        </div>
      </div>
      <div id="failure-buckets-container"></div>
      <div class="fixed-notice" style="margin-top:12px;font-weight:500;font-size:12.5px;">
        <strong>Ghi chú quan trọng:</strong> A15 chỉ thống kê các nhóm từ chối (không cộng đủ 331 dòng), và mỗi tập đang báo theo một hệ khác nhau
        (<code>DATA07</code>: INDEX+GEOM A8–A12; <code>TB729</code>: INDEX+GEOM; <code>A15</code>: INDEX+GEOM A17; <code>A19</code>: VOTE-AXIS+B1 full).
      </div>
    </section>
  </div>

  <!-- 5 & 8. Ma trận điểm yếu W1-W7 và Kiểm đáp án người -->
  <div class="two-col">
    <section class="panel" id="sec-weaknesses">
      <div class="panel-header">
        <div>
          <h2>5. Ma trận điểm yếu W1–W7</h2>
          <p class="panel-subtitle">Heatmap theo tỷ lệ dòng bị ảnh hưởng (share) trên từng tập; ô trống ghi "chưa đo".</p>
        </div>
      </div>
      <div id="weaknesses-container"></div>
    </section>

    <section class="panel" id="sec-gold-check">
      <div class="panel-header">
        <div>
          <h2>8. Kiểm đáp án người (Blind Gold Check)</h2>
          <p class="panel-subtitle">Tổng hợp kết quả người kiểm mù trên các gói đánh giá ngoài.</p>
        </div>
      </div>
      <div id="gold-check-container"></div>
    </section>
  </div>

  <!-- 6. Tiêu chí A19 -->
  <section class="panel" id="sec-a19-criteria">
    <div class="panel-header">
      <div>
        <h2>6. Tiêu chí đánh giá gói A19 (H-A19-1..4)</h2>
        <p class="panel-subtitle">Đối chiếu kết quả hệ chính VOTE-AXIS+B1 trên Ngân hàng 2 (báo cáo 58) với ngưỡng khai báo trước.</p>
      </div>
    </div>
    <div id="criteria-container" class="criteria-grid"></div>
  </section>

  <!-- 7. Kế hoạch X0-X8 và FINAL -->
  <section class="panel" id="sec-plan">
    <div class="panel-header">
      <div>
        <h2>7. Kế hoạch thử nghiệm tiếp theo (X0–X8 và FINAL)</h2>
        <p class="panel-subtitle">Bảng Kanban theo trạng thái (PROPOSED / WAITING_PERMISSION / RUNNING / DONE / NEGATIVE), nhóm theo phase và đánh dấu mục cần xin phép.</p>
      </div>
    </div>
    <div id="kanban-container" class="kanban-board"></div>
  </section>
</div>

<script id="tracker-data" type="application/json">
{raw_json}
</script>
<script>
(function () {{
  "use strict";

  const dataEl = document.getElementById("tracker-data");
  const DATA = JSON.parse(dataEl.textContent);

  const dsById = {{}};
  (DATA.datasets || []).forEach(function (d) {{
    dsById[d.id] = d;
  }});

  function esc(val) {{
    if (val === null || val === undefined) return "";
    return String(val)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }}

  function fmtPct(ratio, digits) {{
    if (ratio === null || ratio === undefined || isNaN(ratio)) return "—";
    const d = digits === undefined ? 1 : digits;
    return (ratio * 100).toFixed(d).replace(".", ",") + "%";
  }}

  function fmtDec(val, digits) {{
    if (val === null || val === undefined || isNaN(val)) return "—";
    const d = digits === undefined ? 3 : digits;
    return Number(val).toFixed(d).replace(".", ",");
  }}

  function fmtInt(val) {{
    if (val === null || val === undefined || isNaN(val)) return "—";
    return Number(val).toLocaleString("vi-VN");
  }}

  function tipAttr(report, pkgId, extra) {{
    const parts = [];
    if (report) parts.push("Nguồn: báo cáo " + report);
    if (pkgId) parts.push("gói " + pkgId);
    if (extra) parts.push(extra);
    return ' class="has-tip" title="' + esc(parts.join(" | ")) + '"';
  }}

  function verdictBadgeClass(verdict) {{
    const v = String(verdict || "").toUpperCase();
    if (v === "SUPPORTED" || v === "SUPPORTED_ON_DEV" || v === "PASS") return "badge-green";
    if (v === "NEGATIVE" || v === "FAIL") return "badge-red";
    if (v.indexOf("PASS") !== -1 || v === "PARTLY_SUPPORTED" || v === "MIXED" || v === "SMALL_GAIN") return "badge-amber";
    if (v === "UNDERPOWERED") return "badge-purple";
    if (v === "BASELINE") return "badge-gray";
    return "badge-blue";
  }}

  function kindLabel(kind) {{
    if (kind === "method") return "Phương pháp";
    if (kind === "evaluation") return "Đánh giá ngoài";
    if (kind === "baseline") return "Cơ sở";
    return kind || "";
  }}

  // 0. Render datasets overview
  function renderDatasets() {{
    const container = document.getElementById("datasets-container");
    const roleMap = {{
      selection: "Chọn tham số (Selection)",
      dev: "Phát triển (Dev)",
      planned_test: "Kiểm tra ngoài dự trữ (Planned Test)"
    }};
    const htmlParts = (DATA.datasets || []).map(function (ds) {{
      const rep = ds.source;
      const pkg = ds.used_by || ds.id;
      const rowsText = ds.rows !== undefined
        ? '<span' + tipAttr(rep, pkg, "Số dòng chính thức") + ">" + fmtInt(ds.rows) + " dòng</span>"
        : '<span' + tipAttr(rep, pkg, "Số dòng ước lượng") + ">~" + fmtInt(ds.rows_estimated) + " dòng (ước lượng)</span>";
      const clustersText = ds.clusters !== undefined
        ? ' · <span' + tipAttr(rep, pkg, "Số cụm phường mới") + ">" + fmtInt(ds.clusters) + " cụm</span>"
        : "";
      const defAcc = ds.default_main_acc !== undefined
        ? '<div class="ds-meta">DEFAULT-MAIN: <strong' + tipAttr(rep, pkg, "Độ chính xác DEFAULT-MAIN") + ">" +
          fmtDec(ds.default_main_acc, 3) + " (" + fmtPct(ds.default_main_acc, 1) + ")</strong></div>"
        : "";
      const note = ds.note ? '<div class="ds-meta"><em>' + esc(ds.note) + "</em></div>" : "";
      const badgeCls = ds.role === "planned_test" ? "badge-green" : (ds.role === "dev" ? "badge-blue" : "badge-gray");
      return (
        '<div class="ds-card">' +
          '<div class="ds-card-title">' +
            "<span>" + esc(ds.id) + " — " + esc(ds.name) + "</span>" +
            '<span class="badge ' + badgeCls + '">' + esc(roleMap[ds.role] || ds.role) + "</span>" +
          "</div>" +
          '<div class="ds-meta">' + rowsText + clustersText + " · Nhãn: " + esc(ds.label_source || "—") + "</div>" +
          defAcc +
          note +
        "</div>"
      );
    }});
    container.innerHTML = htmlParts.join("");
  }}

  // 1. Render timeline
  function renderTimeline(activeKind) {{
    const container = document.getElementById("timeline-container");
    const pkgs = (DATA.packages || []).filter(function (p) {{
      return !activeKind || activeKind === "all" || p.kind === activeKind;
    }});
    const cards = pkgs.map(function (p) {{
      const resLines = (p.results || []).map(function (r) {{
        const parts = ["<strong>" + esc(r.dataset) + " / " + esc(r.system) + "</strong>:"];
        if (r.answered !== undefined && r.correct !== undefined) {{
          const acc = r.answered > 0 ? (r.correct / r.answered) : null;
          parts.push(
            '<span' + tipAttr(p.report, p.id, "Đúng / trả lời đơn") + ">" +
            fmtInt(r.correct) + "/" + fmtInt(r.answered) +
            (acc !== null ? " (" + fmtPct(acc, 1) + ")" : "") +
            "</span>"
          );
        }}
        if (r.errors !== undefined) {{
          parts.push('<span' + tipAttr(p.report, p.id, "Số lỗi im lặng") + ">lỗi " + fmtInt(r.errors) + "</span>");
        }}
        if (r.coverage !== undefined) {{
          parts.push('<span' + tipAttr(p.report, p.id, "Độ phủ đơn") + ">phủ " + fmtDec(r.coverage, 3) + "</span>");
        }}
        if (r.set_rows !== undefined) {{
          parts.push(
            '<span' + tipAttr(p.report, p.id, "Trả lời dạng tập (chứa đáp án / tổng tập)") + ">tập " +
            fmtInt(r.set_hits) + "/" + fmtInt(r.set_rows) + "</span>"
          );
        }}
        if (r.info_coverage !== undefined) {{
          parts.push(
            '<span' + tipAttr(p.report, p.id, "Độ phủ thông tin = (đơn + tập) / số dòng") + ">phủ TT " +
            fmtDec(r.info_coverage, 3) + "</span>"
          );
        }}
        return "<div>" + parts.join(" · ") + "</div>";
      }}).join("");

      const gcLine = p.gold_check
        ? '<div style="margin-top:4px;color:var(--green-text);font-weight:600;"' +
          tipAttr(p.report, p.id, "Kiểm mù đáp án bởi người") +
          ">Kiểm đáp án: " + fmtInt(p.gold_check.correct) + "/" + fmtInt(p.gold_check.checked) + " đúng</div>"
        : "";

      return (
        '<article class="pkg-card" data-pkg-id="' + esc(p.id) + '" data-kind="' + esc(p.kind) + '">' +
          "<div>" +
            '<div class="pkg-top">' +
              '<div><span class="pkg-id">' + esc(p.id) + '</span> <span class="pkg-date" ' +
                tipAttr(p.report, p.id, "Báo cáo số " + p.report) + ">(" + esc(p.date) + " · BC " + esc(p.report) + ")</span></div>" +
              '<span class="badge ' + verdictBadgeClass(p.verdict) + '"' + tipAttr(p.report, p.id, "Loại: " + kindLabel(p.kind)) + ">" +
                esc(p.verdict) +
              "</span>" +
            "</div>" +
            '<div class="pkg-title">' + esc(p.title) + "</div>" +
            '<div class="pkg-detail">' +
              "<div><strong>Điểm yếu:</strong> " + esc(p.weakness || "—") + "</div>" +
              "<div><strong>Nguyên nhân:</strong> " + esc(p.cause || "—") + "</div>" +
            "</div>" +
          "</div>" +
          '<div class="pkg-results-mini">' +
            (resLines || "<div><em>Không có bảng điểm mới (xem báo cáo " + esc(p.report) + ")</em></div>") +
            gcLine +
          "</div>" +
        "</article>"
      );
    }});
    container.innerHTML = cards.join("");
  }}

  // 2. Render system comparison table by dataset
  function renderComparison(selectedDs) {{
    const container = document.getElementById("comparison-container");
    const rows = [];
    (DATA.packages || []).forEach(function (pkg) {{
      (pkg.results || []).forEach(function (r) {{
        if (selectedDs === "ALL" || r.dataset === selectedDs) {{
          rows.push({{ pkg: pkg, res: r }});
        }}
      }});
    }});

    if (!rows.length) {{
      container.innerHTML = "<p>Không có dữ liệu cho tập đã chọn.</p>";
      return;
    }}

    const trs = rows.map(function (item) {{
      const p = item.pkg;
      const r = item.res;
      const ds = dsById[r.dataset] || {{}};
      const totalRows = ds.rows || null;

      const answered = r.answered !== undefined ? r.answered : null;
      const correct = r.correct !== undefined ? r.correct : null;
      const errors = r.errors !== undefined ? r.errors : null;
      const setRows = r.set_rows !== undefined ? r.set_rows : null;
      const setHits = r.set_hits !== undefined ? r.set_hits : null;

      const acc = (answered !== null && answered > 0 && correct !== null) ? (correct / answered) : null;
      const cov = r.coverage !== undefined ? r.coverage : ((answered !== null && totalRows) ? (answered / totalRows) : null);
      const setContain = (setRows !== null && setRows > 0 && setHits !== null) ? (setHits / setRows) : null;
      const infoCov = r.info_coverage !== undefined
        ? r.info_coverage
        : ((answered !== null && setRows !== null && totalRows) ? ((answered + setRows) / totalRows) : null);

      // Bar percentages
      let correctPct = 0;
      let errorPct = 0;
      let setPct = 0;
      let abstainPct = 100;
      const denom = totalRows || answered || 1;
      if (correct !== null) correctPct = Math.max(0, Math.min(100, (correct / denom) * 100));
      if (errors !== null) errorPct = Math.max(0, Math.min(100, (errors / denom) * 100));
      if (setRows !== null && totalRows) setPct = Math.max(0, Math.min(100, (setRows / denom) * 100));
      abstainPct = Math.max(0, 100 - correctPct - errorPct - setPct);

      const abstainedCount = (totalRows !== null && answered !== null)
        ? (totalRows - answered - (setRows || 0))
        : null;

      const ciText = r.acc_ci
        ? ' <small class="has-tip" title="Khoảng tin cậy 95% (báo cáo ' + esc(p.report) + ', gói ' + esc(p.id) + ')">[' +
          fmtDec(r.acc_ci[0], 3) + "; " + fmtDec(r.acc_ci[1], 3) + "]</small>"
        : "";

      return (
        "<tr>" +
          "<td><strong>" + esc(r.dataset) + "</strong>" + (totalRows ? " <small>(" + fmtInt(totalRows) + ")</small>" : "") + "</td>" +
          '<td><span class="badge ' + verdictBadgeClass(p.verdict) + '"' + tipAttr(p.report, p.id, p.title) + ">" +
            esc(p.id) + "</span> <small>BC " + esc(p.report) + "</small></td>" +
          "<td><strong>" + esc(r.system) + "</strong></td>" +
          '<td class="stacked-bar-wrap">' +
            '<div class="stacked-bar"' + tipAttr(p.report, p.id, "Đúng / Sai / Tập / Từ chối") + ">" +
              '<span class="bar-seg correct" style="width:' + correctPct.toFixed(2) + '%"></span>' +
              '<span class="bar-seg error" style="width:' + errorPct.toFixed(2) + '%"></span>' +
              '<span class="bar-seg set" style="width:' + setPct.toFixed(2) + '%"></span>' +
              '<span class="bar-seg abstain" style="width:' + abstainPct.toFixed(2) + '%"></span>' +
            "</div>" +
            '<div class="bar-caption">' +
              '<span style="color:var(--green-text)">Đúng: ' + fmtInt(correct) + "</span>" +
              '<span style="color:var(--red-text)">Sai: ' + fmtInt(errors) + "</span>" +
              (setRows !== null ? '<span style="color:var(--blue-text)">Tập: ' + fmtInt(setRows) + "</span>" : "") +
              '<span>Từ chối: ' + (abstainedCount !== null ? fmtInt(abstainedCount) : "—") + "</span>" +
            "</div>" +
          "</td>" +
          '<td class="num"><span' + tipAttr(p.report, p.id, "Số dòng trả lời đơn") + ">" + fmtInt(answered) + "</span></td>" +
          '<td class="num"><span' + tipAttr(p.report, p.id, "Độ chính xác đơn = correct / answered") + ">" +
            (acc !== null ? ("<strong>" + fmtDec(acc, 3) + "</strong> (" + fmtPct(acc, 1) + ")") : "—") +
          "</span>" + ciText + "</td>" +
          '<td class="num"><span' + tipAttr(p.report, p.id, "Độ phủ đơn") + ">" +
            (cov !== null ? (fmtDec(cov, 3) + " (" + fmtPct(cov, 1) + ")") : "—") +
          "</span></td>" +
          '<td class="num"><span' + tipAttr(p.report, p.id, "Tập chứa đáp án = set_hits / set_rows") + ">" +
            (setRows !== null
              ? (fmtInt(setHits) + "/" + fmtInt(setRows) + (setContain !== null ? " (" + fmtPct(setContain, 1) + ")" : ""))
              : "—") +
          "</span></td>" +
          '<td class="num"><span' + tipAttr(p.report, p.id, "Độ phủ thông tin = (đơn + tập) / số dòng") + ">" +
            (infoCov !== null ? ("<strong>" + fmtDec(infoCov, 3) + "</strong> (" + fmtPct(infoCov, 1) + ")") : "—") +
          "</span></td>" +
        "</tr>"
      );
    }}).join("");

    container.innerHTML =
      '<table class="data-table">' +
        "<thead><tr>" +
          "<th>Tập</th>" +
          "<th>Gói (BC)</th>" +
          "<th>Hệ thống</th>" +
          "<th>Phân bố Đúng / Sai / Tập / Từ chối</th>" +
          '<th class="num">Trả lời đơn</th>' +
          '<th class="num">Độ chính xác khi trả lời</th>' +
          '<th class="num">Độ phủ đơn</th>' +
          '<th class="num">Tập chứa đáp án</th>' +
          '<th class="num">Độ phủ thông tin</th>' +
        "</tr></thead>" +
        "<tbody>" + trs + "</tbody>" +
      "</table>";
  }}

  // 3. Render SVG Risk-Coverage scatter plot
  function renderRiskCoverage() {{
    const container = document.getElementById("risk-coverage-container");
    const points = [];
    (DATA.packages || []).forEach(function (pkg) {{
      (pkg.results || []).forEach(function (r) {{
        const ds = dsById[r.dataset] || {{}};
        const totalRows = ds.rows || null;
        const cov = r.coverage !== undefined
          ? r.coverage
          : ((r.answered !== undefined && totalRows) ? (r.answered / totalRows) : null);
        const risk = (r.answered !== undefined && r.answered > 0 && r.errors !== undefined)
          ? (r.errors / r.answered)
          : null;
        if (cov !== null && risk !== null) {{
          points.push({{
            dataset: r.dataset,
            system: r.system,
            pkgId: pkg.id,
            report: pkg.report,
            coverage: cov,
            risk: risk,
            answered: r.answered,
            correct: r.correct,
            errors: r.errors
          }});
        }}
      }});
    }});

    const W = 580;
    const H = 320;
    const padL = 56;
    const padR = 24;
    const padT = 22;
    const padB = 46;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;

    function xPos(cov) {{
      return padL + Math.max(0, Math.min(1, cov)) * plotW;
    }}
    function yPos(risk) {{
      return padT + (1 - Math.max(0, Math.min(1, risk))) * plotH;
    }}

    const dsColor = {{
      DATA07: "#2563eb",
      TB729: "#d97706",
      A15: "#7c3aed",
      A19: "#16a34a"
    }};

    let gridSvg = "";
    [0, 0.2, 0.4, 0.6, 0.8, 1.0].forEach(function (v) {{
      const x = xPos(v);
      const y = yPos(v);
      gridSvg +=
        '<line x1="' + x + '" y1="' + padT + '" x2="' + x + '" y2="' + (padT + plotH) + '" stroke="#e2e8f0" stroke-width="1"/>' +
        '<text x="' + x + '" y="' + (padT + plotH + 16) + '" text-anchor="middle" font-size="11" fill="#475569">' + fmtDec(v, 1) + "</text>" +
        '<line x1="' + padL + '" y1="' + y + '" x2="' + (padL + plotW) + '" y2="' + y + '" stroke="#e2e8f0" stroke-width="1"/>' +
        '<text x="' + (padL - 8) + '" y="' + (y + 4) + '" text-anchor="end" font-size="11" fill="#475569">' + fmtDec(v, 1) + "</text>";
    }});

    // Risk <= 0.10 reference line
    const yRisk10 = yPos(0.10);
    gridSvg +=
      '<line x1="' + padL + '" y1="' + yRisk10 + '" x2="' + (padL + plotW) + '" y2="' + yRisk10 +
      '" stroke="#16a34a" stroke-dasharray="4,3" stroke-width="1.2"/>' +
      '<text x="' + (padL + plotW - 4) + '" y="' + (yRisk10 - 5) +
      '" text-anchor="end" font-size="10.5" fill="#166534">Ngưỡng rủi ro 10%</text>';

    const shapesSvg = points.map(function (pt) {{
      const cx = xPos(pt.coverage);
      const cy = yPos(pt.risk);
      const color = dsColor[pt.dataset] || "#334155";
      const tip =
        pt.dataset + " — " + pt.system +
        " | Gói " + pt.pkgId + " (báo cáo " + pt.report + ")" +
        " | Độ phủ: " + fmtDec(pt.coverage, 3) +
        " | Tỷ lệ lỗi (risk): " + fmtDec(pt.risk, 3) + " (" + fmtPct(pt.risk, 1) + ")" +
        " | Đúng " + pt.correct + "/" + pt.answered + ", lỗi " + pt.errors;

      let marker = "";
      if (pt.dataset === "DATA07") {{
        marker = '<circle cx="' + cx.toFixed(1) + '" cy="' + cy.toFixed(1) + '" r="5.5" fill="' + color + '" fill-opacity="0.85" stroke="#fff" stroke-width="1.2"/>';
      }} else if (pt.dataset === "TB729") {{
        const p1 = cx.toFixed(1) + "," + (cy - 6).toFixed(1);
        const p2 = (cx - 5.5).toFixed(1) + "," + (cy + 5).toFixed(1);
        const p3 = (cx + 5.5).toFixed(1) + "," + (cy + 5).toFixed(1);
        marker = '<polygon points="' + p1 + " " + p2 + " " + p3 + '" fill="' + color + '" fill-opacity="0.85" stroke="#fff" stroke-width="1.2"/>';
      }} else if (pt.dataset === "A15") {{
        marker = '<rect x="' + (cx - 5).toFixed(1) + '" y="' + (cy - 5).toFixed(1) + '" width="10" height="10" fill="' + color + '" fill-opacity="0.85" stroke="#fff" stroke-width="1.2"/>';
      }} else {{
        const d1 = cx.toFixed(1) + "," + (cy - 6.5).toFixed(1);
        const d2 = (cx + 6.5).toFixed(1) + "," + cy.toFixed(1);
        const d3 = cx.toFixed(1) + "," + (cy + 6.5).toFixed(1);
        const d4 = (cx - 6.5).toFixed(1) + "," + cy.toFixed(1);
        marker = '<polygon points="' + d1 + " " + d2 + " " + d3 + " " + d4 + '" fill="' + color + '" fill-opacity="0.9" stroke="#fff" stroke-width="1.2"/>';
      }}
      return '<g class="rc-point" style="cursor:pointer;"><title>' + esc(tip) + "</title>" + marker + "</g>";
    }}).join("");

    const svg =
      '<svg viewBox="0 0 ' + W + " " + H + '" width="100%" height="auto" role="img" aria-label="Biểu đồ Risk-Coverage">' +
        gridSvg +
        '<rect x="' + padL + '" y="' + padT + '" width="' + plotW + '" height="' + plotH + '" fill="none" stroke="#94a3b8" stroke-width="1"/>' +
        shapesSvg +
        '<text x="' + (padL + plotW / 2) + '" y="' + (H - 8) + '" text-anchor="middle" font-size="12" font-weight="600" fill="#0f2b46">Độ phủ đơn (Coverage)</text>' +
        '<text x="15" y="' + (padT + plotH / 2) + '" text-anchor="middle" font-size="12" font-weight="600" fill="#0f2b46" transform="rotate(-90 15 ' + (padT + plotH / 2) + ')">Tỷ lệ lỗi (Errors / Answered)</text>' +
      "</svg>" +
      '<div class="fb-legend" style="margin-top:6px;">' +
        '<span><strong style="color:#2563eb">● DATA07</strong> (tròn)</span>' +
        '<span><strong style="color:#d97706">▲ TB729</strong> (tam giác)</span>' +
        '<span><strong style="color:#7c3aed">■ A15</strong> (vuông)</span>' +
        '<span><strong style="color:#16a34a">◆ A19</strong> (thoi)</span>' +
      "</div>";

    container.innerHTML = svg;
  }}

  // 4. Render Failure Buckets 100% stacked bars
  function renderFailureBuckets() {{
    const container = document.getElementById("failure-buckets-container");
    const bucketMeta = {{
      answered_correct: {{ label: "Trả lời đúng", color: "#16a34a" }},
      answered_wrong: {{ label: "Trả lời sai", color: "#dc2626" }},
      no_street_name: {{ label: "Không có tên đường", color: "#f59e0b" }},
      missing_old_polygon: {{ label: "Thiếu đa giác phường cũ", color: "#7c3aed" }},
      multi_old_wards: {{ label: "Đường qua ≥ 2 phường cũ (MULTI)", color: "#2563eb" }},
      no_street_geometry: {{ label: "Thiếu hình học đường OSM", color: "#0d9488" }},
      missing_new_polygon: {{ label: "Phường mới thiếu đa giác", color: "#64748b" }},
      other: {{ label: "Khác", color: "#94a3b8" }}
    }};
    const order = [
      "answered_correct",
      "answered_wrong",
      "no_street_name",
      "missing_old_polygon",
      "multi_old_wards",
      "no_street_geometry",
      "missing_new_polygon",
      "other"
    ];

    const rowsHtml = (DATA.failure_buckets || []).map(function (fb) {{
      const b = fb.buckets || {{}};
      let sum = 0;
      order.forEach(function (k) {{
        if (b[k] !== undefined) sum += b[k];
      }});
      const segs = order.map(function (k) {{
        const count = b[k];
        if (!count) return "";
        const pct = sum > 0 ? (count / sum) * 100 : 0;
        const meta = bucketMeta[k] || {{ label: k, color: "#94a3b8" }};
        const tip =
          fb.dataset + " (" + fb.system + ") — " + meta.label + ": " +
          fmtInt(count) + " dòng (" + fmtPct(count / sum, 1) + " tổng nhóm) | Nguồn: báo cáo " + fb.source;
        return (
          '<span style="width:' + pct.toFixed(2) + "%;background:" + meta.color + ';height:100%;display:inline-block;" ' +
          'title="' + esc(tip) + '"></span>'
        );
      }}).join("");

      const noteTag = fb.note ? ' <small style="color:var(--amber-text)">(' + esc(fb.note) + ")</small>" : "";
      return (
        '<div class="fb-row">' +
          '<div class="fb-header">' +
            "<span>" + esc(fb.dataset) + " — <code>" + esc(fb.system) + "</code>" + noteTag + "</span>" +
            '<span class="has-tip" title="Nguồn: báo cáo ' + esc(fb.source) + '">Tổng nhóm: ' + fmtInt(sum) + " (BC " + esc(fb.source) + ")</span>" +
          "</div>" +
          '<div class="fb-bar">' + segs + "</div>" +
        "</div>"
      );
    }}).join("");

    const legendHtml = order.map(function (k) {{
      const m = bucketMeta[k];
      return (
        '<span class="legend-item">' +
          '<span class="swatch" style="background:' + m.color + '"></span> ' + esc(m.label) +
        "</span>"
      );
    }}).join("");

    container.innerHTML = rowsHtml + '<div class="fb-legend">' + legendHtml + "</div>";
  }}

  // 5. Render Weaknesses matrix W1-W7
  function renderWeaknesses() {{
    const container = document.getElementById("weaknesses-container");
    const cols = ["A19", "A15", "TB729"];

    function heatStyle(val) {{
      if (val === undefined || val === null) {{
        return "background:#f8fafc;color:#64748b;font-style:italic;";
      }}
      const alpha = Math.min(0.65, Math.max(0.10, val * 1.25));
      return "background:rgba(220, 38, 38, " + alpha.toFixed(2) + ");color:#0f172a;font-weight:600;";
    }}

    const trs = (DATA.weaknesses || []).map(function (w) {{
      const cells = cols.map(function (ds) {{
        const v = w.share ? w.share[ds] : undefined;
        if (v === undefined || v === null) {{
          return '<td class="num" style="' + heatStyle(null) + '"' + tipAttr("60", w.id, "Chưa có số đo tỷ lệ trực tiếp") + '>chưa đo</td>';
        }}
        return (
          '<td class="num" style="' + heatStyle(v) + '"' + tipAttr("60", w.id, ds + ": " + w.title) + ">" +
          fmtPct(v, 0) + " (" + fmtDec(v, 2) + ")</td>"
        );
      }}).join("");

      return (
        "<tr>" +
          "<td><strong>" + esc(w.id) + "</strong></td>" +
          "<td>" + esc(w.title) + "</td>" +
          cells +
        "</tr>"
      );
    }}).join("");

    container.innerHTML =
      '<table class="data-table">' +
        "<thead><tr>" +
          "<th>Mã</th>" +
          "<th>Điểm yếu</th>" +
          '<th class="num">A19</th>' +
          '<th class="num">A15</th>' +
          '<th class="num">TB729</th>' +
        "</tr></thead>" +
        "<tbody>" + trs + "</tbody>" +
      "</table>";
  }}

  // 6. Render A19 criteria cards
  function renderCriteria() {{
    const container = document.getElementById("criteria-container");
    const a19Pkg = (DATA.packages || []).find(function (p) {{ return p.id === "A19"; }});
    const criteria = (a19Pkg && a19Pkg.criteria) ? a19Pkg.criteria : [];
    const rep = a19Pkg ? a19Pkg.report : "58";

    container.innerHTML = criteria.map(function (c) {{
      return (
        '<div class="crit-card">' +
          '<div style="display:flex;justify-content:space-between;align-items:center;">' +
            "<strong>" + esc(c.id) + "</strong>" +
            '<span class="badge ' + verdictBadgeClass(c.verdict) + '"' + tipAttr(rep, "A19", c.rule) + ">" + esc(c.verdict) + "</span>" +
          "</div>" +
          '<div class="crit-value"' + tipAttr(rep, "A19", "Giá trị đo trên A19 (báo cáo " + rep + ")") + ">" +
            fmtDec(c.value, 3) + " (" + fmtPct(c.value, 1) + ")" +
          "</div>" +
          '<div style="font-size:12.5px;color:var(--text-muted);">Ngưỡng: ' + esc(c.rule) + "</div>" +
        "</div>"
      );
    }}).join("");
  }}

  // 7. Render Plan Kanban X0-X8 and FINAL
  function renderKanban() {{
    const container = document.getElementById("kanban-container");
    const statuses = [
      {{ key: "PROPOSED", label: "PROPOSED (Đề xuất)" }},
      {{ key: "WAITING_PERMISSION", label: "WAITING_PERMISSION (Chờ phép)" }},
      {{ key: "RUNNING", label: "RUNNING (Đang chạy)" }},
      {{ key: "DONE", label: "DONE (Hoàn thành)" }},
      {{ key: "NEGATIVE", label: "NEGATIVE (Kết quả âm)" }}
    ];

    container.innerHTML = statuses.map(function (st) {{
      const items = (DATA.plan || []).filter(function (item) {{
        return item.status === st.key;
      }});
      const cards = items.map(function (it) {{
        const permBadge = it.needs_permission
          ? '<span class="perm-tag" title="Mục này cần chủ dự án cho phép trước khi chạy">Cần xin phép</span>'
          : "";
        return (
          '<div class="kanban-item"' + tipAttr("60", it.id, "Phase " + it.phase + " | Nhắm tới: " + it.targets) + ">" +
            '<div class="kanban-item-top">' +
              "<strong>" + esc(it.id) + " (Phase " + esc(it.phase) + ")</strong>" +
              permBadge +
            "</div>" +
            "<div>" + esc(it.title) + "</div>" +
            '<div style="margin-top:4px;font-size:11.5px;color:var(--text-muted);">Mục tiêu: <strong>' + esc(it.targets) + "</strong></div>" +
          "</div>"
        );
      }}).join("");

      return (
        '<div class="kanban-col">' +
          '<div class="kanban-col-header">' +
            "<span>" + esc(st.label) + "</span>" +
            '<span class="badge badge-gray">' + items.length + "</span>" +
          "</div>" +
          (cards || '<div style="font-size:12px;color:var(--text-muted);font-style:italic;">Trống</div>') +
        "</div>"
      );
    }}).join("");
  }}

  // 8. Render Gold Check summary
  function renderGoldCheck() {{
    const container = document.getElementById("gold-check-container");
    let totalChecked = 0;
    let totalCorrect = 0;
    const rows = [];

    (DATA.packages || []).forEach(function (p) {{
      if (p.gold_check) {{
        const chk = Number(p.gold_check.checked || 0);
        const cor = Number(p.gold_check.correct || 0);
        totalChecked += chk;
        totalCorrect += cor;
        const ratio = chk > 0 ? cor / chk : null;
        rows.push(
          "<tr>" +
            "<td><strong>" + esc(p.id) + "</strong> (BC " + esc(p.report) + ")</td>" +
            "<td>" + esc(p.title) + "</td>" +
            '<td class="num"><span' + tipAttr(p.report, p.id, "Số dòng đã kiểm mù") + ">" + fmtInt(chk) + "</span></td>" +
            '<td class="num"><span' + tipAttr(p.report, p.id, "Số dòng đáp án đúng") + ">" + fmtInt(cor) + "</span></td>" +
            '<td class="num"><span class="badge badge-green"' + tipAttr(p.report, p.id, "Tỷ lệ đúng khi kiểm mù") + ">" +
              (ratio !== null ? fmtPct(ratio, 1) : "—") +
            "</span></td>" +
          "</tr>"
        );
      }}
    }});

    const totalRatio = totalChecked > 0 ? totalCorrect / totalChecked : null;
    rows.push(
      '<tr style="background:var(--surface-alt);font-weight:700;">' +
        '<td colspan="2">Tổng cộng kiểm đáp án người</td>' +
        '<td class="num"><span class="has-tip" title="Tổng số dòng đã kiểm trên A14, A15, A19">' + fmtInt(totalChecked) + "</span></td>" +
        '<td class="num"><span class="has-tip" title="Tổng số dòng đáp án đúng trên A14, A15, A19">' + fmtInt(totalCorrect) + "</span></td>" +
        '<td class="num"><span class="badge badge-green">' + (totalRatio !== null ? fmtPct(totalRatio, 1) : "—") + "</span></td>" +
      "</tr>"
    );

    container.innerHTML =
      '<table class="data-table">' +
        "<thead><tr>" +
          "<th>Gói</th>" +
          "<th>Nội dung</th>" +
          '<th class="num">Đã kiểm</th>' +
          '<th class="num">Đúng</th>' +
          '<th class="num">Tỷ lệ</th>' +
        "</tr></thead>" +
        "<tbody>" + rows.join("") + "</tbody>" +
      "</table>";
  }}

  // Wire filter buttons
  document.getElementById("timeline-filters").addEventListener("click", function (ev) {{
    const btn = ev.target.closest("button[data-kind]");
    if (!btn) return;
    Array.from(this.querySelectorAll(".filter-btn")).forEach(function (b) {{ b.classList.remove("active"); }});
    btn.classList.add("active");
    renderTimeline(btn.getAttribute("data-kind"));
  }});

  document.getElementById("dataset-tabs").addEventListener("click", function (ev) {{
    const btn = ev.target.closest("button[data-ds]");
    if (!btn) return;
    Array.from(this.querySelectorAll(".filter-btn")).forEach(function (b) {{ b.classList.remove("active"); }});
    btn.classList.add("active");
    renderComparison(btn.getAttribute("data-ds"));
  }});

  // Initial render
  renderDatasets();
  renderTimeline("all");
  renderComparison("A19");
  renderRiskCoverage();
  renderFailureBuckets();
  renderWeaknesses();
  renderCriteria();
  renderKanban();
  renderGoldCheck();
}})();
</script>
</body>
</html>
"""
    if "data/interim" in html_doc:
        raise ValueError("Generated HTML must not contain 'data/interim'")
    return html_doc


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build self-contained HTML tracker for T2 new -> old experiments.")
    parser.add_argument(
        "--in",
        dest="input_path",
        type=Path,
        default=DEFAULT_INPUT,
        help="Path to t2_tracker.json (default: docs/sprints/sprint_04/tracker/t2_tracker.json)",
    )
    parser.add_argument(
        "--out",
        dest="output_path",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Path to output HTML file (default: docs/sprints/sprint_04/tracker/index.html)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    in_path = resolve_path(args.input_path)
    out_path = resolve_path(args.output_path)

    data = load_tracker_data(in_path)
    html_content = build_html(data)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_content, encoding="utf-8")
    print(f"Wrote T2 tracker HTML ({len(html_content)} chars) to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
