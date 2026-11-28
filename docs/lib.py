"""Biblioteca mínima para gerar SVGs animados (SMIL) sem dependências externas.

Ideia: cada elemento do desenho é visível apenas em alguns intervalos de tempo
([inicio, fim) em segundos). A animação toda se repete a cada D segundos.
"""
import html

CW = 0.602  # largura do caractere / tamanho da fonte (DejaVu Sans Mono)
MONO = "'DejaVu Sans Mono','SFMono-Regular',Menlo,Consolas,'Liberation Mono',monospace"
SANS = "system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"

PAL = dict(
    bg='#0d1117', panel='#161b22', panel2='#1c2330', border='#30363d',
    text='#e6edf3', term='#c9d1d9', muted='#8b949e', dim='#484f58',
    blue='#58a6ff', green='#3fb950', orange='#d29922', red='#f85149',
    purple='#bc8cff', cyan='#39c5cf', yellow='#e3b341', pink='#ff7b72',
)


def esc(s):
    return html.escape(str(s), quote=False)


def _push(pts, t, v):
    if pts and abs(pts[-1][0] - t) < 1e-9:
        pts[-1][1] = v
    else:
        pts.append([t, v])


def vis_anim(intervals, D):
    """<animate> discreto de 'visibility' a partir de intervalos (a, b|None)."""
    pts = [[0.0, 'hidden']]
    for a, b in sorted(intervals, key=lambda x: x[0]):
        a = max(0.0, a)
        if a >= D:
            continue
        _push(pts, a / D, 'visible')
        if b is not None and b < D:
            _push(pts, b / D, 'hidden')
    if pts[-1][0] < 1.0 - 1e-9:
        pts.append([1.0, pts[-1][1]])
    else:
        pts[-1][0] = 1.0
    kt = ';'.join(f'{t:.5f}' for t, _ in pts)
    vals = ';'.join(v for _, v in pts)
    return (f'<animate attributeName="visibility" calcMode="discrete" dur="{D:.3f}s" '
            f'repeatCount="indefinite" keyTimes="{kt}" values="{vals}"/>')


def move_anim(attr, points, D):
    """Animação linear de um atributo numérico. points = [(t, valor), ...]."""
    pts = sorted(points)
    if pts[0][0] > 0:
        pts.insert(0, (0.0, pts[0][1]))
    if pts[-1][0] < D:
        pts.append((D, pts[-1][1]))
    kt = ';'.join(f'{t / D:.5f}' for t, _ in pts)
    vals = ';'.join(f'{v:.2f}' for _, v in pts)
    return (f'<animate attributeName="{attr}" dur="{D:.3f}s" repeatCount="indefinite" '
            f'keyTimes="{kt}" values="{vals}"/>')


class Canvas:
    def __init__(self, w, h, D):
        self.w, self.h, self.D = w, h, D
        self.p = []

    # -- primitivas -------------------------------------------------------
    def raw(self, markup, iv=None):
        if iv is None:
            self.p.append(markup)
        else:
            self.p.append(f'<g visibility="hidden">{markup}{vis_anim(iv, self.D)}</g>')

    def rect(self, x, y, w, h, fill='none', stroke=None, sw=1, rx=0, iv=None, op=None):
        s = f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"'
        if stroke:
            s += f' stroke="{stroke}" stroke-width="{sw}"'
        if op is not None:
            s += f' opacity="{op}"'
        s += '/>'
        self.raw(s, iv)

    def text(self, x, y, t, fill=None, size=13, mono=True, weight=None, anchor='start',
             iv=None, italic=False):
        fill = fill or PAL['text']
        fam = MONO if mono else SANS
        s = (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size}" '
             f'fill="{fill}" text-anchor="{anchor}" xml:space="preserve" style="white-space:pre"')
        if weight:
            s += f' font-weight="{weight}"'
        if italic:
            s += ' font-style="italic"'
        s += f'>{esc(t)}</text>'
        self.raw(s, iv)

    def line(self, x1, y1, x2, y2, color=None, sw=1.5, marker=None, iv=None, dash=None):
        color = color or PAL['muted']
        s = (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
             f'stroke="{color}" stroke-width="{sw}"')
        if marker:
            s += f' marker-end="url(#ah_{marker})"'
        if dash:
            s += f' stroke-dasharray="{dash}"'
        s += '/>'
        self.raw(s, iv)

    def circle(self, cx, cy, r, fill, iv=None, stroke=None):
        s = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}"'
        if stroke:
            s += f' stroke="{stroke}"'
        s += '/>'
        self.raw(s, iv)

    def box(self, x, y, w, h, title, sub=None, stroke=None, fill=None, iv=None,
            tcolor=None, size=14, rx=10, sw=1.5):
        """Caixa com título (e subtítulo opcional) centralizados."""
        stroke = stroke or PAL['border']
        fill = fill or PAL['panel']
        self.rect(x, y, w, h, fill, stroke, sw, rx, iv)
        cx = x + w / 2
        if sub:
            self.text(cx, y + h / 2 - 3, title, tcolor or PAL['text'], size, mono=False,
                      weight='600', anchor='middle', iv=iv)
            self.text(cx, y + h / 2 + 15, sub, PAL['muted'], size - 3, mono=True,
                      anchor='middle', iv=iv)
        else:
            self.text(cx, y + h / 2 + 5, title, tcolor or PAL['text'], size, mono=False,
                      weight='600', anchor='middle', iv=iv)

    # -- saída ------------------------------------------------------------
    def svg(self, title, desc=''):
        defs = ['<defs>']
        for name, col in (('blue', PAL['blue']), ('green', PAL['green']),
                          ('orange', PAL['orange']), ('red', PAL['red']),
                          ('muted', PAL['muted']), ('purple', PAL['purple'])):
            defs.append(f'<marker id="ah_{name}" viewBox="0 0 10 10" refX="8" refY="5" '
                        f'markerWidth="7" markerHeight="7" orient="auto">'
                        f'<path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>')
        defs.append('</defs>')
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{esc(title)}">'
                f'<title>{esc(title)}</title><desc>{esc(desc)}</desc>')
        bg = (f'<rect x="0.5" y="0.5" width="{self.w - 1}" height="{self.h - 1}" rx="12" '
              f'fill="{PAL["bg"]}" stroke="{PAL["border"]}"/>')
        return head + ''.join(defs) + bg + '\n'.join(self.p) + '</svg>\n'
