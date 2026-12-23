# -*- coding: utf-8 -*-
"""
Đóng gói và kiểm định ngân hàng 500 câu hỏi Ôn tập HK1 Tiểu học (Lớp 1–5)
thành MỘT tệp HTML duy nhất chạy 100% OFFLINE qua giao thức file://.
Trường PTDTBT TH&THCS Sin Suối Hồ, xã Sin Suối Hồ, tỉnh Lai Châu.
"""

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

# Bảo đảm hiển thị tiếng Việt UTF-8 chuẩn trên Windows PowerShell / CMD
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_HTML = BASE_DIR / "on_tap_hk1_lop1_5_500cau.html"

EXPECTED_FILES = [
    ("toan_lop1.json", 1, "Toán", "TOAN"),
    ("tiengviet_lop1.json", 1, "Tiếng Việt", "TV"),
    ("toan_lop2.json", 2, "Toán", "TOAN"),
    ("tiengviet_lop2.json", 2, "Tiếng Việt", "TV"),
    ("toan_lop3.json", 3, "Toán", "TOAN"),
    ("tiengviet_lop3.json", 3, "Tiếng Việt", "TV"),
    ("toan_lop4.json", 4, "Toán", "TOAN"),
    ("tiengviet_lop4.json", 4, "Tiếng Việt", "TV"),
    ("toan_lop5.json", 5, "Toán", "TOAN"),
    ("tiengviet_lop5.json", 5, "Tiếng Việt", "TV"),
]

REQUIRED_FIELDS = {"id", "grade", "subject", "level", "question", "options", "answer", "explanation"}
VALID_LEVELS = {"Cơ bản", "Thông hiểu", "Vận dụng"}


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def load_and_validate():
    all_questions = []
    seen_questions = {}
    errors = []
    file_stats = []
    grade_subject_counts = defaultdict(lambda: {"Toán": 0, "Tiếng Việt": 0})
    level_counts = Counter()
    answer_counts = Counter()

    if not DATA_DIR.exists():
        raise FileNotFoundError(f"Không tìm thấy thư mục dữ liệu: {DATA_DIR}")

    for filename, exp_grade, exp_subject, code in EXPECTED_FILES:
        fpath = DATA_DIR / filename
        if not fpath.exists():
            errors.append(f"Thiếu file bắt buộc: {fpath}")
            continue

        try:
            data = json.loads(fpath.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"{filename}: Lỗi đọc JSON ({exc})")
            continue

        if not isinstance(data, list):
            errors.append(f"{filename}: Dữ liệu gốc phải là mảng JSON list.")
            continue

        if len(data) < 50:
            errors.append(f"{filename}: Chỉ có {len(data)} câu (yêu cầu >= 50 câu).")

        local_ids = set()
        local_levels = Counter()

        for idx, item in enumerate(data, start=1):
            if not isinstance(item, dict):
                errors.append(f"{filename} [#{idx}]: Phần tử không phải object JSON.")
                continue

            missing = REQUIRED_FIELDS - set(item.keys())
            if missing:
                errors.append(f"{filename} [#{idx}]: Thiếu trường {sorted(missing)}.")
                continue

            qid = item["id"]
            if not isinstance(qid, int) or isinstance(qid, bool):
                errors.append(f"{filename} [#{idx}]: id phải là số nguyên.")
            elif qid in local_ids:
                errors.append(f"{filename} [#{idx}]: Trùng id={qid} trong file.")
            else:
                local_ids.add(qid)

            if item["grade"] != exp_grade:
                errors.append(f"{filename} [id={qid}]: grade={item['grade']} không khớp {exp_grade}.")

            if item["subject"] != exp_subject:
                errors.append(f"{filename} [id={qid}]: subject='{item['subject']}' không khớp '{exp_subject}'.")

            lvl = item["level"]
            if lvl not in VALID_LEVELS:
                errors.append(f"{filename} [id={qid}]: level='{lvl}' không hợp lệ.")
            else:
                local_levels[lvl] += 1
                level_counts[lvl] += 1

            qtext = item["question"]
            if not isinstance(qtext, str) or not qtext.strip():
                errors.append(f"{filename} [id={qid}]: Nội dung question rỗng.")
            else:
                norm_q = normalize_text(qtext)
                if norm_q in seen_questions:
                    errors.append(
                        f"{filename} [id={qid}]: Trùng lặp câu hỏi với {seen_questions[norm_q]} -> '{qtext[:60]}'"
                    )
                else:
                    seen_questions[norm_q] = f"{filename}#id{qid}"

            opts = item["options"]
            if not isinstance(opts, list) or len(opts) != 4:
                errors.append(f"{filename} [id={qid}]: options phải có đúng 4 đáp án.")
            else:
                cleaned_opts = []
                for o_i, opt in enumerate(opts):
                    if not isinstance(opt, str) or not opt.strip():
                        errors.append(f"{filename} [id={qid}]: options[{o_i}] rỗng.")
                    else:
                        cleaned_opts.append(re.sub(r"\s+", " ", opt.strip()))
                if len(cleaned_opts) == 4 and len(set(cleaned_opts)) != 4:
                    errors.append(f"{filename} [id={qid}]: Có đáp án trùng nhau trong options.")

            ans = item["answer"]
            if not isinstance(ans, int) or isinstance(ans, bool) or not (0 <= ans <= 3):
                errors.append(f"{filename} [id={qid}]: answer={ans!r} phải là số nguyên 0..3.")
            else:
                answer_counts[ans] += 1

            expl = item["explanation"]
            if not isinstance(expl, str) or not expl.strip():
                errors.append(f"{filename} [id={qid}]: explanation rỗng.")

            enriched = dict(item)
            enriched["uid"] = f"L{exp_grade}_{code}_{qid:02d}"
            all_questions.append(enriched)
            grade_subject_counts[exp_grade][exp_subject] += 1

        file_stats.append((filename, len(data), local_levels["Cơ bản"], local_levels["Thông hiểu"], local_levels["Vận dụng"]))

    if len(all_questions) < 500:
        errors.append(f"Tổng số câu chỉ đạt {len(all_questions)} (yêu cầu >= 500 câu).")

    if errors:
        print("❌ PHÁT HIỆN LỖI DỮ LIỆU:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    print("=" * 78)
    print("  KIỂM ĐỊNH NGÂN HÀNG CÂU HỎI ÔN TẬP HK1 TIỂU HỌC - SIN SUỐI HỒ (OFFLINE)")
    print("=" * 78)
    print(f"{'Tệp dữ liệu':<24} {'Tổng':>6} {'Cơ bản':>9} {'Thông hiểu':>12} {'Vận dụng':>10}")
    print("-" * 78)
    for fname, total, cb, th, vd in file_stats:
        print(f"{fname:<24} {total:>6} {cb:>9} {th:>12} {vd:>10}")
    print("-" * 78)
    total_all = len(all_questions)
    cb_all = level_counts["Cơ bản"]
    th_all = level_counts["Thông hiểu"]
    vd_all = level_counts["Vận dụng"]
    print(
        f"{'TỔNG CỘNG':<24} {total_all:>6} "
        f"{cb_all:>5} ({cb_all*100/total_all:2.0f}%) "
        f"{th_all:>5} ({th_all*100/total_all:2.0f}%) "
        f"{vd_all:>4} ({vd_all*100/total_all:2.0f}%)"
    )
    print("=" * 78)
    print("\nThống kê theo Lớp & Môn:")
    print(f"{'Lớp':<10} {'Toán':>8} {'Tiếng Việt':>12} {'Tổng':>8}")
    print("-" * 42)
    for g in range(1, 6):
        t = grade_subject_counts[g]["Toán"]
        tv = grade_subject_counts[g]["Tiếng Việt"]
        print(f"Lớp {g:<6} {t:>8} {tv:>12} {t+tv:>8}")
    print("-" * 42)
    print(f"{'Tổng':<10} {sum(grade_subject_counts[g]['Toán'] for g in range(1,6)):>8} "
          f"{sum(grade_subject_counts[g]['Tiếng Việt'] for g in range(1,6)):>12} {total_all:>8}")
    print(f"\nPhân bố chỉ số đáp án đúng (0/1/2/3): "
          f"A={answer_counts[0]}, B={answer_counts[1]}, C={answer_counts[2]}, D={answer_counts[3]}")
    print("✅ Kiểm định hoàn tất: 0 lỗi dữ liệu, 0 câu trùng lặp.\n")

    return all_questions


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Ôn tập Học kỳ I — Tiểu học (Lớp 1–5) | Trường PTDTBT TH&amp;THCS Sin Suối Hồ</title>
<style>
  :root {
    --bg-a: #e6f7f2;
    --bg-b: #e0f2fe;
    --bg-c: #fef9e7;
    --glass: rgba(255, 255, 255, 0.88);
    --glass-strong: rgba(255, 255, 255, 0.96);
    --border: rgba(255, 255, 255, 0.92);
    --stroke: rgba(15, 76, 92, 0.12);
    --ink: #12313b;
    --muted: #4b6b76;
    --primary: #0d7c66;
    --primary-hover: #0a6352;
    --primary-soft: #d1fae5;
    --sky: #0284c7;
    --sky-soft: #e0f2fe;
    --amber: #d97706;
    --amber-soft: #fef3c7;
    --rose: #e11d48;
    --rose-soft: #ffe4e6;
    --peach: #f472b6;
    --ok: #15803d;
    --ok-bg: #dcfce7;
    --bad: #b91c1c;
    --bad-bg: #fee2e2;
    --shadow: 0 14px 36px rgba(15, 76, 92, 0.10);
    --shadow-sm: 0 6px 18px rgba(15, 76, 92, 0.08);
    --radius-lg: 22px;
    --radius-md: 16px;
    --radius-sm: 12px;
    --team-1: #0284c7;
    --team-2: #0d7c66;
    --team-3: #d97706;
  }

  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }

  html, body {
    min-height: 100%;
    font-family: "Segoe UI", Tahoma, Arial, sans-serif;
    color: var(--ink);
    background: linear-gradient(135deg, var(--bg-a) 0%, var(--bg-b) 52%, var(--bg-c) 100%);
    background-attachment: fixed;
    -webkit-font-smoothing: antialiased;
    overflow-x: hidden;
  }

  /* Nền SVG vùng cao Sin Suối Hồ tinh tế */
  .bg-scene {
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    overflow: hidden;
  }

  .bg-mountains {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    width: 100%;
    height: auto;
    min-height: 220px;
    opacity: 0.72;
  }

  .bg-blossom-left {
    position: absolute;
    top: -12px;
    left: -18px;
    width: 240px;
    opacity: 0.55;
  }

  .bg-blossom-right {
    position: absolute;
    top: 8px;
    right: -12px;
    width: 210px;
    opacity: 0.48;
  }

  #confettiCanvas {
    position: fixed;
    inset: 0;
    width: 100%;
    height: 100%;
    z-index: 120;
    pointer-events: none;
  }

  .app-shell {
    position: relative;
    z-index: 1;
    max-width: 1180px;
    min-height: 100vh;
    margin: 0 auto;
    padding: 16px 20px 24px;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  /* Thanh tiêu đề & điều khiển */
  .topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    flex-wrap: wrap;
    padding: 12px 18px;
    background: var(--glass);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1.5px solid var(--border);
    border-radius: var(--radius-lg);
    box-shadow: var(--shadow-sm);
  }

  .brand {
    display: flex;
    align-items: center;
    gap: 12px;
    min-width: 0;
  }

  .brand-emblem {
    width: 48px;
    height: 48px;
    flex-shrink: 0;
    filter: drop-shadow(0 4px 10px rgba(13, 124, 102, 0.22));
  }

  .brand-text h1 {
    font-size: clamp(1.08rem, 2vw, 1.38rem);
    font-weight: 800;
    line-height: 1.2;
    color: var(--ink);
    letter-spacing: -0.01em;
  }

  .brand-text p {
    font-size: 0.88rem;
    color: var(--muted);
    margin-top: 2px;
    font-weight: 500;
  }

  .top-actions {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }

  .ctrl-btn {
    appearance: none;
    border: 1.5px solid var(--stroke);
    background: var(--glass-strong);
    color: var(--ink);
    padding: 8px 13px;
    border-radius: 12px;
    font-size: 0.9rem;
    font-weight: 600;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    transition: transform 0.14s ease, background 0.14s ease, border-color 0.14s ease, box-shadow 0.14s ease;
    box-shadow: 0 2px 6px rgba(15, 76, 92, 0.05);
  }

  .ctrl-btn:hover {
    background: #ffffff;
    border-color: var(--primary);
    transform: translateY(-1px);
  }

  .ctrl-btn:active {
    transform: translateY(0);
  }

  .ctrl-btn:focus-visible,
  .pill-btn:focus-visible,
  .grade-btn:focus-visible,
  .option-btn:focus-visible,
  .start-btn:focus-visible,
  .team-card:focus-visible {
    outline: 3px solid #0284c7;
    outline-offset: 2px;
  }

  .ctrl-btn.is-muted {
    background: #f1f5f9;
    color: #64748b;
  }

  .ctrl-btn svg {
    width: 17px;
    height: 17px;
    flex-shrink: 0;
  }

  /* Glass card chung */
  .glass-panel {
    background: var(--glass);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1.5px solid var(--border);
    border-radius: var(--radius-lg);
    box-shadow: var(--shadow);
  }

  .screen {
    display: none;
    flex-direction: column;
    gap: 14px;
    flex: 1;
  }

  .screen.active {
    display: flex;
    animation: fadeIn 0.25s ease;
  }

  @keyframes fadeIn {
    from { opacity: 0; transform: translateY(6px); }
    to { opacity: 1; transform: translateY(0); }
  }

  /* Màn hình chọn nhanh */
  .setup-card {
    padding: 24px 26px 26px;
    display: flex;
    flex-direction: column;
    gap: 20px;
  }

  .setup-hero {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
    padding-bottom: 14px;
    border-bottom: 1px dashed rgba(15, 76, 92, 0.16);
  }

  .setup-hero h2 {
    font-size: clamp(1.3rem, 2.5vw, 1.75rem);
    font-weight: 800;
    color: var(--ink);
  }

  .setup-hero p {
    color: var(--muted);
    font-size: 0.98rem;
    margin-top: 4px;
  }

  .bank-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 14px;
    border-radius: 999px;
    background: var(--primary-soft);
    color: #065f46;
    font-weight: 700;
    font-size: 0.92rem;
    border: 1px solid rgba(13, 124, 102, 0.22);
  }

  .setup-section {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .section-label {
    font-size: 0.98rem;
    font-weight: 700;
    color: var(--ink);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  .grade-grid {
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 10px;
  }

  .grade-btn {
    appearance: none;
    border: 2px solid var(--stroke);
    background: var(--glass-strong);
    border-radius: var(--radius-md);
    padding: 14px 10px;
    cursor: pointer;
    text-align: center;
    transition: all 0.16s ease;
    box-shadow: 0 3px 10px rgba(15, 76, 92, 0.05);
  }

  .grade-btn .g-num {
    display: block;
    font-size: 1.25rem;
    font-weight: 800;
    color: var(--ink);
  }

  .grade-btn .g-meta {
    display: block;
    font-size: 0.82rem;
    color: var(--muted);
    margin-top: 3px;
    font-weight: 600;
  }

  .grade-btn:hover {
    border-color: var(--primary);
    transform: translateY(-2px);
  }

  .grade-btn.selected {
    background: linear-gradient(145deg, #0d7c66 0%, #0f9b7e 100%);
    border-color: #095e4d;
    box-shadow: 0 8px 20px rgba(13, 124, 102, 0.28);
  }

  .grade-btn.selected .g-num,
  .grade-btn.selected .g-meta {
    color: #ffffff;
  }

  .options-row-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 16px;
  }

  .pill-group {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  .pill-btn {
    appearance: none;
    border: 1.5px solid var(--stroke);
    background: var(--glass-strong);
    color: var(--ink);
    padding: 10px 16px;
    border-radius: 13px;
    font-size: 0.96rem;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.14s ease;
  }

  .pill-btn:hover {
    border-color: var(--sky);
    background: #f0f9ff;
  }

  .pill-btn.selected {
    background: linear-gradient(145deg, #0284c7 0%, #0369a1 100%);
    border-color: #0369a1;
    color: #ffffff;
    box-shadow: 0 6px 14px rgba(2, 132, 199, 0.26);
  }

  .setup-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
    padding-top: 12px;
    border-top: 1px dashed rgba(15, 76, 92, 0.16);
  }

  .pool-info {
    font-size: 0.95rem;
    color: var(--muted);
    line-height: 1.45;
  }

  .pool-info strong {
    color: var(--ink);
  }

  .pool-note {
    display: block;
    margin-top: 3px;
    color: var(--amber);
    font-weight: 600;
    font-size: 0.88rem;
  }

  .start-btn {
    appearance: none;
    border: none;
    background: linear-gradient(135deg, #0d7c66 0%, #0284c7 100%);
    color: #ffffff;
    padding: 15px 34px;
    border-radius: 16px;
    font-size: 1.16rem;
    font-weight: 800;
    cursor: pointer;
    box-shadow: 0 10px 24px rgba(13, 124, 102, 0.30);
    transition: transform 0.16s ease, box-shadow 0.16s ease;
    display: inline-flex;
    align-items: center;
    gap: 8px;
  }

  .start-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 14px 28px rgba(13, 124, 102, 0.36);
  }

  .start-btn:active {
    transform: translateY(0);
  }

  /* Bảng điểm thi đua 3 Tổ */
  .teams-bar {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr)) auto;
    gap: 10px;
    align-items: stretch;
  }

  .team-card {
    position: relative;
    background: var(--glass-strong);
    border: 2px solid var(--stroke);
    border-radius: var(--radius-md);
    padding: 10px 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    cursor: pointer;
    transition: all 0.16s ease;
    box-shadow: var(--shadow-sm);
    user-select: none;
  }

  .team-card:hover {
    transform: translateY(-1px);
  }

  .team-card.active-team {
    border-color: var(--team-color, var(--primary));
    background: #ffffff;
    box-shadow: 0 0 0 3px var(--team-glow, rgba(13, 124, 102, 0.18)), var(--shadow-sm);
  }

  .team-card[data-team="0"] { --team-color: var(--team-1); --team-glow: rgba(2, 132, 199, 0.22); }
  .team-card[data-team="1"] { --team-color: var(--team-2); --team-glow: rgba(13, 124, 102, 0.22); }
  .team-card[data-team="2"] { --team-color: var(--team-3); --team-glow: rgba(217, 119, 6, 0.22); }

  .team-left {
    display: flex;
    flex-direction: column;
    gap: 2px;
    min-width: 0;
  }

  .team-name-row {
    display: flex;
    align-items: center;
    gap: 7px;
  }

  .team-dot {
    width: 11px;
    height: 11px;
    border-radius: 50%;
    background: var(--team-color);
    flex-shrink: 0;
  }

  .team-name {
    font-weight: 800;
    font-size: 1rem;
    color: var(--ink);
  }

  .team-turn {
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--team-color);
    min-height: 1.05em;
  }

  .team-score {
    font-size: 1.55rem;
    font-weight: 900;
    color: var(--team-color);
    font-variant-numeric: tabular-nums;
    min-width: 48px;
    text-align: center;
  }

  .team-btns {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .score-btn {
    appearance: none;
    border: 1px solid var(--stroke);
    border-radius: 8px;
    padding: 3px 9px;
    font-size: 0.8rem;
    font-weight: 800;
    cursor: pointer;
    background: #f8fafc;
    color: var(--ink);
    transition: background 0.12s ease, transform 0.12s ease;
  }

  .score-btn.plus {
    background: #dcfce7;
    color: #166534;
    border-color: #86efac;
  }

  .score-btn.plus:hover { background: #bbf7d0; }

  .score-btn.minus {
    background: #ffe4e6;
    color: #9f1239;
    border-color: #fda4af;
  }

  .score-btn.minus:hover { background: #fecdd3; }

  .score-pop {
    position: absolute;
    top: -10px;
    right: 28%;
    font-size: 1.05rem;
    font-weight: 900;
    pointer-events: none;
    animation: popFloat 0.9s ease forwards;
    text-shadow: 0 2px 6px rgba(255,255,255,0.9);
  }

  @keyframes popFloat {
    0% { opacity: 0; transform: translateY(8px) scale(0.8); }
    25% { opacity: 1; transform: translateY(-4px) scale(1.1); }
    100% { opacity: 0; transform: translateY(-28px) scale(1); }
  }

  .team-reset-btn {
    appearance: none;
    border: 1.5px solid var(--stroke);
    background: var(--glass);
    color: var(--muted);
    border-radius: var(--radius-md);
    padding: 0 12px;
    font-size: 0.84rem;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.14s ease;
  }

  .team-reset-btn:hover {
    background: #ffffff;
    color: var(--ink);
    border-color: var(--rose);
  }

  /* Màn hình câu hỏi */
  .quiz-card {
    padding: 20px 24px 22px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .quiz-meta-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
  }

  .chips-wrap {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }

  .chip {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 6px 12px;
    border-radius: 999px;
    font-size: 0.88rem;
    font-weight: 700;
  }

  .chip-count {
    background: #12313b;
    color: #ffffff;
  }

  .chip-subject {
    background: var(--sky-soft);
    color: #0369a1;
  }

  .chip-subject.is-tv {
    background: #fce7f3;
    color: #be185d;
  }

  .chip-level-basic {
    background: #dcfce7;
    color: #166534;
  }

  .chip-level-mid {
    background: #fef3c7;
    color: #92400e;
  }

  .chip-level-hard {
    background: #ffe4e6;
    color: #9f1239;
  }

  .timer-box {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 14px;
    border-radius: 999px;
    background: #f0fdf4;
    border: 1.5px solid #86efac;
    color: #166534;
    font-weight: 800;
    font-size: 1rem;
    font-variant-numeric: tabular-nums;
    min-width: 108px;
    justify-content: center;
  }

  .timer-box.warning {
    background: #fef3c7;
    border-color: #f59e0b;
    color: #92400e;
  }

  .timer-box.danger {
    background: #fee2e2;
    border-color: #ef4444;
    color: #b91c1c;
    animation: pulseDanger 0.7s infinite alternate;
  }

  .timer-box.unlimited {
    background: #f1f5f9;
    border-color: #cbd5e1;
    color: #475569;
    font-size: 0.9rem;
  }

  @keyframes pulseDanger {
    from { transform: scale(1); }
    to { transform: scale(1.04); }
  }

  .progress-track {
    width: 100%;
    height: 11px;
    background: rgba(15, 76, 92, 0.10);
    border-radius: 999px;
    overflow: hidden;
  }

  .progress-fill {
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, #0d7c66 0%, #0284c7 100%);
    border-radius: 999px;
    transition: width 0.3s ease;
  }

  .question-stage {
    background: rgba(255, 255, 255, 0.92);
    border: 1.5px solid rgba(15, 76, 92, 0.08);
    border-radius: var(--radius-md);
    padding: 20px 22px;
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.9);
  }

  .question-text {
    font-size: clamp(1.28rem, 2.35vw, 1.72rem);
    font-weight: 800;
    line-height: 1.42;
    color: var(--ink);
    white-space: pre-line;
  }

  .options-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
  }

  .option-btn {
    appearance: none;
    border: 2px solid rgba(15, 76, 92, 0.14);
    background: #ffffff;
    border-radius: 16px;
    padding: 15px 16px;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 14px;
    text-align: left;
    transition: transform 0.14s ease, border-color 0.14s ease, background 0.14s ease, box-shadow 0.14s ease;
    box-shadow: 0 4px 12px rgba(15, 76, 92, 0.06);
    min-height: 76px;
  }

  .option-btn:hover:not(:disabled) {
    border-color: var(--sky);
    background: #f0f9ff;
    transform: translateY(-2px);
    box-shadow: 0 8px 18px rgba(2, 132, 199, 0.14);
  }

  .option-btn:disabled {
    cursor: default;
  }

  .opt-letter {
    width: 44px;
    height: 44px;
    border-radius: 12px;
    background: #e0f2fe;
    color: #0369a1;
    font-size: 1.2rem;
    font-weight: 900;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .option-btn[data-index="1"] .opt-letter { background: #dcfce7; color: #166534; }
  .option-btn[data-index="2"] .opt-letter { background: #fef3c7; color: #92400e; }
  .option-btn[data-index="3"] .opt-letter { background: #fce7f3; color: #be185d; }

  .opt-text {
    font-size: clamp(1.06rem, 1.8vw, 1.3rem);
    font-weight: 700;
    color: var(--ink);
    line-height: 1.32;
    white-space: pre-line;
  }

  .option-btn.is-correct {
    background: var(--ok-bg);
    border-color: #16a34a;
    box-shadow: 0 8px 20px rgba(22, 163, 74, 0.22);
    animation: bounceCorrect 0.34s ease;
  }

  .option-btn.is-correct .opt-letter {
    background: #16a34a;
    color: #ffffff;
  }

  .option-btn.is-wrong {
    background: var(--bad-bg);
    border-color: #dc2626;
    animation: shakeWrong 0.36s ease;
  }

  .option-btn.is-wrong .opt-letter {
    background: #dc2626;
    color: #ffffff;
  }

  .option-btn.is-dim {
    opacity: 0.6;
  }

  @keyframes bounceCorrect {
    0% { transform: scale(1); }
    45% { transform: scale(1.025); }
    100% { transform: scale(1); }
  }

  @keyframes shakeWrong {
    0%, 100% { transform: translateX(0); }
    22% { transform: translateX(-6px); }
    48% { transform: translateX(6px); }
    74% { transform: translateX(-4px); }
  }

  /* Hộp phản hồi & giải thích */
  .feedback-box {
    display: none;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
    padding: 16px 20px;
    border-radius: var(--radius-md);
    border: 2px solid transparent;
    animation: fadeIn 0.22s ease;
  }

  .feedback-box.show {
    display: flex;
  }

  .feedback-box.ok {
    background: #f0fdf4;
    border-color: #86efac;
  }

  .feedback-box.bad {
    background: #fef2f2;
    border-color: #fca5a5;
  }

  .feedback-box.timeout {
    background: #fffbeb;
    border-color: #fcd34d;
  }

  .feedback-content {
    flex: 1;
    min-width: 240px;
  }

  .feedback-title {
    font-size: 1.15rem;
    font-weight: 800;
    margin-bottom: 4px;
  }

  .feedback-box.ok .feedback-title { color: #166534; }
  .feedback-box.bad .feedback-title { color: #991b1b; }
  .feedback-box.timeout .feedback-title { color: #92400e; }

  .feedback-explain {
    font-size: 1.02rem;
    line-height: 1.45;
    color: var(--ink);
  }

  .next-btn {
    appearance: none;
    border: none;
    background: linear-gradient(135deg, #0d7c66 0%, #0284c7 100%);
    color: #ffffff;
    padding: 13px 26px;
    border-radius: 14px;
    font-size: 1.06rem;
    font-weight: 800;
    cursor: pointer;
    box-shadow: 0 8px 18px rgba(13, 124, 102, 0.26);
    transition: transform 0.14s ease;
    white-space: nowrap;
  }

  .next-btn:hover {
    transform: translateY(-2px);
  }

  .quiz-hint-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.85rem;
    color: var(--muted);
    gap: 8px;
    flex-wrap: wrap;
  }

  /* Màn hình tổng kết */
  .result-card {
    padding: 26px 28px;
    display: flex;
    flex-direction: column;
    gap: 20px;
  }

  .result-header {
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
  }

  .stars-row {
    font-size: 2.3rem;
    letter-spacing: 6px;
    color: #f59e0b;
    filter: drop-shadow(0 3px 6px rgba(245, 158, 11, 0.35));
  }

  .result-header h2 {
    font-size: clamp(1.5rem, 3vw, 2.05rem);
    font-weight: 900;
    color: var(--ink);
  }

  .result-header p {
    font-size: 1.04rem;
    color: var(--muted);
  }

  .stats-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 12px;
  }

  .stat-tile {
    background: var(--glass-strong);
    border: 1.5px solid var(--stroke);
    border-radius: var(--radius-md);
    padding: 14px 12px;
    text-align: center;
  }

  .stat-val {
    font-size: 1.8rem;
    font-weight: 900;
    color: var(--primary);
    font-variant-numeric: tabular-nums;
  }

  .stat-tile.bad-tile .stat-val { color: var(--rose); }
  .stat-tile.sky-tile .stat-val { color: var(--sky); }
  .stat-tile.amber-tile .stat-val { color: var(--amber); }

  .stat-lbl {
    font-size: 0.88rem;
    color: var(--muted);
    font-weight: 600;
    margin-top: 2px;
  }

  .podium-box {
    background: var(--glass-strong);
    border: 1.5px solid var(--stroke);
    border-radius: var(--radius-md);
    padding: 16px 18px;
  }

  .podium-box h3,
  .review-box h3 {
    font-size: 1.08rem;
    font-weight: 800;
    margin-bottom: 12px;
    color: var(--ink);
  }

  .podium-list {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 10px;
  }

  .podium-item {
    border-radius: 14px;
    padding: 12px 14px;
    border: 1.5px solid var(--stroke);
    background: #f8fafc;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .podium-item.rank-1 {
    background: #fef9c3;
    border-color: #facc15;
  }

  .podium-rank {
    font-weight: 800;
    font-size: 0.96rem;
    color: var(--ink);
  }

  .podium-score {
    font-size: 1.35rem;
    font-weight: 900;
    color: var(--primary);
  }

  .result-actions {
    display: flex;
    justify-content: center;
    gap: 12px;
    flex-wrap: wrap;
  }

  .review-box {
    background: var(--glass-strong);
    border: 1.5px solid var(--stroke);
    border-radius: var(--radius-md);
    padding: 16px 18px;
    max-height: 360px;
    overflow-y: auto;
  }

  .review-item {
    padding: 12px 0;
    border-bottom: 1px dashed rgba(15, 76, 92, 0.16);
  }

  .review-item:last-child {
    border-bottom: none;
    padding-bottom: 0;
  }

  .review-q {
    font-weight: 700;
    font-size: 0.98rem;
    color: var(--ink);
    margin-bottom: 4px;
  }

  .review-a {
    font-size: 0.92rem;
    color: var(--muted);
    line-height: 1.45;
  }

  .review-a .wrong-txt { color: var(--bad); font-weight: 700; }
  .review-a .right-txt { color: var(--ok); font-weight: 700; }

  /* Chân trang */
  .site-footer {
    text-align: center;
    padding: 10px 16px;
    font-size: 0.9rem;
    font-weight: 600;
    color: #2c4e59;
    background: rgba(255, 255, 255, 0.65);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.85);
    border-radius: 14px;
  }

  /* Responsive */
  @media (max-width: 920px) {
    .grade-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    .options-row-grid { grid-template-columns: 1fr; }
    .teams-bar { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .team-reset-btn { padding: 10px; }
    .stats-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .podium-list { grid-template-columns: 1fr; }
  }

  @media (max-width: 640px) {
    .app-shell { padding: 10px 12px 18px; }
    .grade-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .options-grid { grid-template-columns: 1fr; }
    .teams-bar { grid-template-columns: 1fr; }
    .setup-card, .quiz-card, .result-card { padding: 16px; }
    .start-btn { width: 100%; justify-content: center; }
  }

  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
      animation-duration: 0.01ms !important;
      transition-duration: 0.01ms !important;
    }
  }
</style>
</head>
<body>

<!-- Họa tiết SVG vùng cao Sin Suối Hồ -->
<div class="bg-scene" aria-hidden="true">
  <!-- Cành hoa đào góc trái -->
  <svg class="bg-blossom-left" viewBox="0 0 260 200" fill="none" xmlns="http://www.w3.org/2000/svg">
    <path d="M-10 30 Q65 45 128 92 Q165 118 220 124" stroke="#9c6f56" stroke-width="4" stroke-linecap="round" opacity="0.55"/>
    <path d="M72 56 Q105 26 146 22" stroke="#9c6f56" stroke-width="2.5" stroke-linecap="round" opacity="0.45"/>
    <g fill="#f9a8d4" opacity="0.85">
      <circle cx="80" cy="52" r="8"/><circle cx="91" cy="46" r="8"/><circle cx="91" cy="59" r="8"/><circle cx="76" cy="64" r="8"/><circle cx="67" cy="54" r="8"/>
    </g>
    <circle cx="81" cy="55" r="3.5" fill="#fde047"/>
    <g fill="#fbcfe8" opacity="0.9">
      <circle cx="144" cy="24" r="7"/><circle cx="154" cy="19" r="7"/><circle cx="154" cy="30" r="7"/><circle cx="140" cy="33" r="7"/><circle cx="133" cy="25" r="7"/>
    </g>
    <circle cx="145" cy="26" r="3" fill="#facc15"/>
    <g fill="#f9a8d4" opacity="0.8">
      <circle cx="176" cy="112" r="8"/><circle cx="187" cy="107" r="8"/><circle cx="187" cy="119" r="8"/><circle cx="172" cy="123" r="8"/><circle cx="164" cy="113" r="8"/>
    </g>
    <circle cx="177" cy="115" r="3.5" fill="#fde047"/>
    <circle cx="122" cy="84" r="5" fill="#f472b6" opacity="0.7"/>
    <circle cx="216" cy="122" r="4.5" fill="#f9a8d4" opacity="0.7"/>
  </svg>

  <!-- Nhành địa lan tinh tế góc phải -->
  <svg class="bg-blossom-right" viewBox="0 0 240 190" fill="none" xmlns="http://www.w3.org/2000/svg">
    <path d="M250 18 Q185 48 140 105 Q118 132 76 148" stroke="#2f855a" stroke-width="3.2" stroke-linecap="round" opacity="0.45"/>
    <path d="M210 24 Q170 2 128 18" stroke="#48bb78" stroke-width="2.2" stroke-linecap="round" opacity="0.38"/>
    <g fill="#d1fae5" stroke="#0d7c66" stroke-width="1" opacity="0.8">
      <ellipse cx="142" cy="96" rx="12" ry="5" transform="rotate(-30 142 96)"/>
      <ellipse cx="156" cy="102" rx="12" ry="5" transform="rotate(28 156 102)"/>
      <ellipse cx="148" cy="112" rx="11" ry="4.5" transform="rotate(88 148 112)"/>
    </g>
    <circle cx="149" cy="102" r="3.2" fill="#f59e0b"/>
    <g fill="#fef3c7" stroke="#d97706" stroke-width="0.9" opacity="0.78">
      <ellipse cx="102" cy="134" rx="10" ry="4.5" transform="rotate(-24 102 134)"/>
      <ellipse cx="114" cy="141" rx="10" ry="4.5" transform="rotate(32 114 141)"/>
      <ellipse cx="106" cy="149" rx="9" ry="4" transform="rotate(84 106 149)"/>
    </g>
    <circle cx="107" cy="140" r="2.8" fill="#fb7185"/>
  </svg>

  <!-- Núi và ruộng bậc thang nhiều lớp ở đáy -->
  <svg class="bg-mountains" viewBox="0 0 1440 280" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
    <!-- Mây nhẹ -->
    <ellipse cx="230" cy="70" rx="110" ry="20" fill="#ffffff" opacity="0.55"/>
    <ellipse cx="1180" cy="54" rx="135" ry="22" fill="#ffffff" opacity="0.52"/>
    <ellipse cx="760" cy="40" rx="95" ry="15" fill="#ffffff" opacity="0.45"/>
    <!-- Dãy núi xa -->
    <path d="M0 190 Q180 85 370 155 T780 120 T1160 150 T1440 105 L1440 280 L0 280 Z" fill="#a7d7d0" opacity="0.36"/>
    <!-- Đồi giữa -->
    <path d="M0 215 Q240 125 490 190 T990 150 T1440 185 L1440 280 L0 280 Z" fill="#7fc8b8" opacity="0.32"/>
    <!-- Đường cong ruộng bậc thang -->
    <path d="M0 232 Q310 165 650 220 T1440 198 L1440 280 L0 280 Z" fill="#4db69c" opacity="0.24"/>
    <path d="M0 248 Q260 205 560 242 T1120 226 T1440 242" stroke="#ffffff" stroke-width="2" fill="none" opacity="0.45"/>
    <path d="M0 262 Q320 225 690 258 T1440 246" stroke="#ffffff" stroke-width="1.6" fill="none" opacity="0.38"/>
    <path d="M0 258 Q350 222 760 254 T1440 240 L1440 280 L0 280 Z" fill="#0d7c66" opacity="0.16"/>
  </svg>
</div>

<canvas id="confettiCanvas" aria-hidden="true"></canvas>

<div class="app-shell">
  <!-- Thanh điều khiển trên cùng -->
  <header class="topbar">
    <div class="brand">
      <!-- Logo SVG trường học -->
      <svg class="brand-emblem" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
        <rect x="2" y="2" width="60" height="60" rx="18" fill="url(#emblemGrad)"/>
        <path d="M12 44 L26 24 L35 36 L43 27 L52 44 Z" fill="#ffffff" fill-opacity="0.28"/>
        <circle cx="44" cy="18" r="6" fill="#fde047"/>
        <path d="M18 44 Q25 40 32 45 Q39 40 46 44 L46 31 Q39 27 32 32 Q25 27 18 31 Z" fill="#ffffff"/>
        <path d="M32 32 L32 45" stroke="#0d7c66" stroke-width="2"/>
        <defs>
          <linearGradient id="emblemGrad" x1="2" y1="2" x2="62" y2="62" gradientUnits="userSpaceOnUse">
            <stop stop-color="#0d7c66"/>
            <stop offset="1" stop-color="#0284c7"/>
          </linearGradient>
        </defs>
      </svg>
      <div class="brand-text">
        <h1>Ôn tập Học kỳ I — Toán &amp; Tiếng Việt Tiểu học</h1>
        <p>Trường PTDTBT TH&amp;THCS Sin Suối Hồ · Lai Châu (GDPT 2018 · Offline)</p>
      </div>
    </div>

    <div class="top-actions">
      <button type="button" class="ctrl-btn" id="soundToggleBtn" title="Bật hoặc tắt âm thanh">
        <span id="soundIcon"></span>
        <span id="soundLabel">Âm thanh: Bật</span>
      </button>
      <button type="button" class="ctrl-btn" id="fullscreenBtn" title="Chuyển chế độ toàn màn hình">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M8 3H5a2 2 0 0 0-2 2v3m18 0V5a2 2 0 0 0-2-2h-3m0 18h3a2 2 0 0 0 2-2v-3M3 16v3a2 2 0 0 0 2 2h3"/></svg>
        <span id="fullscreenLabel">Toàn màn hình</span>
      </button>
      <button type="button" class="ctrl-btn" id="homeBtn" title="Quay về chọn lớp và môn">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10.5L12 3l9 7.5"/><path d="M5 10v10h14V10"/></svg>
        <span>Đổi lớp/môn</span>
      </button>
      <button type="button" class="ctrl-btn" id="restartBtn" title="Làm lại lượt mới">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 1 1-2.64-6.36"/><polyline points="21 3 21 9 15 9"/></svg>
        <span>Làm lại lượt mới</span>
      </button>
    </div>
  </header>

  <!-- MÀN HÌNH 1: CHỌN NHANH -->
  <main id="setupScreen" class="screen active">
    <section class="glass-panel setup-card">
      <div class="setup-hero">
        <div>
          <h2>Chọn bài ôn tập trên lớp</h2>
          <p>Hỗ trợ trình chiếu máy chiếu, bảng tương tác, thi đua 3 Tổ và chạy 100% không cần mạng.</p>
        </div>
        <div class="bank-badge" id="bankTotalBadge">📚 Ngân hàng: 500 câu hỏi</div>
      </div>

      <div class="setup-section">
        <div class="section-label">1. Chọn khối lớp</div>
        <div class="grade-grid" id="gradeSelector"></div>
      </div>

      <div class="options-row-grid">
        <div class="setup-section">
          <div class="section-label">2. Chọn môn học</div>
          <div class="pill-group" id="subjectSelector">
            <button type="button" class="pill-btn selected" data-value="Toán">Toán</button>
            <button type="button" class="pill-btn" data-value="Tiếng Việt">Tiếng Việt</button>
            <button type="button" class="pill-btn" data-value="Cả hai">Cả hai môn</button>
          </div>
        </div>

        <div class="setup-section">
          <div class="section-label">3. Chọn mức độ</div>
          <div class="pill-group" id="levelSelector">
            <button type="button" class="pill-btn selected" data-value="Tất cả">Tất cả</button>
            <button type="button" class="pill-btn" data-value="Cơ bản">Cơ bản</button>
            <button type="button" class="pill-btn" data-value="Khá giỏi">Khá giỏi</button>
          </div>
        </div>

        <div class="setup-section">
          <div class="section-label">4. Số câu mỗi lượt chơi</div>
          <div class="pill-group" id="countSelector">
            <button type="button" class="pill-btn selected" data-value="10">10 câu</button>
            <button type="button" class="pill-btn" data-value="20">20 câu</button>
            <button type="button" class="pill-btn" data-value="30">30 câu</button>
            <button type="button" class="pill-btn" data-value="50">50 câu</button>
          </div>
        </div>

        <div class="setup-section">
          <div class="section-label">5. Đồng hồ đếm ngược</div>
          <div class="pill-group" id="timerSelector">
            <button type="button" class="pill-btn" data-value="15">15 giây</button>
            <button type="button" class="pill-btn selected" data-value="30">30 giây</button>
            <button type="button" class="pill-btn" data-value="0">Không giới hạn</button>
          </div>
        </div>
      </div>

      <div class="setup-footer">
        <div class="pool-info" id="poolInfo"></div>
        <button type="button" class="start-btn" id="startBtn">
          <span>Bắt đầu ôn tập</span>
          <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>
        </button>
      </div>
    </section>
  </main>

  <!-- MÀN HÌNH 2: CHƠI / TRÌNH CHIẾU LỚP HỌC -->
  <main id="quizScreen" class="screen">
    <!-- Bảng điểm thi đua 3 Tổ -->
    <section class="teams-bar" aria-label="Bảng điểm thi đua 3 Tổ">
      <div class="team-card active-team" data-team="0" tabindex="0" role="button" aria-label="Chọn Tổ 1 đang trả lời">
        <div class="team-left">
          <div class="team-name-row">
            <span class="team-dot"></span>
            <span class="team-name">Tổ 1</span>
          </div>
          <span class="team-turn" id="teamTurn0">Đang trả lời</span>
        </div>
        <div class="team-score" id="teamScore0">0</div>
        <div class="team-btns">
          <button type="button" class="score-btn plus" data-team="0" data-delta="10" title="Cộng 10 điểm cho Tổ 1">+10</button>
          <button type="button" class="score-btn minus" data-team="0" data-delta="-5" title="Trừ 5 điểm cho Tổ 1">-5</button>
        </div>
      </div>

      <div class="team-card" data-team="1" tabindex="0" role="button" aria-label="Chọn Tổ 2 đang trả lời">
        <div class="team-left">
          <div class="team-name-row">
            <span class="team-dot"></span>
            <span class="team-name">Tổ 2</span>
          </div>
          <span class="team-turn" id="teamTurn1"></span>
        </div>
        <div class="team-score" id="teamScore1">0</div>
        <div class="team-btns">
          <button type="button" class="score-btn plus" data-team="1" data-delta="10" title="Cộng 10 điểm cho Tổ 2">+10</button>
          <button type="button" class="score-btn minus" data-team="1" data-delta="-5" title="Trừ 5 điểm cho Tổ 2">-5</button>
        </div>
      </div>

      <div class="team-card" data-team="2" tabindex="0" role="button" aria-label="Chọn Tổ 3 đang trả lời">
        <div class="team-left">
          <div class="team-name-row">
            <span class="team-dot"></span>
            <span class="team-name">Tổ 3</span>
          </div>
          <span class="team-turn" id="teamTurn2"></span>
        </div>
        <div class="team-score" id="teamScore2">0</div>
        <div class="team-btns">
          <button type="button" class="score-btn plus" data-team="2" data-delta="10" title="Cộng 10 điểm cho Tổ 3">+10</button>
          <button type="button" class="score-btn minus" data-team="2" data-delta="-5" title="Trừ 5 điểm cho Tổ 3">-5</button>
        </div>
      </div>

      <button type="button" class="team-reset-btn" id="resetScoresBtn" title="Đặt lại điểm 3 Tổ về 0">Đặt lại<br>điểm</button>
    </section>

    <!-- Khung câu hỏi chính -->
    <section class="glass-panel quiz-card">
      <div class="quiz-meta-row">
        <div class="chips-wrap">
          <span class="chip chip-count" id="qCounterChip">Câu 1 / 10</span>
          <span class="chip chip-subject" id="qSubjectChip">Lớp 1 · Toán</span>
          <span class="chip chip-level-basic" id="qLevelChip">Cơ bản</span>
        </div>
        <div class="timer-box" id="timerBox">⏱ 30s</div>
      </div>

      <div class="progress-track" aria-hidden="true">
        <div class="progress-fill" id="progressFill"></div>
      </div>

      <div class="question-stage">
        <div class="question-text" id="questionText">Đang tải câu hỏi...</div>
      </div>

      <div class="options-grid" id="optionsGrid"></div>

      <div class="feedback-box" id="feedbackBox" role="status" aria-live="polite">
        <div class="feedback-content">
          <div class="feedback-title" id="feedbackTitle"></div>
          <div class="feedback-explain" id="feedbackExplain"></div>
        </div>
        <button type="button" class="next-btn" id="nextBtn">Câu tiếp theo</button>
      </div>

      <div class="quiz-hint-bar">
        <span>Mẹo: Bấm thẻ Tổ ở trên để đổi lượt trả lời · Trả lời đúng tự động cộng +10 điểm cho Tổ đang chọn.</span>
        <span>Phím tắt: <strong>1–4</strong> / <strong>A–D</strong> chọn đáp án · <strong>Enter</strong> / <strong>Space</strong> sang câu tiếp</span>
      </div>
    </section>
  </main>

  <!-- MÀN HÌNH 3: TỔNG KẾT -->
  <main id="resultScreen" class="screen">
    <section class="glass-panel result-card">
      <div class="result-header">
        <div class="stars-row" id="resultStars">★★★</div>
        <h2 id="resultHeadline">Hoàn thành lượt ôn tập!</h2>
        <p id="resultSubline"></p>
      </div>

      <div class="stats-grid">
        <div class="stat-tile">
          <div class="stat-val" id="resCorrect">0</div>
          <div class="stat-lbl">Câu trả lời đúng</div>
        </div>
        <div class="stat-tile bad-tile">
          <div class="stat-val" id="resWrong">0</div>
          <div class="stat-lbl">Câu cần ôn lại</div>
        </div>
        <div class="stat-tile sky-tile">
          <div class="stat-val" id="resAccuracy">0%</div>
          <div class="stat-lbl">Tỷ lệ chính xác</div>
        </div>
        <div class="stat-tile amber-tile">
          <div class="stat-val" id="resTotal">0</div>
          <div class="stat-lbl">Tổng số câu</div>
        </div>
      </div>

      <div class="podium-box">
        <h3>🏆 Bảng xếp hạng thi đua 3 Tổ</h3>
        <div class="podium-list" id="podiumList"></div>
      </div>

      <div class="result-actions">
        <button type="button" class="start-btn" id="resRestartBtn">Làm lại lượt mới</button>
        <button type="button" class="ctrl-btn" id="resHomeBtn" style="padding: 14px 26px; font-size: 1.05rem;">Đổi lớp/môn</button>
      </div>

      <div class="review-box" id="reviewBox" style="display:none;">
        <h3>📖 Xem lại các câu cần chú ý</h3>
        <div id="reviewList"></div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    Trường PTDTBT TH&amp;THCS Sin Suối Hồ - Ngân hàng 500 câu Ôn tập Học kỳ I (Offline)
  </footer>
</div>

<script>
const QUESTION_BANK = __QUESTION_BANK_JSON__;

(function () {
  "use strict";

  const LETTERS = ["A", "B", "C", "D"];
  const TEAM_NAMES = ["Tổ 1", "Tổ 2", "Tổ 3"];
  const TEAM_COLORS = ["#0284c7", "#0d7c66", "#d97706"];

  // Trạng thái ứng dụng
  const state = {
    grade: 1,
    subject: "Toán",
    level: "Tất cả",
    count: 10,
    timeLimit: 30,
    soundEnabled: true,
    teams: [0, 0, 0],
    activeTeam: 0,
    sessionQuestions: [],
    currentIndex: 0,
    answered: false,
    correctCount: 0,
    wrongRecords: [],
    timeLeft: 0,
    timerId: null,
    confettiId: null
  };

  // Đọc/ghi localStorage an toàn khi chạy file://
  function safeStorageGet(key) {
    try { return window.localStorage.getItem(key); } catch (e) { return null; }
  }
  function safeStorageSet(key, val) {
    try { window.localStorage.setItem(key, val); } catch (e) {}
  }

  const savedSound = safeStorageGet("ssh_ontap_sound");
  if (savedSound === "0") state.soundEnabled = false;

  // Web Audio API tự sinh âm thanh (không dùng .mp3 ngoài)
  let audioCtx = null;
  function getAudioCtx() {
    if (!state.soundEnabled) return null;
    if (!audioCtx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return null;
      audioCtx = new AC();
    }
    if (audioCtx.state === "suspended") {
      audioCtx.resume().catch(function () {});
    }
    return audioCtx;
  }

  function playTone(freq, duration, type, volume, startOffset) {
    const ctx = getAudioCtx();
    if (!ctx) return;
    const now = ctx.currentTime + (startOffset || 0);
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = type || "sine";
    osc.frequency.setValueAtTime(freq, now);
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.exponentialRampToValueAtTime(volume || 0.14, now + 0.015);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + duration);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start(now);
    osc.stop(now + duration + 0.02);
  }

  const sfx = {
    click: function () { playTone(520, 0.07, "triangle", 0.08, 0); },
    correct: function () {
      playTone(523.25, 0.14, "triangle", 0.16, 0);
      playTone(659.25, 0.14, "triangle", 0.16, 0.10);
      playTone(783.99, 0.24, "triangle", 0.18, 0.20);
    },
    wrong: function () {
      playTone(260, 0.16, "sawtooth", 0.09, 0);
      playTone(196, 0.26, "sawtooth", 0.09, 0.14);
    },
    tick: function () { playTone(880, 0.045, "sine", 0.05, 0); },
    timeout: function () {
      playTone(392, 0.18, "square", 0.08, 0);
      playTone(330, 0.28, "square", 0.08, 0.18);
    },
    finish: function () {
      const notes = [523.25, 659.25, 783.99, 1046.5];
      notes.forEach(function (f, i) {
        playTone(f, i === notes.length - 1 ? 0.42 : 0.16, "triangle", 0.16, i * 0.12);
      });
    },
    score: function (isPlus) {
      if (isPlus) playTone(740, 0.10, "sine", 0.10, 0);
      else playTone(280, 0.10, "sine", 0.09, 0);
    }
  };

  // Tham chiếu DOM
  const setupScreen = document.getElementById("setupScreen");
  const quizScreen = document.getElementById("quizScreen");
  const resultScreen = document.getElementById("resultScreen");
  const gradeSelector = document.getElementById("gradeSelector");
  const subjectSelector = document.getElementById("subjectSelector");
  const levelSelector = document.getElementById("levelSelector");
  const countSelector = document.getElementById("countSelector");
  const timerSelector = document.getElementById("timerSelector");
  const bankTotalBadge = document.getElementById("bankTotalBadge");
  const poolInfo = document.getElementById("poolInfo");
  const startBtn = document.getElementById("startBtn");
  const soundToggleBtn = document.getElementById("soundToggleBtn");
  const soundIcon = document.getElementById("soundIcon");
  const soundLabel = document.getElementById("soundLabel");
  const fullscreenBtn = document.getElementById("fullscreenBtn");
  const fullscreenLabel = document.getElementById("fullscreenLabel");
  const homeBtn = document.getElementById("homeBtn");
  const restartBtn = document.getElementById("restartBtn");
  const resetScoresBtn = document.getElementById("resetScoresBtn");
  const qCounterChip = document.getElementById("qCounterChip");
  const qSubjectChip = document.getElementById("qSubjectChip");
  const qLevelChip = document.getElementById("qLevelChip");
  const timerBox = document.getElementById("timerBox");
  const progressFill = document.getElementById("progressFill");
  const questionText = document.getElementById("questionText");
  const optionsGrid = document.getElementById("optionsGrid");
  const feedbackBox = document.getElementById("feedbackBox");
  const feedbackTitle = document.getElementById("feedbackTitle");
  const feedbackExplain = document.getElementById("feedbackExplain");
  const nextBtn = document.getElementById("nextBtn");
  const resRestartBtn = document.getElementById("resRestartBtn");
  const resHomeBtn = document.getElementById("resHomeBtn");
  const confettiCanvas = document.getElementById("confettiCanvas");

  // Hàm xáo trộn Fisher-Yates
  function shuffle(arr) {
    const copy = arr.slice();
    for (let i = copy.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      const tmp = copy[i];
      copy[i] = copy[j];
      copy[j] = tmp;
    }
    return copy;
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  // Cập nhật biểu tượng âm thanh
  function renderSoundButton() {
    if (state.soundEnabled) {
      soundIcon.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/></svg>';
      soundLabel.textContent = "Âm thanh: Bật";
      soundToggleBtn.classList.remove("is-muted");
    } else {
      soundIcon.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><line x1="23" y1="9" x2="17" y2="15"/><line x1="17" y1="9" x2="23" y2="15"/></svg>';
      soundLabel.textContent = "Âm thanh: Tắt";
      soundToggleBtn.classList.add("is-muted");
    }
  }

  // Chuyển màn hình
  function showScreen(target) {
    [setupScreen, quizScreen, resultScreen].forEach(function (el) {
      el.classList.toggle("active", el === target);
    });
    if (target !== resultScreen) stopConfetti();
    if (target !== quizScreen) stopTimer();
  }

  // Lọc câu hỏi theo cấu hình chọn
  function getFilteredPool() {
    return QUESTION_BANK.filter(function (q) {
      if (q.grade !== state.grade) return false;
      if (state.subject !== "Cả hai" && q.subject !== state.subject) return false;
      if (state.level === "Cơ bản" && q.level !== "Cơ bản") return false;
      if (state.level === "Khá giỏi" && q.level === "Cơ bản") return false;
      return true;
    });
  }

  // Khởi tạo danh sách chọn Lớp 1–5
  function buildGradeButtons() {
    bankTotalBadge.textContent = "📚 Ngân hàng: " + QUESTION_BANK.length + " câu hỏi";
    gradeSelector.innerHTML = "";
    for (let g = 1; g <= 5; g++) {
      const cnt = QUESTION_BANK.filter(function (q) { return q.grade === g; }).length;
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "grade-btn" + (g === state.grade ? " selected" : "");
      btn.dataset.grade = String(g);
      btn.innerHTML = '<span class="g-num">Lớp ' + g + '</span><span class="g-meta">' + cnt + ' câu hỏi</span>';
      btn.addEventListener("click", function () {
        sfx.click();
        state.grade = g;
        Array.prototype.forEach.call(gradeSelector.children, function (el) {
          el.classList.toggle("selected", Number(el.dataset.grade) === g);
        });
        updatePoolInfo();
      });
      gradeSelector.appendChild(btn);
    }
  }

  function bindPillGroup(container, onSelect) {
    container.addEventListener("click", function (e) {
      const btn = e.target.closest(".pill-btn");
      if (!btn) return;
      sfx.click();
      Array.prototype.forEach.call(container.querySelectorAll(".pill-btn"), function (el) {
        el.classList.toggle("selected", el === btn);
      });
      onSelect(btn.dataset.value);
      updatePoolInfo();
    });
  }

  function updatePoolInfo() {
    const pool = getFilteredPool();
    const subjLabel = state.subject === "Cả hai" ? "Toán & Tiếng Việt" : state.subject;
    const actualCount = Math.min(state.count, pool.length);
    let html = "Đang chọn: <strong>Lớp " + state.grade + " · " + subjLabel + " · " + state.level + "</strong> " +
      "— có <strong>" + pool.length + "</strong> câu phù hợp (sẽ chạy <strong>" + actualCount + "</strong> câu).";
    if (pool.length < state.count) {
      html += '<span class="pool-note">Lưu ý: Mức lọc hiện có ' + pool.length + ' câu nên hệ thống tự lấy tối đa ' + pool.length + ' câu.</span>';
    }
    poolInfo.innerHTML = html;
    startBtn.disabled = pool.length === 0;
  }

  // Bảng điểm thi đua 3 Tổ
  function renderTeams() {
    for (let i = 0; i < 3; i++) {
      const card = document.querySelector('.team-card[data-team="' + i + '"]');
      const scoreEl = document.getElementById("teamScore" + i);
      const turnEl = document.getElementById("teamTurn" + i);
      scoreEl.textContent = String(state.teams[i]);
      const isActive = i === state.activeTeam;
      card.classList.toggle("active-team", isActive);
      turnEl.textContent = isActive ? "Đang trả lời" : "Bấm để chọn";
    }
  }

  function addTeamScore(teamIdx, delta) {
    state.teams[teamIdx] += delta;
    renderTeams();
    const card = document.querySelector('.team-card[data-team="' + teamIdx + '"]');
    if (!card) return;
    const pop = document.createElement("span");
    pop.className = "score-pop";
    pop.textContent = (delta > 0 ? "+" : "") + delta;
    pop.style.color = delta > 0 ? "#16a34a" : "#dc2626";
    card.appendChild(pop);
    setTimeout(function () {
      if (pop.parentNode) pop.parentNode.removeChild(pop);
    }, 950);
  }

  // Bắt đầu lượt ôn tập mới
  function startSession() {
    const pool = getFilteredPool();
    if (!pool.length) return;
    const picked = shuffle(pool).slice(0, Math.min(state.count, pool.length));
    state.sessionQuestions = picked.map(function (q) {
      // Xáo trộn thứ tự 4 đáp án nhưng ánh xạ đúng đáp án đúng
      const pairs = q.options.map(function (text, idx) {
        return { text: text, isCorrect: idx === q.answer };
      });
      const shuffledPairs = shuffle(pairs);
      const newAnswerIdx = shuffledPairs.findIndex(function (p) { return p.isCorrect; });
      return {
        uid: q.uid,
        grade: q.grade,
        subject: q.subject,
        level: q.level,
        question: q.question,
        options: shuffledPairs.map(function (p) { return p.text; }),
        answer: newAnswerIdx,
        explanation: q.explanation
      };
    });
    state.currentIndex = 0;
    state.correctCount = 0;
    state.wrongRecords = [];
    state.answered = false;
    renderTeams();
    showScreen(quizScreen);
    renderQuestion();
  }

  // Đồng hồ đếm ngược
  function stopTimer() {
    if (state.timerId !== null) {
      clearInterval(state.timerId);
      state.timerId = null;
    }
  }

  function updateTimerDisplay() {
    timerBox.classList.remove("warning", "danger", "unlimited");
    if (state.timeLimit === 0) {
      timerBox.classList.add("unlimited");
      timerBox.textContent = "∞ Không giới hạn";
      return;
    }
    timerBox.textContent = "⏱ " + state.timeLeft + "s";
    if (state.timeLeft <= 5) {
      timerBox.classList.add("danger");
    } else if (state.timeLeft <= 10) {
      timerBox.classList.add("warning");
    }
  }

  function startTimer() {
    stopTimer();
    if (state.timeLimit === 0) {
      updateTimerDisplay();
      return;
    }
    state.timeLeft = state.timeLimit;
    updateTimerDisplay();
    state.timerId = setInterval(function () {
      if (state.answered) {
        stopTimer();
        return;
      }
      state.timeLeft -= 1;
      updateTimerDisplay();
      if (state.timeLeft > 0 && state.timeLeft <= 5) {
        sfx.tick();
      }
      if (state.timeLeft <= 0) {
        stopTimer();
        handleTimeout();
      }
    }, 1000);
  }

  function renderQuestion() {
    const q = state.sessionQuestions[state.currentIndex];
    const total = state.sessionQuestions.length;
    state.answered = false;

    qCounterChip.textContent = "Câu " + (state.currentIndex + 1) + " / " + total;
    qSubjectChip.textContent = "Lớp " + q.grade + " · " + q.subject;
    qSubjectChip.classList.toggle("is-tv", q.subject === "Tiếng Việt");

    qLevelChip.textContent = q.level;
    qLevelChip.className = "chip " + (
      q.level === "Cơ bản" ? "chip-level-basic" :
      q.level === "Thông hiểu" ? "chip-level-mid" : "chip-level-hard"
    );

    const pct = (state.currentIndex / total) * 100;
    progressFill.style.width = pct + "%";

    questionText.textContent = q.question;
    optionsGrid.innerHTML = "";
    q.options.forEach(function (optText, idx) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "option-btn";
      btn.dataset.index = String(idx);
      btn.innerHTML =
        '<span class="opt-letter">' + LETTERS[idx] + '</span>' +
        '<span class="opt-text">' + escapeHtml(optText) + '</span>';
      btn.addEventListener("click", function () {
        selectAnswer(idx);
      });
      optionsGrid.appendChild(btn);
    });

    feedbackBox.className = "feedback-box";
    nextBtn.textContent = state.currentIndex === total - 1 ? "Xem kết quả" : "Câu tiếp theo";
    startTimer();
  }

  function lockOptions(correctIdx, chosenIdx) {
    const btns = optionsGrid.querySelectorAll(".option-btn");
    Array.prototype.forEach.call(btns, function (btn, idx) {
      btn.disabled = true;
      if (idx === correctIdx) {
        btn.classList.add("is-correct");
      } else if (idx === chosenIdx) {
        btn.classList.add("is-wrong");
      } else {
        btn.classList.add("is-dim");
      }
    });
  }

  function showFeedback(kind, title, explain) {
    feedbackBox.className = "feedback-box show " + kind;
    feedbackTitle.textContent = title;
    feedbackExplain.textContent = explain;
    const total = state.sessionQuestions.length;
    progressFill.style.width = (((state.currentIndex + 1) / total) * 100) + "%";
  }

  function selectAnswer(chosenIdx) {
    if (state.answered) return;
    state.answered = true;
    stopTimer();

    const q = state.sessionQuestions[state.currentIndex];
    const isCorrect = chosenIdx === q.answer;
    lockOptions(q.answer, chosenIdx);

    if (isCorrect) {
      state.correctCount += 1;
      sfx.correct();
      addTeamScore(state.activeTeam, 10);
      showFeedback(
        "ok",
        "🎉 Chính xác! " + TEAM_NAMES[state.activeTeam] + " được cộng +10 điểm.",
        "Giải thích: " + q.explanation
      );
    } else {
      sfx.wrong();
      state.wrongRecords.push({
        question: q.question,
        chosen: LETTERS[chosenIdx] + ". " + q.options[chosenIdx],
        correct: LETTERS[q.answer] + ". " + q.options[q.answer],
        explanation: q.explanation,
        subject: q.subject
      });
      showFeedback(
        "bad",
        "❌ Chưa đúng rồi! Đáp án đúng là " + LETTERS[q.answer] + ".",
        "Giải thích: " + q.explanation
      );
    }
  }

  function handleTimeout() {
    if (state.answered) return;
    state.answered = true;
    sfx.timeout();

    const q = state.sessionQuestions[state.currentIndex];
    lockOptions(q.answer, -1);
    state.wrongRecords.push({
      question: q.question,
      chosen: "Hết thời gian (chưa chọn)",
      correct: LETTERS[q.answer] + ". " + q.options[q.answer],
      explanation: q.explanation,
      subject: q.subject
    });
    showFeedback(
      "timeout",
      "⏰ Hết giờ! Đáp án đúng là " + LETTERS[q.answer] + ".",
      "Giải thích: " + q.explanation
    );
  }

  function goNext() {
    if (!state.answered) return;
    sfx.click();
    if (state.currentIndex < state.sessionQuestions.length - 1) {
      state.currentIndex += 1;
      renderQuestion();
    } else {
      showResults();
    }
  }

  // Màn hình kết quả & pháo giấy
  function showResults() {
    const total = state.sessionQuestions.length;
    const correct = state.correctCount;
    const wrong = total - correct;
    const pct = total > 0 ? Math.round((correct / total) * 100) : 0;

    document.getElementById("resCorrect").textContent = String(correct);
    document.getElementById("resWrong").textContent = String(wrong);
    document.getElementById("resAccuracy").textContent = pct + "%";
    document.getElementById("resTotal").textContent = String(total);

    let stars = "★☆☆";
    let headline = "Cố gắng hơn ở lượt sau nhé!";
    if (pct >= 90) {
      stars = "★★★";
      headline = "Xuất sắc! Cả lớp học bài rất chắc!";
    } else if (pct >= 70) {
      stars = "★★☆";
      headline = "Làm rất tốt! Hãy ôn thêm vài câu chưa đúng nhé!";
    } else if (pct >= 50) {
      stars = "★★☆";
      headline = "Khá tốt! Luyện thêm một lượt nữa để nhớ sâu hơn!";
    }

    document.getElementById("resultStars").textContent = stars;
    document.getElementById("resultHeadline").textContent = headline;
    const subjLabel = state.subject === "Cả hai" ? "Toán & Tiếng Việt" : state.subject;
    document.getElementById("resultSubline").textContent =
      "Lớp " + state.grade + " · " + subjLabel + " · Mức độ: " + state.level;

    // Xếp hạng 3 Tổ
    const ranked = TEAM_NAMES.map(function (name, idx) {
      return { name: name, score: state.teams[idx], color: TEAM_COLORS[idx] };
    }).sort(function (a, b) { return b.score - a.score; });

    const podiumList = document.getElementById("podiumList");
    podiumList.innerHTML = "";
    const medals = ["🥇", "🥈", "🥉"];
    ranked.forEach(function (t, i) {
      const div = document.createElement("div");
      div.className = "podium-item" + (i === 0 && t.score > 0 ? " rank-1" : "");
      div.innerHTML =
        '<span class="podium-rank">' + medals[i] + ' ' + t.name + '</span>' +
        '<span class="podium-score" style="color:' + t.color + '">' + t.score + ' đ</span>';
      podiumList.appendChild(div);
    });

    // Xem lại câu sai
    const reviewBox = document.getElementById("reviewBox");
    const reviewList = document.getElementById("reviewList");
    if (state.wrongRecords.length > 0) {
      reviewBox.style.display = "block";
      reviewList.innerHTML = "";
      state.wrongRecords.forEach(function (rec, i) {
        const item = document.createElement("div");
        item.className = "review-item";
        item.innerHTML =
          '<div class="review-q">' + (i + 1) + '. [' + escapeHtml(rec.subject) + '] ' + escapeHtml(rec.question) + '</div>' +
          '<div class="review-a">Bạn chọn: <span class="wrong-txt">' + escapeHtml(rec.chosen) + '</span> · ' +
          'Đáp án đúng: <span class="right-txt">' + escapeHtml(rec.correct) + '</span><br>' +
          '<em>' + escapeHtml(rec.explanation) + '</em></div>';
        reviewList.appendChild(item);
      });
    } else {
      reviewBox.style.display = "none";
    }

    showScreen(resultScreen);
    sfx.finish();
    launchConfetti();
  }

  // Hiệu ứng pháo giấy Canvas JS thuần
  function stopConfetti() {
    if (state.confettiId !== null) {
      cancelAnimationFrame(state.confettiId);
      state.confettiId = null;
    }
    const ctx = confettiCanvas.getContext("2d");
    if (ctx) ctx.clearRect(0, 0, confettiCanvas.width, confettiCanvas.height);
  }

  function launchConfetti() {
    stopConfetti();
    const ctx = confettiCanvas.getContext("2d");
    if (!ctx) return;
    const dpr = window.devicePixelRatio || 1;
    function resize() {
      confettiCanvas.width = window.innerWidth * dpr;
      confettiCanvas.height = window.innerHeight * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    resize();

    const palette = ["#0d7c66", "#0284c7", "#f59e0b", "#ec4899", "#22c55e", "#f97316", "#8b5cf6"];
    const pieces = [];
    for (let i = 0; i < 140; i++) {
      pieces.push({
        x: Math.random() * window.innerWidth,
        y: -20 - Math.random() * window.innerHeight * 0.6,
        w: 6 + Math.random() * 8,
        h: 8 + Math.random() * 10,
        vx: (Math.random() - 0.5) * 3.5,
        vy: 2.2 + Math.random() * 4.2,
        rot: Math.random() * 360,
        vr: (Math.random() - 0.5) * 10,
        color: palette[i % palette.length]
      });
    }

    const startTime = performance.now();
    const duration = 5200;

    function frame(now) {
      const elapsed = now - startTime;
      ctx.clearRect(0, 0, window.innerWidth, window.innerHeight);
      const fade = elapsed > duration - 1200 ? Math.max(0, (duration - elapsed) / 1200) : 1;
      ctx.globalAlpha = fade;

      pieces.forEach(function (p) {
        p.x += p.vx;
        p.y += p.vy;
        p.rot += p.vr;
        if (p.y > window.innerHeight + 30 && elapsed < duration - 1400) {
          p.y = -20;
          p.x = Math.random() * window.innerWidth;
        }
        ctx.save();
        ctx.translate(p.x, p.y);
        ctx.rotate((p.rot * Math.PI) / 180);
        ctx.fillStyle = p.color;
        ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h);
        ctx.restore();
      });
      ctx.globalAlpha = 1;

      if (elapsed < duration) {
        state.confettiId = requestAnimationFrame(frame);
      } else {
        stopConfetti();
      }
    }
    state.confettiId = requestAnimationFrame(frame);
  }

  // Gắn sự kiện điều khiển
  soundToggleBtn.addEventListener("click", function () {
    state.soundEnabled = !state.soundEnabled;
    safeStorageSet("ssh_ontap_sound", state.soundEnabled ? "1" : "0");
    renderSoundButton();
    if (state.soundEnabled) sfx.click();
  });

  fullscreenBtn.addEventListener("click", function () {
    sfx.click();
    if (!document.fullscreenElement) {
      if (document.documentElement.requestFullscreen) {
        document.documentElement.requestFullscreen().catch(function () {});
      }
    } else if (document.exitFullscreen) {
      document.exitFullscreen().catch(function () {});
    }
  });

  document.addEventListener("fullscreenchange", function () {
    fullscreenLabel.textContent = document.fullscreenElement ? "Thoát toàn MH" : "Toàn màn hình";
  });

  homeBtn.addEventListener("click", function () {
    sfx.click();
    updatePoolInfo();
    showScreen(setupScreen);
  });

  resHomeBtn.addEventListener("click", function () {
    sfx.click();
    updatePoolInfo();
    showScreen(setupScreen);
  });

  restartBtn.addEventListener("click", function () {
    sfx.click();
    startSession();
  });

  resRestartBtn.addEventListener("click", function () {
    sfx.click();
    startSession();
  });

  startBtn.addEventListener("click", function () {
    sfx.click();
    startSession();
  });

  nextBtn.addEventListener("click", goNext);

  // Chọn Tổ & cộng/trừ điểm
  document.querySelectorAll(".score-btn").forEach(function (btn) {
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      const idx = Number(btn.dataset.team);
      const delta = Number(btn.dataset.delta);
      sfx.score(delta > 0);
      addTeamScore(idx, delta);
    });
  });

  document.querySelectorAll(".team-card").forEach(function (card) {
    function selectTeam() {
      const idx = Number(card.dataset.team);
      if (state.activeTeam !== idx) {
        state.activeTeam = idx;
        sfx.click();
        renderTeams();
      }
    }
    card.addEventListener("click", selectTeam);
    card.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        selectTeam();
      }
    });
  });

  resetScoresBtn.addEventListener("click", function () {
    state.teams = [0, 0, 0];
    sfx.click();
    renderTeams();
  });

  // Phím tắt tiện dụng cho giáo viên khi trình chiếu
  document.addEventListener("keydown", function (e) {
    if (!quizScreen.classList.contains("active")) return;
    if (e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA")) return;

    const key = e.key.toLowerCase();
    const keyMap = { "1": 0, "2": 1, "3": 2, "4": 3, "a": 0, "b": 1, "c": 2, "d": 3 };
    if (!state.answered && Object.prototype.hasOwnProperty.call(keyMap, key)) {
      e.preventDefault();
      selectAnswer(keyMap[key]);
    } else if (state.answered && (e.key === "Enter" || e.key === " ")) {
      e.preventDefault();
      goNext();
    }
  });

  // Khởi động
  bindPillGroup(subjectSelector, function (v) { state.subject = v; });
  bindPillGroup(levelSelector, function (v) { state.level = v; });
  bindPillGroup(countSelector, function (v) { state.count = Number(v); });
  bindPillGroup(timerSelector, function (v) { state.timeLimit = Number(v); });

  renderSoundButton();
  buildGradeButtons();
  updatePoolInfo();
  renderTeams();
})();
</script>
</body>
</html>
"""


def main():
    questions = load_and_validate()
    # Thoát </ thành <\/ để tuyệt đối an toàn khi nhúng JSON vào thẻ <script>
    json_payload = json.dumps(questions, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    final_html = HTML_TEMPLATE.replace("__QUESTION_BANK_JSON__", json_payload)
    OUTPUT_HTML.write_text(final_html, encoding="utf-8")
    size_kb = OUTPUT_HTML.stat().st_size / 1024
    print(f"📦 Đã đóng gói thành công: {OUTPUT_HTML}")
    print(f"📏 Dung lượng file HTML offline: {size_kb:.1f} KB (tích hợp {len(questions)} câu hỏi)")


if __name__ == "__main__":
    main()
