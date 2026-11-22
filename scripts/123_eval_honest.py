"""Read frozen aggregate scores only; never infer or score a prediction."""
import csv
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone

from src.evaluation.s5_meta import random_effects, sample_size, wilson

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/processed/evaluation/sprint05/a1_honest_eval_20261122_v1'
DOC = ROOT / 'docs/sprints/sprint_05/13_a1_honest_evaluation.md'
DEV = ROOT / 'data/interim/sprint05/s1/development_v7/metrics.json'
RUNS = {
    'A24': ROOT / 'data/processed/evaluation/sprint04/t2_a24_final_reserve_20261110_v2',
    'C1': ROOT / 'data/processed/evaluation/sprint04/t2_c1_vcb_external_20261116_v1',
    'S3': ROOT / 'data/processed/evaluation/sprint05/t2_s3_bank_external_20261121_v1',
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_table(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def check_output(run, relative):
    manifest = json.loads((run/'run_manifest.json').read_text(encoding='utf-8'))
    expected = manifest['output_sha256'][relative]
    actual = sha(run/relative)
    if expected != actual: raise ValueError(f'Frozen output SHA mismatch: {run.name}/{relative}')
    return actual


def table_record(source, system, item, path):
    n, correct = int(item['answered']), int(item['correct'])
    sets, hits = int(item['set_rows']), int(item['set_hits'])
    return dict(source=source, system=system, rows=int(item['rows']), single_n=n, single_correct=correct,
                single_errors=n-correct, single_accuracy=correct/n, single_wilson_low=wilson(correct,n)[0],
                single_wilson_high=wilson(correct,n)[1], single_one_sided_low=wilson(correct,n,one_sided=True)[0],
                single_cluster_low=float(item['accepted_ci_low']) if item['accepted_ci_low'] else None,
                single_cluster_high=float(item['accepted_ci_high']) if item['accepted_ci_high'] else None,
                set_n=sets, set_hits=hits, set_accuracy=hits/sets if sets else None,
                set_wilson_low=wilson(hits,sets)[0] if sets else None,
                set_wilson_high=wilson(hits,sets)[1] if sets else None,
                set_one_sided_low=wilson(hits,sets,one_sided=True)[0] if sets else None,
                set_cluster_low=float(item['set_hit_ci_low']) if item['set_hit_ci_low'] else None,
                set_cluster_high=float(item['set_hit_ci_high']) if item['set_hit_ci_high'] else None,
                informative_coverage=float(item['informative_coverage']), provenance=path)


def main():
    if OUT.exists() or DOC.exists(): raise FileExistsError('Output exists; refusing overwrite')
    inputs = {str(DEV.relative_to(ROOT)): sha(DEV)}
    dev = json.loads(DEV.read_text(encoding='utf-8'))
    if dev['stage'] != 'SCORED': raise ValueError('development metrics not scored')
    # This digest was recorded by the original score, unlike the metrics file itself.
    dev_rows = DEV.parent/'scored_rows.json'
    if sha(dev_rows) != dev['scored_rows_sha256']: raise ValueError('development scored row SHA mismatch')
    inputs[str(dev_rows.relative_to(ROOT))] = sha(dev_rows)
    rows = []
    for name in ('tb729', 'a15', 'a19'):
        entry = dev['results'][name]; s = entry['systems']['v6']; n = s['single']; sn = s['sets']
        proxy = dict(rows=entry['rows'], answered=n, correct=s['correct'], set_rows=sn, set_hits=s['hits'],
                     accepted_ci_low='', accepted_ci_high='', set_hit_ci_low='', set_hit_ci_high='',
                     informative_coverage=s['informative']/entry['rows'])
        rows.append(table_record(name.upper(),'PRIMARY+S1 (v6)',proxy,str(DEV.relative_to(ROOT))))
    specs = [('A24','tables/a24_main.csv','PRIMARY','main'), ('C1','tables/c1_main.csv','PRIMARY','main'),
             ('S3','tables/s3_subsets.csv','PRIMARY-v3','main')]
    for name, rel, system, subset in specs:
        run = RUNS[name]; inputs[str((run/rel).relative_to(ROOT))] = check_output(run,rel)
        inputs[str((run/'run_manifest.json').relative_to(ROOT))] = sha(run/'run_manifest.json')
        choices = [r for r in read_table(run/rel) if r['system']==system and r.get('subset','main')==subset]
        if len(choices)!=1: raise ValueError(f'bad row selection {name}')
        rows.append(table_record(name,system,choices[0],str((run/rel).relative_to(ROOT))))
    a24rel = 'tables/a24_subsets.csv'
    inputs[str((RUNS['A24']/a24rel).relative_to(ROOT))] = check_output(RUNS['A24'],a24rel)
    for item in read_table(RUNS['A24']/a24rel):
        if item['system']=='PRIMARY' and item['leak_filter']=='L2-TB' and item['subset'] in ('source V VietinBank','source S Sacombank'):
            name = 'A24_VIETINBANK' if item['subset'].startswith('source V') else 'A24_SACOMBANK'
            rows.append(table_record(name,'PRIMARY',item,str((RUNS['A24']/a24rel).relative_to(ROOT))))
    s3rel = 'tables/s3_subsets.csv'
    for item in read_table(RUNS['S3']/s3rel):
        if item['system']=='PRIMARY-v3' and item['subset'].startswith('bank:'):
            rows.append(table_record('S3_'+item['subset'].split(':')[1], 'PRIMARY-v3',item,
                                     str((RUNS['S3']/s3rel).relative_to(ROOT))))
    analyses = {}
    for label, selected in [('all_six',rows[:6]),('three_later',rows[3:6])]:
        analyses[label] = {kind: random_effects([(r['single_correct'],r['single_n']) if kind=='single' else
                                                (r['set_hits'],r['set_n']) for r in selected])
                           for kind in ('single','set')}
    power = dict(discriminate_087_090=sample_size(.90,.87), noninferiority_085_090=sample_size(.85,.90),
                 noninferiority_set_090_095=sample_size(.90,.95), alpha_one_sided=.05, power=.8)
    OUT.mkdir(parents=True); (OUT/'tables').mkdir()
    with (OUT/'tables/by_source.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys()); writer.writeheader(); writer.writerows(rows)
    metrics = dict(rows=rows, meta=analyses, power=power,
                   limitations=['development per-row correctness not stored; no rescoring',
                                'shift decomposition not identifiable from available scored aggregates',
                                'development metrics file has no external SHA anchor',
                                'binomial Wilson and DL/HK ignore clustering',
                                'source estimates are not necessarily independent'])
    (OUT/'metrics.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    manifest = dict(stage='partial', created_utc=datetime.now(timezone.utc).isoformat(), input_sha256=inputs,
                    code_sha256={str(p.relative_to(ROOT)):sha(p) for p in [Path(__file__),ROOT/'src/evaluation/s5_meta.py']},
                    output_sha256={str(p.relative_to(OUT)):sha(p) for p in OUT.rglob('*') if p.is_file()},
                    no_rescoring=True, noninferiority='post hoc one-sided Wilson; exploratory only')
    (OUT/'run_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    def fmt(x): return '—' if x is None else f'{x:.3f}'
    lines = ['# 13. Đánh giá hậu nghiệm trên số đã chấm', '',
             'Không chạy hệ, không đối chiếu dự đoán với đáp án. Không thay kết luận các gói cũ. Số phát triển dùng PRIMARY+S1 v6; A24, C1 dùng PRIMARY; S3 dùng PRIMARY-v3. Nguồn từng dòng: `tables/by_source.csv` của run A1; cột provenance chỉ file số gốc.', '',
             '| Nguồn | Hệ | Đơn đúng/n | Wilson 95% | Bootstrap cụm 95% | Tập ≥2 chứa/n | Wilson 95% | Bootstrap cụm 95% | Phủ thông tin |',
             '|---|---|---:|---|---|---:|---|---|---:|']
    for r in rows:
        lines.append(f"| {r['source']} | {r['system']} | {r['single_correct']}/{r['single_n']} | {fmt(r['single_wilson_low'])}–{fmt(r['single_wilson_high'])} | {fmt(r['single_cluster_low'])}–{fmt(r['single_cluster_high'])} | {r['set_hits']}/{r['set_n']} | {fmt(r['set_wilson_low'])}–{fmt(r['set_wilson_high'])} | {fmt(r['set_cluster_low'])}–{fmt(r['set_cluster_high'])} | {fmt(r['informative_coverage'])} |")
    lines += ['', 'Bootstrap trích nguyên bảng gốc; dấu — là chưa có số, không phải 0. Các câu tập một phường được tính thành câu đơn ở PRIMARY+S1, còn PRIMARY/PRIMARY-v3 tính riêng; độ phủ gồm tập một phường.', '',
              '## Không kém hơn, hậu nghiệm', '', 'Wilson một phía 95%, chỉ mô tả; không tính phụ thuộc cụm và không sửa đa kiểm định. Đạt nếu cận dưới lần lượt ≥ 0,85 cho câu đơn và ≥ 0,90 cho tập ≥2.', '', '| Nguồn | Cận dưới đơn | Kết luận | Cận dưới tập | Kết luận |', '|---|---:|---|---:|---|']
    for r in rows:
        lines.append(f"| {r['source']} | {fmt(r['single_one_sided_low'])} | {'đạt' if r['single_one_sided_low']>=.85 else 'chưa đạt'} | {fmt(r['set_one_sided_low'])} | {'đạt' if r['set_one_sided_low'] is not None and r['set_one_sided_low']>=.90 else 'chưa đạt'} |")
    lines += ['', '## Gộp hiệu ứng ngẫu nhiên', '', 'DL trên logit; hiệu chỉnh 0,5 hai ô khi có tỷ lệ 0 hoặc 1. CI Hartung–Knapp dùng t(k−1), không chặn hệ số HK tại 1. Khoảng dự báo dùng t(k−2), phương sai HK cộng τ². Phương sai đầu vào nhị thức, không hiệu chỉnh cụm. Hai bản dùng nguồn cấp tập, không tách ba ngân hàng S3 thành nghiên cứu độc lập.', '', '| Nhóm | Chỉ số | Gộp | CI HK 95% | I² | τ² logit | Khoảng dự báo 95% |', '|---|---|---:|---|---:|---:|---|']
    for group, parts in analyses.items():
        for name, v in parts.items():
            lines.append(f"| {group} | {name} | {fmt(v['estimate'])} | {fmt(v['hk_ci'][0])}–{fmt(v['hk_ci'][1])} | {fmt(v['i2'])} | {fmt(v['tau2'])} | {fmt(v['prediction'][0])}–{fmt(v['prediction'][1])} |")
    lines += ['', 'TB729/A15/A19 đã dùng phát triển hệ cuối. A24 và C1 cũng đã trở thành dữ liệu phát triển; S3 được đánh giá sau cùng. Vì vậy bản ba tập chỉ độc lập hơn theo thời điểm chấm, không khẳng định độc lập tuyệt đối. Hệ khác nhau giữa các nguồn; kết quả gộp là mô tả, có nguy cơ lạc quan.', '',
              '## Công suất', '', f"Xấp xỉ chuẩn một mẫu, một phía α = 0,05, công suất 0,80: phân biệt 0,90 với 0,87 cần {power['discriminate_087_090']} câu đơn; không kém hơn 0,85 khi p = 0,90 cần {power['noninferiority_085_090']}; tập ≥2 0,90 so với 0,95 cần {power['noninferiority_set_090_095']}. Công thức dùng phương sai riêng dưới H0 và H1; giả định dòng độc lập, chưa tính hiệu ứng thiết kế cụm. Cỡ từng nguồn ở bảng trên. Đây là gần đúng, không bảo đảm công suất Wilson theo cụm.", '',
              '## Dịch chuyển: chưa xác định', '', 'Không có cờ đúng/sai từng dòng đã chấm của tập phát triển trong tệp được kiểm. Chỉ có dự đoán kèm đáp án và tổng số; dùng hai trường đó để tạo cờ sẽ là chấm lại. Các bảng tổng không đủ nối tầng bằng chứng × có đường × loại đơn vị để chuẩn hóa trực tiếp. Vì vậy chưa tách được phần cơ cấu và phần thay đổi trong tầng. Không suy luận nguyên nhân từ chênh lệch chung.', '',
              'Riêng S3, PRIMARY-v3 có đường đúng 161/184, không đường 12/15; phường mới 153/178, xã mới 18/19. Đây là các phân tầng riêng lẻ, không phải so sánh với tập phát triển; mẫu nhỏ và tầng có thể chồng nhau. Nguồn: `tables/s3_subsets.csv` trong run S3 đã kiểm SHA.', '',
              '## Giới hạn', '', 'Wilson, meta và công suất dựa giả định nhị thức độc lập, trong khi dòng có cụm. Số ít nguồn làm HK và khoảng dự báo bất ổn. Tệp metrics phát triển chưa có SHA độc lập trong manifest đã tìm; SHA tệp dòng kèm đáp án được đối chiếu với metrics. S3 và C1 có kiểm chép sơ bộ toàn gói, không kiểm từng dòng. Không xác nhận bootstrap phát triển hay phân rã dịch chuyển. Số và nguồn máy đọc trong `metrics.json` và `run_manifest.json` của gói này.']
    DOC.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(rows=len(rows),meta=analyses,power=power),ensure_ascii=False))


if __name__ == '__main__': main()
