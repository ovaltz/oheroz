"""Junta o jogo inteiro em um arquivo so: dist/oheroz.html (abre com dois cliques, sem servidor nem internet)."""
import os, re, json, base64
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
MIME = {'.webp': 'image/webp', '.mp3': 'audio/mpeg', '.json': 'application/json', '.ttf': 'font/ttf'}
b64 = lambda p: 'data:%s;base64,%s' % (MIME[os.path.splitext(p)[1]], base64.b64encode(open(p, 'rb').read()).decode())
css = open('style.css', encoding='utf-8').read()
css = re.sub(r'url\((assets/[^)]+)\)', lambda m: 'url(%s)' % b64(m[1]), css)
ORDER = ['util', 'input', 'audio', 'fx', 'world', 'gl', 'things', 'foes', 'player', 'city', 'ui', 'main']
js = ['const M = {};']
for n in ORDER:
    s = open('src/%s.js' % n, encoding='utf-8').read()
    s = re.sub(r"^import \{([^}]+)\} from '\./(\w+)\.js';", lambda m: 'const {%s} = M.%s;' % (m[1], m[2]), s, flags=re.M)
    names = re.findall(r'^export (?:const|function\*?|class) (\w+)', s, flags=re.M)
    names += [x.strip() for l in re.findall(r'^export const \w+ = [^\n]*', s, flags=re.M) for x in re.findall(r', ([A-Za-z_]\w*) = ', l)]
    s = re.sub(r'^export ', '', s, flags=re.M)
    assert not re.search(r'^\s*import ', s, flags=re.M), n
    js.append('M.%s = (() => {\n%s\nreturn { %s };\n})();' % (n, s, ', '.join(dict.fromkeys(names))))
code = '\n'.join(js).replace("(await import('./debug.js')).debug(g)", '0')
A = {}
for d, _, fs in os.walk('assets'):
    for f in fs:
        p = os.path.join(d, f).replace('\\', '/')
        if os.path.splitext(f)[1] in ('.webp', '.mp3', '.json') and p not in ('assets/ui/capa.webp', 'assets/ui/heroi.webp'): A[p] = b64(p)
html = open('index.html', encoding='utf-8').read()
html = html.replace('<link rel="stylesheet" href="style.css">', '<style>%s</style>' % css).replace('<link rel="icon" href="assets/ui/dante_feliz.webp"><link rel="manifest" href="manifest.webmanifest">\n', '<link rel="icon" href="%s">\n' % A['assets/ui/dante_feliz.webp'])
html = html.replace('<script type="module" src="src/main.js"></script>', '<script>window.ASSETS = %s;</script>\n<script>\n%s\n</script>' % (json.dumps(A), code.replace('</script', '<\\/script')))
assert 'src="src/' not in html and 'href="style' not in html
os.makedirs('dist', exist_ok=True); open('dist/oheroz.html', 'w', encoding='utf-8').write(html)
print('dist/oheroz.html', round(len(html) / 1e6, 1), 'MB,', len(A), 'arquivos embutidos')
