"""Đọc cau-hoi.txt -> sinh on-thi-tthcm.html (tự chứa, mở offline được).

Định dạng cau-hoi.txt:
  # Chương N: tiêu đề
  ? câu hỏi
  + đáp án đúng
  - đáp án sai (3 dòng)
  > giải thích / nguồn (tuỳ chọn)
Chạy: python3 build.py
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).parent
SLIDES = {
    1: "CHUONG  1- TTHCM.pdf",
    2: "CHUONG  2- TTHCM.pdf",
    3: "CHUONG  3- TTHCM.pdf",
    4: "CHUONG  4 - TTHCM.pdf",
    5: "CHUONG  5- TTHCM.pdf",
    6: "CHUONG  6- TTHCM.pdf",
}


def parse(text):
    chapters, qs, cur = [], [], None
    for n, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        tag, body = line[0], line[1:].strip()
        if tag == "#":
            m = re.match(r"Chương (\d+):\s*(.+)", body)
            if not m:
                sys.exit(f"Dòng {n}: tiêu đề chương sai định dạng")
            chapters.append({"n": int(m[1]), "t": m[2]})
        elif tag == "?":
            cur = {"c": chapters[-1]["n"], "q": body, "o": [], "e": "", "line": n}
            qs.append(cur)
        elif tag in "+-":
            # đáp án đúng luôn ở o[0]; HTML tự xáo trộn khi hiển thị
            (cur["o"].insert(0, body) if tag == "+" else cur["o"].append(body))
            cur.setdefault("ok", 0)
            cur["ok"] += tag == "+"
        elif tag == ">":
            cur["e"] = body
        else:
            sys.exit(f"Dòng {n}: không hiểu ký tự đầu '{tag}'")
    for q in qs:
        if q.get("ok") != 1 or len(q["o"]) != 4 or len(set(q["o"])) != 4:
            sys.exit(f"Dòng {q['line']}: cần đúng 1 đáp án '+' và 4 phương án khác nhau")
        del q["ok"], q["line"]
    return chapters, qs


def main():
    chapters, qs = parse((ROOT / "cau-hoi.txt").read_text(encoding="utf-8"))
    chapters = [{**c, "pdf": SLIDES[c["n"]]} for c in chapters]
    data = json.dumps({"ch": chapters, "qs": qs}, ensure_ascii=False, separators=(",", ":"))
    html = TEMPLATE.replace("/*DATA*/null", data.replace("</", "<\\/"))
    (ROOT / "on-thi-tthcm.html").write_text(html, encoding="utf-8")
    per = {c["n"]: sum(q["c"] == c["n"] for q in qs) for c in chapters}
    print(f"OK: {len(qs)} câu", per)


TEMPLATE = r"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#b3261e">
<meta name="description" content="803 câu ôn Tư tưởng Hồ Chí Minh theo 6 chương. Flashcard, luyện tập và thi thử ngay trên điện thoại.">
<meta name="apple-mobile-web-app-capable" content="yes">
<link rel="manifest" href="./manifest.webmanifest">
<link rel="icon" href="./icon.svg" type="image/svg+xml">
<title>Ôn thi TTHCM</title>
<style>
:root{--bg:#f6f5f2;--card:#fff;--ink:#1d1d1f;--mute:#6b6b70;--line:#e3e1dc;--acc:#b3261e;--acc2:#8c1d17;
--ok:#1e7d3a;--okbg:#e6f4ea;--bad:#b3261e;--badbg:#fce8e6;--sel:#fff4d6;--shadow:0 1px 3px rgba(0,0,0,.06)}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#141416;--card:#1e1e21;--ink:#ececee;--mute:#a1a1a8;
--line:#333338;--acc:#f2766b;--acc2:#ff9b92;--ok:#6fcf8a;--okbg:#17321f;--bad:#f2766b;--badbg:#3a1a18;--sel:#3a3320;--shadow:none}}
:root[data-theme="dark"]{--bg:#141416;--card:#1e1e21;--ink:#ececee;--mute:#a1a1a8;--line:#333338;--acc:#f2766b;--acc2:#ff9b92;
--ok:#6fcf8a;--okbg:#17321f;--bad:#f2766b;--badbg:#3a1a18;--sel:#3a3320;--shadow:none}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif}
.wrap{max-width:760px;margin:0 auto;padding:16px 16px 80px}
header{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:4px 0 16px}
h1{font-size:20px;margin:0;letter-spacing:-.01em}
h1 small{display:block;font-size:13px;font-weight:400;color:var(--mute)}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;margin-bottom:14px;box-shadow:var(--shadow)}
h2{font-size:16px;margin:0 0 10px}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chip{display:flex;align-items:flex-start;gap:8px;border:1px solid var(--line);border-radius:10px;padding:8px 10px;cursor:pointer;flex:1 1 300px;font-size:14px}
.chip input{margin-top:3px;accent-color:var(--acc)}
.chip b{white-space:nowrap}
.chip .n{color:var(--mute);margin-left:auto;white-space:nowrap}
.chapter-card{flex:1 1 300px;border:1px solid var(--line);border-radius:10px;padding:10px}
.chapter-card:has(input:checked){border-color:var(--acc);background:var(--bg)}
.chapter-card .chip{border:0;padding:0;flex:none}
.chapter-actions{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0 0 22px;align-items:center}
.chapter-actions button,.chapter-actions a{font-size:13px;padding:5px 9px}
a{color:var(--acc)}
.chapter-actions a{display:inline-block}
.chapter-context{margin:0 0 12px;padding:10px 12px;background:var(--bg);border-radius:8px;font-size:14px}
.chapter-context b{display:block;margin-bottom:4px}
.browse-controls{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;align-items:center}
select{font:inherit;max-width:100%;min-width:0;padding:8px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);flex:1}
.chapter-results{margin-top:24px}
.chapter-results h2{font-size:17px;margin:0 0 8px}
.chapter-results .meta{margin-bottom:10px}
.chapter-results .li:last-child{padding-bottom:0}
.flash-intro{border-color:var(--acc)}
.flash-intro h2{font-size:22px;margin-bottom:6px}
.flash-intro .row{margin-top:14px}
.flash-intro button{min-height:48px}
.flashcard{display:block;width:100%;padding:0;text-align:left;border:0;border-radius:20px;background:transparent;color:var(--ink);cursor:pointer;overflow-wrap:anywhere;touch-action:pan-y;perspective:1200px}
.flash-inner{display:grid;transform-style:preserve-3d;transition:transform .55s cubic-bezier(.22,.68,.2,1)}
.flashcard[aria-pressed="true"] .flash-inner{transform:rotateY(180deg)}
.flashcard.instant .flash-inner{transition:none}
.flash-face{display:block;grid-area:1/1;min-width:0;min-height:340px;padding:24px;border:1px solid var(--line);border-radius:20px;background:var(--card);box-shadow:var(--shadow);backface-visibility:hidden;-webkit-backface-visibility:hidden}
.flash-front{transform:rotateY(0deg)}
.flash-back{transform:rotateY(180deg);border-color:var(--ok);background:var(--okbg)}
.flash-label{display:block;font-size:13px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--mute);margin-bottom:16px}
.flash-question{display:block;font-size:21px;font-weight:650;line-height:1.5;margin-bottom:18px}
.flash-options{display:grid;gap:10px}
.flash-option{display:block;padding:10px 12px;border:1px solid var(--line);border-radius:10px;font-size:16px;line-height:1.5}
.flash-answer{display:block;font-size:21px;font-weight:650;color:var(--ok);line-height:1.5}
.flash-explanation{display:block;font-size:16px;line-height:1.65;margin-top:20px;white-space:pre-line}
.flash-hint{display:block;text-align:center;font-size:13px;color:var(--mute);margin-top:20px}
.flash-tools{position:sticky;bottom:0;background:var(--bg);padding:12px 0 max(12px,env(safe-area-inset-bottom));margin-top:12px}
.flash-tools .row{display:flex;gap:10px}
.flash-tools .row>button{flex:1;min-height:52px;font-weight:600}
.flash-tools .nav{margin-top:8px}
.flash-tools .nav button{min-height:44px}
.flash-known{background:var(--okbg);border-color:var(--ok);color:var(--ok)}
.flash-again{background:var(--sel);border-color:#c99d38}
.flash-status{font-size:14px;color:var(--mute);margin:10px 0}
.flash-summary .row{justify-content:center;margin-top:18px}
@media(max-width:480px){.wrap{padding:12px 12px 30px}.flash-face{padding:20px;min-height:320px}.flash-question,.flash-answer{font-size:19px}.flash-tools{margin-left:-2px;margin-right:-2px}.chapter-actions{margin-left:0}.chapter-actions button{min-height:44px;font-size:14px}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
button,.btn{font:inherit;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:10px;padding:10px 14px;cursor:pointer}
button:hover{border-color:var(--mute)}
button.pri{background:var(--acc);border-color:var(--acc);color:#fff;font-weight:600}
button.pri:hover{background:var(--acc2)}
button:disabled{opacity:.45;cursor:default}
.opt:disabled{opacity:1}
button:focus-visible,.opt:focus-visible,a:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.ghost{border:none;background:none;color:var(--mute);padding:6px 8px}
label.opt-line{display:flex;gap:8px;align-items:center;font-size:14px;cursor:pointer}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;text-align:center}
.stats div{border:1px solid var(--line);border-radius:10px;padding:10px 4px}
.stats b{display:block;font-size:22px;font-variant-numeric:tabular-nums}
.stats span{font-size:12px;color:var(--mute)}
.bar{height:6px;background:var(--line);border-radius:3px;overflow:hidden;margin:8px 0 14px}
.bar i{display:block;height:100%;background:var(--acc);transition:width .2s}
.meta{display:flex;justify-content:space-between;font-size:13px;color:var(--mute);gap:8px;flex-wrap:wrap}
.timer{font-variant-numeric:tabular-nums;font-weight:600;color:var(--ink)}
.q{font-size:18px;font-weight:600;margin:6px 0 14px;line-height:1.45}
.opt{display:flex;gap:10px;width:100%;text-align:left;margin:8px 0;padding:12px 14px;border-radius:12px;line-height:1.45}
.opt .k{flex:none;width:24px;height:24px;border-radius:50%;border:1px solid var(--line);display:grid;place-items:center;font-size:13px;font-weight:600;color:var(--mute)}
.opt.sel{background:var(--sel);border-color:#d9a400}
.opt.ok{background:var(--okbg);border-color:var(--ok)}
.opt.ok .k{background:var(--ok);border-color:var(--ok);color:#fff}
.opt.bad{background:var(--badbg);border-color:var(--bad)}
.opt.bad .k{background:var(--bad);border-color:var(--bad);color:#fff}
.exp{margin-top:12px;padding:10px 12px;border-left:3px solid var(--acc);background:var(--bg);border-radius:6px;font-size:14px;color:var(--mute)}
.exp b{color:var(--ink)}
.nav{display:flex;justify-content:space-between;gap:8px;margin-top:14px}
.grid{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.grid button{width:38px;height:34px;padding:0;font-size:13px;border-radius:8px}
.grid .done{background:var(--sel)}.grid .g-ok{background:var(--okbg);border-color:var(--ok)}.grid .g-bad{background:var(--badbg);border-color:var(--bad)}
.grid .cur{outline:2px solid var(--acc)}
.big{font-size:44px;font-weight:700;text-align:center;margin:4px 0;font-variant-numeric:tabular-nums}
.center{text-align:center}
.mute{color:var(--mute);font-size:14px}
.tag{display:inline-block;font-size:12px;padding:1px 8px;border-radius:999px;border:1px solid var(--line);color:var(--mute);margin-right:6px}
input[type=search]{font:inherit;width:100%;padding:10px 12px;border-radius:10px;border:1px solid var(--line);background:var(--card);color:var(--ink)}
.li{border-top:1px solid var(--line);padding:12px 0}
.li .a{color:var(--ok);font-weight:600}
mark{background:var(--sel);color:inherit}
.hidden{display:none!important}
kbd{font:12px ui-monospace,monospace;border:1px solid var(--line);border-radius:4px;padding:0 4px}
@media (max-width:480px){.q{font-size:17px}.big{font-size:36px}}
</style>
</head>
<body>
<div class="wrap">
<header>
  <h1>Ôn thi Tư tưởng Hồ Chí Minh<small>SP1037 · Bách Khoa · Ôn theo 6 chương trong slide</small></h1>
  <button class="ghost" id="themeBtn" title="Đổi giao diện sáng/tối" aria-label="Đổi giao diện">◐</button>
</header>

<section id="home">
  <div class="card flash-intro">
    <h2>Mỗi ngày, nhớ thêm một ít.</h2>
    <div class="mute">Flashcard theo 6 chương · Chạm để lật đáp án · Ôn ngay trên điện thoại</div>
    <div class="row"><button class="pri" id="startFlash">Bắt đầu flashcard</button><button id="resumeFlash" class="hidden">Ôn tiếp</button></div>
    <p class="flash-status" id="flashHomeStats"></p>
    <p class="mute" style="margin-bottom:0">Chọn chương bên dưới. Có thể thêm trang vào màn hình chính để mở nhanh.</p>
  </div>
  <div class="card">
    <h2>Chọn chương</h2>
    <p class="mute">Chọn Trắc nghiệm ở từng chương để làm bài và chấm điểm khi nộp. Có thể đánh dấu nhiều chương để ôn chung.</p>
    <div class="chips" id="chapters"></div>
    <div class="row" style="margin-top:10px">
      <button class="ghost" id="allCh">Chọn tất cả</button><button class="ghost" id="noneCh">Bỏ chọn</button>
      <label class="opt-line" style="margin-left:auto"><input type="checkbox" id="onlyExam"> Chỉ câu có trong đề thi / quiz</label>
    </div>
    <p class="mute" id="selectionSummary" aria-live="polite"></p>
  </div>
  <div class="card">
    <h2>Chế độ</h2>
    <div class="row">
      <button class="pri" id="startPractice">Luyện tập</button>
      <button id="startQuiz">Trắc nghiệm các chương đã chọn</button>
      <button id="startExam">Thi thử 40 câu · 50 phút</button>
      <button id="startWrong">Ôn câu đã sai (<span id="wrongN">0</span>)</button>
      <button id="startBrowse">Xem đáp án theo chương</button>
    </div>
    <p class="mute" style="margin:10px 0 0">Trắc nghiệm: làm toàn bộ câu của chương, không giới hạn thời gian, nộp bài để xem điểm. Luyện tập: chọn là biết đúng sai ngay. Thi thử: 40 câu, 50 phút.
    Phím tắt: <kbd>1</kbd>–<kbd>4</kbd> chọn, <kbd>Enter</kbd>/<kbd>→</kbd> câu tiếp, <kbd>←</kbd> câu trước.</p>
  </div>
  <div class="card">
    <h2>Tiến độ của bạn</h2>
    <div class="stats">
      <div><b id="stSeen">0</b><span>câu đã làm</span></div>
      <div><b id="stAcc">–</b><span>tỉ lệ đúng</span></div>
      <div><b id="stTotal">0</b><span>tổng số câu</span></div>
    </div>
    <div class="row" style="margin-top:10px"><button class="ghost" id="resetBtn">Xoá tiến độ</button></div>
  </div>
</section>

<section id="flash" class="hidden" aria-label="Ôn bằng flashcard">
  <div class="row" style="justify-content:space-between;margin-bottom:12px"><button id="flashHome">Về trang chính</button><label class="opt-line"><input type="checkbox" id="flashFlipMode"> Lật thẻ</label><span class="mute" id="flashPosition" aria-live="polite"></span></div>
  <div id="flashStudy">
    <div class="bar"><i id="flashBar"></i></div>
    <div class="chapter-context"><b id="flashChapter"></b><a id="flashSlide" target="_blank" rel="noopener">Mở slide chương này (PDF)</a></div>
    <button type="button" class="flashcard" id="flashCard" aria-pressed="false" aria-label="Lật thẻ để xem đáp án">
      <span class="flash-inner" id="flashInner">
        <span class="flash-face flash-front" id="flashFront" aria-hidden="false">
          <span class="flash-label">Tự nhớ trước khi lật</span>
          <span class="flash-question" id="flashQuestion"></span>
          <span class="flash-options" id="flashOptions"></span>
          <span class="flash-hint">Chạm thẻ để xem đáp án</span>
        </span>
        <span class="flash-face flash-back" id="flashBack" aria-hidden="true">
          <span class="flash-label">Đáp án & giải thích</span>
          <span class="flash-question" id="flashBackQuestion"></span>
          <span class="flash-answer" id="flashAnswer"></span>
          <span class="flash-explanation" id="flashExplanation"></span>
          <span class="flash-hint">Chọn mức ghi nhớ bên dưới · Chạm thẻ để xem lại câu hỏi</span>
        </span>
      </span>
    </button>
    <div class="card hidden" id="flashPlain">
      <p class="flash-question" id="flashPlainQuestion"></p>
      <div id="flashPlainOptions"></div>
      <p class="flash-explanation hidden" id="flashPlainExplanation" aria-live="polite"></p>
    </div>
    <p class="flash-status" id="flashStatus" aria-live="polite"></p>
    <div class="flash-tools">
      <div class="row" id="flashFlipRow"><button class="pri" id="flashFlip">Lật đáp án</button></div>
      <div class="row hidden" id="flashRating"><button class="flash-again" id="flashAgain">Chưa nhớ</button><button class="flash-known" id="flashKnown">Đã nhớ</button></div>
      <div class="nav"><button id="flashPrev">Thẻ trước</button><button class="ghost" id="flashShuffle">Trộn thẻ</button><button id="flashNext">Bỏ qua</button></div>
    </div>
  </div>
  <div id="flashSummary" class="card center flash-summary hidden">
    <h2>Xong một lượt ôn!</h2><div class="big" id="flashScore"></div><p id="flashDetail" class="mute"></p>
    <div class="row"><button class="pri" id="flashRetry">Ôn thẻ chưa nhớ</button><button id="flashRestart">Ôn lại tất cả</button><button id="flashDone">Về trang chính</button></div>
  </div>
</section>

<section id="quiz" class="hidden">
  <div class="card">
    <div class="meta"><span id="qPos"></span><span id="qTag"></span><span class="timer" id="timer"></span></div>
    <div class="bar"><i id="bar"></i></div>
    <div class="chapter-context"><b id="qChapterName"></b><a id="qSlide" target="_blank" rel="noopener">Mở slide chương này (PDF)</a></div>
    <p class="mute" id="quizInstruction"></p>
    <div class="q" id="qText"></div>
    <div id="opts"></div>
    <div id="exp" class="exp hidden"></div>
    <div class="nav">
      <button id="prevBtn">← Trước</button>
      <button class="ghost" id="quitBtn">Thoát</button>
      <button class="pri" id="nextBtn">Tiếp →</button>
    </div>
    <div class="row hidden" id="submitRow" style="justify-content:space-between;margin-top:16px"><span class="mute" id="answeredCount" aria-live="polite"></span><button class="pri" id="submitQuizBtn">Nộp bài</button></div>
    <details id="quizNavigation" class="hidden" style="margin-top:14px"><summary>Danh sách câu hỏi · Chạm số để chuyển câu</summary><div class="grid" id="grid"></div></details>
  </div>
</section>

<section id="result" class="hidden">
  <div class="card center">
    <div class="mute" id="rTitle"></div>
    <div class="big" id="rScore"></div>
    <div class="mute" id="rDetail"></div>
    <div class="row" style="justify-content:center;margin-top:14px">
      <button class="pri" id="reviewBtn">Xem lại bài</button>
      <button id="retryWrongBtn">Làm lại câu sai</button>
      <button id="homeBtn">Về trang chính</button>
    </div>
  </div>
  <div class="card" id="rByCh"></div>
</section>

<section id="browse" class="hidden">
  <div class="card">
    <div class="row" style="margin-bottom:10px"><button id="browseBack">← Về</button><span class="mute" id="browseN"></span></div>
    <div class="browse-controls"><label for="browseChapter">Xem chương</label><select id="browseChapter"></select></div>
    <input type="search" id="search" placeholder="Tìm từ khoá trong câu hỏi / đáp án…">
    <div id="list"></div>
  </div>
</section>
</div>

<script>
const DATA = /*DATA*/null;
const QS = DATA.qs, CH = DATA.ch, KEY = 'tthcm-v1';
const $ = id => document.getElementById(id);
const hash = s => { let h = 0; for (const c of s) h = (h * 31 + c.charCodeAt(0)) | 0; return 'q' + (h >>> 0).toString(36); };
QS.forEach(q => q.id = hash(q.q + q.o[0]));
const isExam = q => /Đề thi|Đề HK|Quiz|quiz|BKEL|Bài tập HK/.test(q.e);

// ---- lưu tiến độ (chỉ là tiện ích, mất cũng không sao) ----
let store = { stat: {}, ch: CH.map(c => c.n), onlyExam: false, flashStat: {}, flash: null, noFlip: false };
try { Object.assign(store, JSON.parse(localStorage.getItem(KEY)) || {}); } catch (e) {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) {} };
function record(q, right) {
  const s = store.stat[q.id] || (store.stat[q.id] = { r: 0, w: 0, last: 0 });
  right ? s.r++ : s.w++; s.last = right ? 1 : -1; save();
}

// ---- theme ----
try { const t = localStorage.getItem(KEY + '-theme'); if (t) document.documentElement.dataset.theme = t; } catch (e) {}
$('themeBtn').onclick = () => {
  const dark = document.documentElement.dataset.theme ? document.documentElement.dataset.theme === 'dark'
    : matchMedia('(prefers-color-scheme: dark)').matches;
  document.documentElement.dataset.theme = dark ? 'light' : 'dark';
  try { localStorage.setItem(KEY + '-theme', document.documentElement.dataset.theme); } catch (e) {}
};

// ---- home ----
function renderHome() {
  $('chapters').innerHTML = CH.map(c => {
    const n = QS.filter(q => q.c === c.n).length;
    return `<div class="chapter-card"><label class="chip"><input type="checkbox" value="${c.n}" ${store.ch.includes(c.n) ? 'checked' : ''}>
      <span><b>Chương ${c.n}.</b> ${esc(c.t)}</span><span class="n">${n} câu</span></label>
      <div class="chapter-actions"><button class="pri" data-action="flash" data-chapter="${c.n}">Flashcard</button><button data-action="quiz" data-chapter="${c.n}" aria-label="Trắc nghiệm chương ${c.n}">Trắc nghiệm</button><button data-action="practice" data-chapter="${c.n}">Luyện có đáp án</button>
      <button data-action="browse" data-chapter="${c.n}">Xem đáp án</button>
      <a href="${encodeURI(c.pdf)}" target="_blank" rel="noopener" aria-label="Mở slide chương ${c.n} (PDF)">Slide PDF ↗</a></div></div>`;
  }).join('');
  $('onlyExam').checked = store.onlyExam;
  const seen = Object.values(store.stat), r = seen.reduce((a, s) => a + s.r, 0), w = seen.reduce((a, s) => a + s.w, 0);
  $('stSeen').textContent = seen.length;
  $('stAcc').textContent = r + w ? Math.round(100 * r / (r + w)) + '%' : '–';
  $('stTotal').textContent = QS.length;
  const cards = Object.values(store.flashStat);
  $('flashHomeStats').textContent = cards.length ? `Đã nhớ ${cards.filter(s => s.last === 'known').length} thẻ · Cần ôn lại ${cards.filter(s => s.last === 'again').length} thẻ` : `${QS.length} câu hỏi có sẵn. Tiến độ được lưu trên thiết bị này.`;
  $('resumeFlash').classList.toggle('hidden', !store.flash?.items?.length);
  if (store.flash?.items?.length) $('resumeFlash').textContent = `Ôn tiếp · Thẻ ${store.flash.i + 1}/${store.flash.items.length}`;
  updateSelection();
}
function updateSelection() {
  const xs = pool(), wrong = xs.filter(q => store.stat[q.id]?.last === -1).length;
  const names = CH.filter(c => store.ch.includes(c.n)).map(c => c.n).join(', ');
  $('selectionSummary').textContent = names
    ? `Đang chọn chương ${names} · ${xs.length} câu${store.onlyExam ? ' trong đề thi / quiz' : ''}`
    : 'Chưa chọn chương. Đánh dấu chương hoặc chọn một chế độ ngay tại chương để bắt đầu.';
  $('wrongN').textContent = wrong;
  $('startWrong').disabled = !wrong;
  $('startPractice').disabled = $('startExam').disabled = $('startQuiz').disabled = !xs.length;
  $('startFlash').disabled = !xs.length;
  $('startExam').textContent = `Thi thử ${Math.min(40, xs.length)} câu · 50 phút`;
}
$('chapters').onchange = () => { store.ch = [...$('chapters').querySelectorAll('input:checked')].map(i => +i.value); save(); updateSelection(); };
$('chapters').onclick = e => {
  const button = e.target.closest('button[data-chapter]');
  if (!button) return;
  const n = Number(button.dataset.chapter);
  store.ch = [n]; save(); renderHome();
  if (button.dataset.action === 'flash') startFlash(pool());
  else if (button.dataset.action === 'quiz') start(shuffle(pool()), 'chapter');
  else if (button.dataset.action === 'practice') start(shuffle(pool()), 'practice');
  else openBrowse(String(n));
};
$('onlyExam').onchange = e => { store.onlyExam = e.target.checked; save(); updateSelection(); };
$('allCh').onclick = () => { store.ch = CH.map(c => c.n); save(); renderHome(); };
$('noneCh').onclick = () => { store.ch = []; save(); renderHome(); };
$('resetBtn').onclick = () => { if (confirm('Xoá toàn bộ tiến độ đã lưu?')) { store.stat = {}; store.flashStat = {}; store.flash = null; save(); renderHome(); } };

const pool = () => QS.filter(q => store.ch.includes(q.c) && (!store.onlyExam || isExam(q)));
const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [a[i], a[j]] = [a[j], a[i]]; } return a; };
function show(id) { for (const s of ['home', 'flash', 'quiz', 'result', 'browse']) $(s).classList.toggle('hidden', s !== id); scrollTo(0, 0); }

// ---- flashcard: lưu lượt ôn riêng với điểm trắc nghiệm ----
let F = null;
const questionById = new Map(QS.map(q => [q.id, q]));
function saveFlash() {
  store.flash = { items: F.items, i: F.i, revealed: F.revealed };
  save();
}
function startFlash(list) {
  if (!list.length) return alert('Không có thẻ phù hợp. Hãy chọn thêm chương hoặc bỏ lọc đề thi / quiz.');
  F = { items: shuffle([...list]).map(q => ({ id: q.id, ord: shuffle([0, 1, 2, 3]), rating: null })), i: 0, revealed: false, done: false };
  saveFlash(); show('flash'); renderFlash();
}
function resumeFlash() {
  const saved = store.flash;
  if (!saved?.items?.length) return;
  const items = saved.items.filter(item => questionById.has(item.id));
  if (!items.length) { store.flash = null; save(); renderHome(); return; }
  F = { items, i: Math.max(0, Math.min(saved.i || 0, items.length - 1)), revealed: !!saved.revealed, done: false };
  show('flash'); renderFlash();
}
function renderFlash(animate = false) {
  const card = $('flashCard');
  card.classList.toggle('instant', !animate);
  $('flashStudy').classList.remove('hidden');
  $('flashSummary').classList.add('hidden');
  const item = F.items[F.i], q = questionById.get(item.id), chapter = CH.find(c => c.n === q.c);
  $('flashPosition').textContent = `Thẻ ${F.i + 1} / ${F.items.length}`;
  $('flashBar').style.width = `${100 * (F.i + 1) / F.items.length}%`;
  $('flashChapter').textContent = `Chương ${chapter.n}. ${chapter.t}`;
  $('flashSlide').href = encodeURI(chapter.pdf);
  $('flashQuestion').textContent = q.q;
  $('flashBackQuestion').textContent = q.q;
  $('flashOptions').replaceChildren(...item.ord.map((oi, k) => {
    const option = document.createElement('span');
    option.className = 'flash-option'; option.textContent = `${'ABCD'[k]}. ${q.o[oi]}`;
    return option;
  }));
  $('flashAnswer').textContent = `${'ABCD'[item.ord.indexOf(0)]}. ${q.o[0]}`;
  $('flashExplanation').textContent = q.e || 'Ghi nhớ đáp án trên, rồi đối chiếu với slide của chương nếu cần.';
  $('flashCard').setAttribute('aria-pressed', String(F.revealed));
  $('flashCard').setAttribute('aria-label', F.revealed ? 'Lật lại mặt câu hỏi' : 'Lật thẻ để xem đáp án');
  $('flashFront').setAttribute('aria-hidden', String(F.revealed));
  $('flashBack').setAttribute('aria-hidden', String(!F.revealed));
  $('flashFlipMode').checked = !store.noFlip;
  card.classList.toggle('hidden', store.noFlip);
  $('flashPlain').classList.toggle('hidden', !store.noFlip);
  $('flashRating').classList.toggle('hidden', store.noFlip || !F.revealed);
  $('flashFlipRow').classList.toggle('hidden', store.noFlip || F.revealed);
  if (store.noFlip) {
    $('flashPlainQuestion').textContent = q.q;
    $('flashPlainOptions').replaceChildren(...item.ord.map((oi, k) => {
      const b = document.createElement('button');
      b.className = 'opt';
      if (item.pick != null) {
        b.disabled = true;
        if (oi === 0) b.classList.add('ok'); else if (oi === item.pick) b.classList.add('bad');
      }
      const key = document.createElement('span'); key.className = 'k'; key.textContent = 'ABCD'[k];
      const text = document.createElement('span'); text.textContent = q.o[oi];
      b.append(key, text);
      b.onclick = () => pickFlash(oi);
      return b;
    }));
    $('flashPlainExplanation').classList.toggle('hidden', item.pick == null);
    $('flashPlainExplanation').textContent = item.pick == null ? '' : `${item.pick === 0 ? 'Đúng.' : 'Sai. Đáp án: ' + 'ABCD'[item.ord.indexOf(0)] + '. ' + q.o[0] + '.'}${q.e ? '\n' + q.e : ''}`;
  }
  const known = F.items.filter(x => x.rating === 'known').length, again = F.items.filter(x => x.rating === 'again').length;
  $('flashStatus').textContent = `Đã nhớ ${known} · Chưa nhớ ${again}${item.rating ? ` · Thẻ này: ${item.rating === 'known' ? 'đã nhớ' : 'chưa nhớ'}` : ''}`;
  $('flashPrev').disabled = F.i === 0;
  $('flashNext').textContent = F.i === F.items.length - 1 ? 'Kết thúc lượt' : store.noFlip && item.pick != null ? 'Câu tiếp' : 'Bỏ qua';
  // Đổi câu và khôi phục phiên ngay lập tức; chỉ xoay khi người học lật thẻ.
  if (!animate) { void card.offsetWidth; card.classList.remove('instant'); }
}
function flipFlash() {
  if (!F || F.done || store.noFlip) return;
  F.revealed = !F.revealed; saveFlash(); renderFlash(true);
}
function pickFlash(oi) {
  const item = F.items[F.i];
  if (item.pick != null) return;
  item.pick = oi; item.rating = oi === 0 ? 'known' : 'again';
  store.flashStat[item.id] = { last: item.rating, reviewed: Date.now() };
  saveFlash(); renderFlash();
}
function nextFlash() {
  if (!F || F.done) return;
  if (F.i === F.items.length - 1) return finishFlash();
  F.i++; F.revealed = false; saveFlash(); renderFlash(); scrollTo(0, 0);
}
function rateFlash(rating) {
  if (!F || F.done || store.noFlip || !F.revealed) return;
  const item = F.items[F.i]; item.rating = rating;
  store.flashStat[item.id] = { last: rating, reviewed: Date.now() };
  saveFlash(); nextFlash();
}
function finishFlash() {
  F.done = true; store.flash = null; save(); renderHome();
  const known = F.items.filter(item => item.rating === 'known').length;
  const again = F.items.filter(item => item.rating === 'again').length;
  $('flashStudy').classList.add('hidden'); $('flashSummary').classList.remove('hidden');
  $('flashPosition').textContent = 'Hoàn thành';
  $('flashScore').textContent = `${known} / ${F.items.length}`;
  $('flashDetail').textContent = `Đã nhớ ${known} · Chưa nhớ ${again} · Bỏ qua ${F.items.length - known - again}`;
  $('flashRetry').disabled = known === F.items.length;
  scrollTo(0, 0);
}
function leaveFlash() { renderHome(); show('home'); }
$('startFlash').onclick = () => startFlash(pool());
$('resumeFlash').onclick = resumeFlash;
$('flashCard').onclick = $('flashFlip').onclick = flipFlash;
$('flashFlipMode').onchange = e => { store.noFlip = !e.target.checked; save(); renderFlash(); };
$('flashKnown').onclick = () => rateFlash('known');
$('flashAgain').onclick = () => rateFlash('again');
$('flashNext').onclick = nextFlash;
$('flashPrev').onclick = () => { if (F.i > 0) { F.i--; F.revealed = false; saveFlash(); renderFlash(); scrollTo(0, 0); } };
$('flashShuffle').onclick = () => {
  F.items.splice(F.i, F.items.length - F.i, ...shuffle(F.items.slice(F.i)));
  F.revealed = false; saveFlash(); renderFlash(); scrollTo(0, 0);
};
$('flashHome').onclick = $('flashDone').onclick = leaveFlash;
$('flashRetry').onclick = () => startFlash(F.items.filter(x => x.rating !== 'known').map(x => questionById.get(x.id)));
$('flashRestart').onclick = () => startFlash(F.items.map(x => questionById.get(x.id)));
let flashTouch = null;
$('flashCard').addEventListener('touchstart', e => {
  flashTouch = e.touches.length === 1 ? { x: e.touches[0].clientX, y: e.touches[0].clientY } : null;
}, { passive: true });
$('flashCard').addEventListener('touchend', e => {
  if (!flashTouch || !e.changedTouches.length) return;
  const dx = e.changedTouches[0].clientX - flashTouch.x, dy = e.changedTouches[0].clientY - flashTouch.y;
  flashTouch = null;
  if (Math.abs(dx) > 80 && Math.abs(dx) > Math.abs(dy) * 1.5) {
    if (dx < 0) nextFlash(); else $('flashPrev').click();
  }
}, { passive: true });
document.addEventListener('keydown', e => {
  if ($('flash').classList.contains('hidden') || !F || F.done || ['INPUT', 'SELECT', 'TEXTAREA'].includes(e.target.tagName)) return;
  if (e.key === 'ArrowRight') { e.preventDefault(); nextFlash(); }
  else if (e.key === 'ArrowLeft') { e.preventDefault(); $('flashPrev').click(); }
  else if (e.key === ' ' && e.target.tagName !== 'BUTTON') { e.preventDefault(); flipFlash(); }
  else if (store.noFlip && 'abcd1234'.includes(e.key.toLowerCase()) && e.key.length === 1) { const k = 'abcd1234'.indexOf(e.key.toLowerCase()) % 4; pickFlash(F.items[F.i].ord[k]); }
  else if (e.key === '1') rateFlash('again');
  else if (e.key === '2') rateFlash('known');
});

// ---- phiên làm bài ----
let S = null, tick = null;
function start(list, mode) {
  if (!list.length) return alert('Không có câu nào phù hợp. Hãy chọn thêm chương hoặc bỏ lọc.');
  S = { mode, items: list.map(q => ({ q, ord: shuffle([0, 1, 2, 3]), pick: null })), i: 0, end: null, done: false };
  if (mode === 'exam') S.end = Date.now() + 50 * 60 * 1000;
  clearInterval(tick); tick = S.end ? setInterval(updTimer, 1000) : null;
  $('quizNavigation').open = false;
  show('quiz'); renderQ();
}
$('startPractice').onclick = () => start(shuffle(pool()), 'practice');
$('startQuiz').onclick = () => start(shuffle(pool()), 'chapter');
$('startExam').onclick = () => start(shuffle(pool()).slice(0, 40), 'exam');
$('startWrong').onclick = () => start(shuffle(pool().filter(q => store.stat[q.id]?.last === -1)), 'practice');

function updTimer() {
  if (!S || !S.end) return $('timer').textContent = '';
  const left = Math.max(0, S.end - Date.now()), m = left / 60000 | 0, s = (left / 1000 | 0) % 60;
  $('timer').textContent = `⏱ ${m}:${String(s).padStart(2, '0')}`;
  if (!left && !S.done) finish();
}
const revealed = it => S.done || (S.mode === 'practice' && it.pick !== null);

function renderQ() {
  const it = S.items[S.i], q = it.q, show_ = revealed(it);
  $('qPos').textContent = `Câu ${S.i + 1}/${S.items.length}`;
  $('qTag').textContent = `${S.mode === 'chapter' ? 'Trắc nghiệm' : S.mode === 'exam' ? 'Thi thử' : 'Luyện tập'} · Chương ${q.c}`;
  const chapter = CH.find(c => c.n === q.c);
  $('qChapterName').textContent = `Chương ${chapter.n}. ${chapter.t}`;
  $('qSlide').href = encodeURI(chapter.pdf);
  $('quizInstruction').textContent = S.done ? 'Xem lại đáp án và giải thích cho từng câu.'
    : S.mode === 'practice' ? 'Chọn một đáp án để xem đúng sai và giải thích ngay.'
    : 'Chọn một đáp án A–D. Có thể đổi lựa chọn, chuyển câu và nộp bài khi làm xong.';
  $('bar').style.width = (100 * (S.i + 1) / S.items.length) + '%';
  $('qText').textContent = q.q;
  $('opts').innerHTML = '';
  it.ord.forEach((oi, k) => {
    const b = document.createElement('button');
    b.className = 'opt';
    if (show_ && oi === 0) b.classList.add('ok');
    else if (show_ && it.pick === oi) b.classList.add('bad');
    else if (!show_ && it.pick === oi) b.classList.add('sel');
    b.innerHTML = `<span class="k">${'ABCD'[k]}</span><span></span>`;
    b.lastChild.textContent = q.o[oi];
    b.onclick = () => pick(oi);
    b.setAttribute('aria-pressed', String(it.pick === oi));
    b.disabled = show_;
    $('opts').append(b);
  });
  const e = $('exp');
  if (show_) {
    e.classList.remove('hidden');
    e.innerHTML = `<b>${it.pick === 0 ? '✓ Chính xác.' : it.pick === null ? 'Chưa trả lời.' : '✗ Sai.'}</b> Đáp án: <b></b>${q.e ? '<br>' : ''}<span></span>`;
    e.children[1].textContent = q.o[0]; e.lastChild.textContent = q.e;
  } else e.classList.add('hidden');
  $('prevBtn').disabled = S.i === 0;
  const last = S.i === S.items.length - 1;
  $('nextBtn').textContent = last ? (S.done ? 'Kết quả' : S.mode !== 'practice' ? 'Nộp bài' : 'Kết thúc') : 'Tiếp →';
  const assessment = S.mode !== 'practice', answered = S.items.filter(x => x.pick !== null).length;
  $('submitRow').classList.toggle('hidden', !assessment);
  $('submitQuizBtn').classList.toggle('hidden', S.done);
  $('answeredCount').textContent = `Đã trả lời ${answered}/${S.items.length} · Còn trống ${S.items.length - answered}`;
  $('quizNavigation').classList.toggle('hidden', !assessment && !S.done);
  $('grid').innerHTML = '';
  if (assessment || S.done) S.items.forEach((x, j) => {
    const g = document.createElement('button');
    g.textContent = j + 1;
    if (S.done) g.className = x.pick === 0 ? 'g-ok' : 'g-bad'; else if (x.pick !== null) g.className = 'done';
    if (j === S.i) g.classList.add('cur');
    g.onclick = () => { S.i = j; renderQ(); };
    $('grid').append(g);
  });
  updTimer();
}
function pick(oi) {
  const it = S.items[S.i];
  if (revealed(it)) return;
  it.pick = oi;
  if (S.mode === 'practice') record(it.q, oi === 0);
  renderQ();
}
function next() {
  if (S.i < S.items.length - 1) { S.i++; renderQ(); return; }
  if (S.done) return show('result');
  if (S.mode !== 'practice') return submitAssessment();
  finish();
}
function submitAssessment() {
  if (!S || S.done) return;
  const left = S.items.filter(x => x.pick === null).length;
  if (left && !confirm(`Còn ${left} câu chưa làm. Nộp bài và chấm điểm?`)) return;
  finish();
}
$('submitQuizBtn').onclick = submitAssessment;
$('nextBtn').onclick = next;
$('prevBtn').onclick = () => { if (S.i) { S.i--; renderQ(); } };
$('quitBtn').onclick = () => { if (S.done || confirm('Thoát phiên đang làm?')) { clearInterval(tick); S = null; renderHome(); show('home'); } };

function finish() {
  if (!S || S.done) return;
  clearInterval(tick); S.done = true;
  if (S.mode !== 'practice') S.items.forEach(x => record(x.q, x.pick === 0));
  const answered = S.items.filter(x => x.pick !== null), right = S.items.filter(x => x.pick === 0).length, n = S.items.length;
  const chapters = [...new Set(S.items.map(x => x.q.c))].sort((a, b) => a - b);
  $('rTitle').textContent = S.mode === 'exam' ? 'Kết quả thi thử' : S.mode === 'chapter' ? `Kết quả trắc nghiệm · Chương ${chapters.join(', ')}` : 'Kết quả luyện tập';
  $('rScore').textContent = S.mode !== 'practice' ? (10 * right / n).toFixed(2) + ' / 10' : `${right} / ${answered.length}`;
  $('rDetail').textContent = `Đúng ${right} · Sai ${answered.length - right} · Bỏ trống ${n - answered.length}`;
  $('rByCh').innerHTML = '<h2>Theo chương</h2>' + CH.map(c => {
    const xs = S.items.filter(x => x.q.c === c.n); if (!xs.length) return '';
    const r = xs.filter(x => x.pick === 0).length;
    return `<div class="meta" style="padding:6px 0;border-top:1px solid var(--line)"><span>Chương ${c.n}. ${c.t}</span><b>${r}/${xs.length}</b></div>`;
  }).join('');
  renderHome(); show('result');
}
$('reviewBtn').onclick = () => { S.i = 0; show('quiz'); renderQ(); };
$('retryWrongBtn').onclick = () => { const w = S.items.filter(x => x.pick !== 0).map(x => x.q); w.length ? start(shuffle(w), S.mode === 'chapter' ? 'chapter' : 'practice') : alert('Không có câu sai 🎉'); };
$('homeBtn').onclick = () => { renderHome(); show('home'); };

document.addEventListener('keydown', e => {
  if ($('quiz').classList.contains('hidden') || e.target.tagName === 'INPUT') return;
  const k = '1234'.indexOf(e.key) + 1 || 'abcd'.indexOf(e.key.toLowerCase()) + 1;
  if (k) { const it = S.items[S.i]; pick(it.ord[k - 1]); }
  else if (e.key === 'Enter' || e.key === 'ArrowRight') { e.preventDefault(); next(); }
  else if (e.key === 'ArrowLeft') $('prevBtn').click();
});

// ---- xem toàn bộ ----
const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
$('browseChapter').innerHTML = '<option value="selected">Các chương đã chọn</option><option value="all">Tất cả 6 chương</option>'
  + CH.map(c => `<option value="${c.n}">Chương ${c.n}. ${esc(c.t)}</option>`).join('');
function renderList() {
  const term = $('search').value.trim().toLowerCase();
  const hl = s => { const t = esc(s); if (!term) return t; const i = t.toLowerCase().indexOf(esc(term)); return i < 0 ? t : t.slice(0, i) + '<mark>' + t.slice(i, i + esc(term).length) + '</mark>' + t.slice(i + esc(term).length); };
  const chapterFilter = $('browseChapter').value;
  const xs = QS.filter(q => (chapterFilter === 'all' || (chapterFilter === 'selected' ? store.ch.includes(q.c) : q.c === Number(chapterFilter)))
    && (!store.onlyExam || isExam(q))
    && (!term || (q.q + ' ' + q.o.join(' ') + ' ' + q.e).toLowerCase().includes(term)));
  const groups = CH.map(c => ({ chapter: c, questions: xs.filter(q => q.c === c.n) })).filter(g => g.questions.length);
  $('browseN').textContent = `${xs.length} câu · ${groups.length} chương${store.onlyExam ? ' · Chỉ đề thi / quiz' : ''}`;
  $('list').innerHTML = groups.map(({ chapter: c, questions }) => `<section class="chapter-results" aria-labelledby="list-chapter-${c.n}">
    <h2 id="list-chapter-${c.n}">Chương ${c.n}. ${esc(c.t)}</h2>
    <div class="meta"><span>${questions.length} câu</span><a href="${encodeURI(c.pdf)}" target="_blank" rel="noopener">Mở slide chương ${c.n} (PDF) ↗</a></div>
    ${questions.map((q, i) => `<div class="li"><b>${i + 1}. ${hl(q.q)}</b>
      <div class="a">→ ${hl(q.o[0])}</div>${q.e ? `<div class="mute">${hl(q.e)}</div>` : ''}</div>`).join('')}
    </section>`).join('') || '<p class="mute">Không có câu hỏi phù hợp. Thử đổi chương, từ khóa hoặc bộ lọc đề thi / quiz ở trang chính.</p>';
}
function openBrowse(chapter = 'selected') {
  $('browseChapter').value = chapter;
  $('search').value = '';
  show('browse'); renderList();
}
$('startBrowse').onclick = () => openBrowse();
$('browseChapter').onchange = renderList;
$('search').oninput = renderList;
$('browseBack').onclick = () => show('home');

renderHome();
if ('serviceWorker' in navigator && /^https?:$/.test(location.protocol)) {
  navigator.serviceWorker.register('./sw.js').catch(() => {});
}
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
