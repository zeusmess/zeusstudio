"""One self-contained file for showing the invitation; its forms save nothing.
python3 make_preview.py out.html"""
import base64, pathlib, re, sys
D=pathlib.Path(__file__).resolve().parent.parent
T={'.woff2':'font/woff2','.svg':'image/svg+xml','.mp3':'audio/mpeg'}
data=lambda p:f'data:{T[pathlib.Path(p).suffix]};base64,'+base64.b64encode((D/p).read_bytes()).decode()
css=re.sub(r'url\((assets/[^)]+)\)',lambda m:f'url({data(m[1])})',(D/'style.css').read_text())
h=(D/'index.html').read_text()
h=re.sub(r'<link rel="preload"[^>]*>\n|<meta property="og:[^>]*>\n','',h)
h=h.replace('<link rel="stylesheet" href="style.css">',f'<style>{css}</style>')
h=re.sub(r'src="(assets/[^"]+)"',lambda m:f'src="{data(m[1])}"',h)
h=h.replace('<script src="app.js"></script>','<script>window.WEDDING_PREVIEW=true</script>\n<script>'+(D/'app.js').read_text()+'</script>')
pathlib.Path(sys.argv[1]).write_text(h)
