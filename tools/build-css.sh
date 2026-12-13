#!/usr/bin/env bash
# Biên dịch lại CSS Tailwind và nhúng vào index.html (giữa /*TW-START*/ và /*TW-END*/).
# Chạy mỗi khi thêm class Tailwind mới vào index.html:  bash tools/build-css.sh
set -e
cd "$(dirname "$0")/.."
TMP=$(mktemp -d)
printf '@tailwind base;\n@tailwind components;\n@tailwind utilities;\n' > "$TMP/in.css"
(cd "$TMP" && npm init -y >/dev/null 2>&1 && npm i tailwindcss@3.4.17 >/dev/null 2>&1)
"$TMP/node_modules/.bin/tailwindcss" -c tools/tailwind.config.js -i "$TMP/in.css" -o "$TMP/out.css" --minify
python3 - "$TMP/out.css" <<'PY'
import re,sys
css=open(sys.argv[1],encoding='utf-8').read()
s=open('index.html',encoding='utf-8').read()
new='<style id="tw-css">/*TW-START*/'+css+'/*TW-END*/</style>'
s2,n=re.subn(r'<style id="tw-css">/\*TW-START\*/.*?/\*TW-END\*/</style>',lambda m:new,s,flags=re.S)
assert n==1,"không tìm thấy khối tw-css"
open('index.html','w',encoding='utf-8').write(s2)
print("Đã nhúng CSS:",len(css),"byte")
PY
