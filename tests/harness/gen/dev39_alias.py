import os,json,html
ROOT='/downloads/AItools'
M={
'audio-tempo':'media/audio-speed','audio-trimmer':'media/audio-trim-wav',
'batch-compress':'images/image-batch','batch-convert':'images/image-batch','batch-crop':'images/image-batch','batch-images':'images/image-batch','batch-resize':'images/image-batch','batch-rotate':'images/image-batch',
'case-converter':'text/text-tools','image-optimizer':'images/image-compress','image-rotate':'images/image-rotate-flip','image-transform':'images/image-rotate-flip',
'image-combine':'images/image-stitch','screenshot-stitch-horizontal':'images/image-stitch','screenshot-stitch-vertical':'images/image-stitch',
'image-split':'images/image-tile','image-dimensions':'images/image-metadata','color-extractor':'images/image-palette','palette-generator':'images/image-palette',
'image-effects':'images/image-color-adjust','image-filters':'images/image-color-adjust','colorize-image':'images/image-color-adjust',
'csv-formatter':'data/csv-cleaner','csv-missing':'util/csv-missing-values','csv-analyzer':'data/csv-studio','csv-chart':'data/csv-studio',
'diff-checker':'text/text-diff','markdown-diff':'text/text-diff','json-viewer':'data/json-formatter','json-schema':'util/json-schema-generator',
'number-base-converter':'util/base-converter','relative-time':'util/relative-time-calculator','random-color':'util/random-color-generator',
'random-string':'util/random-string-generator','nanoid-generator':'util/random-string-generator','secret-generator':'util/password-generator',
'text-favicon':'images/text-favicon-generator','favicon-generator':'images/image-icon-pack','app-icon-generator':'images/image-icon-pack',
'noise-generator':'images/noise-texture-generator','css-noise-generator':'images/noise-texture-generator','pattern-generator':'util/css-pattern-generator',
'mesh-gradient-generator':'util/css-mesh-gradient-generator','background-generator':'design/gradient-generator','golden-ratio':'dev/golden-ratio-calculator',
'curl-converter':'util/curl-generator','user-agent':'util/user-agent-parser','markdown-preview':'util/markdown-to-html','markdown-editor':'util/markdown-to-html','markdown-formatter':'util/markdown-to-html',
'pdf-compress':'pdf/compress-pdf','pdf-crop':'pdf/crop-pdf','pdf-delete-blank':'pdf/delete-blank-pages','pdf-delete-pages':'pdf/delete-pages','pdf-duplicate':'pdf/duplicate-pages',
'pdf-extract':'pdf/extract-pages','pdf-extract-odd-even':'pdf/odd-even-pages','pdf-flatten':'pdf/flatten-pdf','pdf-interleave':'pdf/interleave-pdf','pdf-margins':'pdf/add-margins',
'pdf-merge':'pdf/merge-pdf','pdf-n-up':'pdf/n-up-pages','pdf-page-numbers':'pdf/page-numbers','pdf-remove-metadata':'pdf/remove-metadata','pdf-reorder':'pdf/reorder-pages',
'pdf-resize':'pdf/resize-pages','pdf-reverse':'pdf/reverse-pages','pdf-rotate':'pdf/rotate-pdf','pdf-split':'pdf/split-pdf','pdf-watermark':'pdf/watermark-pdf','pdf-booklet':'pdf/booklet-pdf',
'zip-browser':'zip/zip-list','zip-tool':'zip/zip-create','svg-optimizer':'images/image-svg-optimize','svg-to-png':'images/image-svg-rasterize',
'image-redact':'images/image-opaque-redact','image-color-blindness':'images/color-blindness-simulator','green-screen-remover':'images/image-background-key','contact-sheet':'images/image-contact-sheet'}
os.makedirs(ROOT+'/a',exist_ok=True);made=[]
for slug,t in M.items():
    assert os.path.exists('%s/%s.html'%(ROOT,t)),t
    assert not os.path.exists('%s/%s.html'%(ROOT,slug)) or True
    u='../%s.html'%t
    open('%s/a/%s.html'%(ROOT,slug),'w').write('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Redirecting to %s</title><meta name="robots" content="noindex"><link rel="canonical" href="https://abhishekpushp07-debug.github.io/AItools/%s.html"><meta http-equiv="refresh" content="0; url=%s"><script>location.replace(%s)</script></head><body><p>This tool lives at <a href="%s">%s</a>.</p></body></html>\n'%(html.escape(slug),t,u,json.dumps(u),u,html.escape(t)))
    made.append([slug,t])
json.dump(made,open('/tmp/pw/dev39-alias.json','w'));print(len(made))
