"""Write *.en.json copies without Japanese source fields, and check the committed files. usage: strip_jp.py"""
import glob, json, re, sys
JP = re.compile('[\u3040-\u30ff\u3400-\u9fff]')
for p in glob.glob('work/translation/**/*.json', recursive=True):
    d = json.load(open(p, encoding='utf-8'))
    if not p.endswith('.en.json'):
        d = [{k: v for k, v in r.items() if not JP.search(json.dumps(v, ensure_ascii=False))} for r in d]
        p = p[:-5] + '.en.json'; json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    if JP.search(json.dumps(d, ensure_ascii=False)): sys.exit('Japanese text in ' + p)
    print('clean', p)
