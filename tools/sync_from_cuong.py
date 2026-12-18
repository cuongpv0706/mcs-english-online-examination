#!/usr/bin/env python3
"""Đồng bộ trình tạo đề và trình làm bài từ web Tiếng Anh Thầy Cường (repo cuongpv0706/tienganhthaycuong) sang web MCS.
Cách dùng: python3 tools/sync_from_cuong.py /đường/dẫn/tienganhthaycuong
- Chép assets (builder, import, parse, theme, sanitize, icons, pdfjs, tesseract) vào vendor/ielts/
- Tạo lại player.html từ lam-bai.html (giữ phần giao diện + lõi làm bài, thay phần nối dữ liệu bằng cầu nối MCS ở tools/player_bridge.html)
"""
import re, sys, shutil, os
src = sys.argv[1].rstrip('/')
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = os.path.join(root, 'vendor', 'ielts')
for f in ['builder.js', 'dialog.js', 'style.css', 'icons.css', 'theme.js', 'sanitize.js', 'ielts-parse.js', 'file-import.js', 'word-import.js', 'exam-parse.js']:
    shutil.copy(os.path.join(src, 'assets', f), os.path.join(V, f))
for d in ['pdfjs', 'tesseract']:
    t = os.path.join(V, 'vendor', d)
    if os.path.exists(t): shutil.rmtree(t)
    shutil.copytree(os.path.join(src, 'assets', 'vendor', d), t)
L = open(os.path.join(src, 'lam-bai.html'), encoding='utf8').read().split('\n')
i = next(k for k, l in enumerate(L) if l.strip() == '<script type="module">')   # script nối dữ liệu của web Thầy Cường: bỏ, dùng cầu nối MCS
h = '\n'.join(L[:i])
h = h.replace('assets/theme.js', 'vendor/ielts/theme.js').replace('assets/sanitize.js', 'vendor/ielts/sanitize.js').replace('assets/icons.css', 'vendor/ielts/icons.css').replace('assets/favicon.png', 'icons/icon-192.png')
h = re.sub(r'(?<=\?v=)[0-9a-z]+(?=")', '1', h)
h = re.sub(r'src="data:image/png;base64,[^"]+"', 'src="icons/icon-192.png"', h, count=1)
h = h.replace('TIẾNG ANH THẦY CƯỜNG', 'MCS ENGLISH CENTER').replace('Logo Tiếng Anh Thầy Cường', 'Logo MCS English Center').replace('Tiếng Anh Thầy Cường', 'MCS English Center')
h = re.sub(r'<meta property="og:image"[^>]*>', '', h)
h = h.replace("location.href='index.html'", "window.__close()").replace("location.href='ca-nhan.html'", "window.__close()").replace("location.href=h)", "(/index\\.html|ca-nhan\\.html/.test(h)?window.__close():location.href=h))")
csp = '<meta http-equiv="Content-Security-Policy" content="default-src \'self\'; script-src \'self\' \'unsafe-inline\'; style-src \'self\' \'unsafe-inline\' https://fonts.googleapis.com; font-src https://fonts.gstatic.com data:; img-src \'self\' data: blob: https:; media-src \'self\' blob: https:; frame-src https://www.youtube-nocookie.com https://drive.google.com; connect-src \'self\' https://api.dictionaryapi.dev https://translate.googleapis.com; object-src \'none\'; base-uri \'self\'; form-action \'none\'">'
h = h.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + csp, 1)
# Chỉ phần có bài đọc / sắp xếp câu / đề viết mới chia đôi màn hình; các dạng khác chỉ hiện khung câu hỏi
_o1 = "$('split').classList.toggle('one',!!v.listen&&!(v.script&&(S.review||S.mode==='day')));"
_n1 = "$('split').classList.toggle('one',(!!v.listen&&!(v.script&&(S.review||S.mode==='day')))||(!v.listen&&!p.passage&&!arrPart&&!essPart));"
assert _o1 in h, 'logic chia đôi của player đã đổi, cần xem lại'
h = h.replace(_o1, _n1)
# Màn hình hẹp (điện thoại/máy tính bảng): chia đôi TRÊN (ngữ liệu) – DƯỚI (câu hỏi), mỗi phần cuộn riêng
_old = '@media(max-width:860px){#exam{height:auto}.split{display:block}.div{display:none}.pane.l{max-height:50vh}.scroll{overflow:visible}.pane.l .scroll{overflow:auto}}'
_new = '@media(max-width:860px){#exam{height:calc(100vh - var(--hh,61px));height:calc(100dvh - var(--hh,61px))}.split{grid-template-columns:1fr;grid-template-rows:minmax(0,var(--th,.82fr)) 24px minmax(0,1fr)}.split.one{grid-template-rows:1fr}.div{cursor:row-resize}.div::after{width:56px;height:4px}.div::before{inset:-8px 0}.top{gap:4px 6px;padding:4px 8px}.top .brand span,.top .fsg>span{display:none}.top .btn,.top .pill,.top .tbtn{min-height:34px!important;padding-top:0;padding-bottom:0;font-size:13px}.track{display:flex;align-items:center;gap:8px;padding:4px 8px!important}.track .legend{display:none}.track .cells{display:flex;flex-wrap:nowrap;overflow-x:auto;gap:6px}.track .cells>*{flex:none}.pane.l .scroll,.pane .scroll{overflow:auto;-webkit-overflow-scrolling:touch}}'
assert _old in h, 'media query của player đã đổi, cần xem lại'
h = h.replace(_old, _new)
bridge = open(os.path.join(root, 'tools', 'player_bridge.html'), encoding='utf8').read()
open(os.path.join(root, 'player.html'), 'w', encoding='utf8').write(h + '\n' + bridge)
print('Đã đồng bộ. Hãy kiểm tra: node --check, chạy thử tạo đề + làm bài, rồi commit.')
