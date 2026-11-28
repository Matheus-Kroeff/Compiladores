"""Demos de terminal animadas. Todas as saídas abaixo foram transcritas dos
prints reais da execução do compilador (WSL) e do valgrind."""
from lib import *


class Term:
    def __init__(self, rows, w=800, title='bash — Proj2/Portugol', fs=13, lh=16, cap=46):
        self.fs, self.lh, self.cw = fs, lh, fs * CW
        self.padx, self.top = 20, 46
        self.rows, self.row, self.w = rows, 0, w
        self.h = self.top + rows * lh + 20 + cap
        self.cap_y = self.top + rows * lh + 20 + cap / 2 + 4
        self.sep_y = self.top + rows * lh + 8
        self.title = title
        self.items = []      # dict(markup, iv=[[a,b],...])
        self.tmax = 0.0

    # -- helpers ----------------------------------------------------------
    def _y(self, row):
        return self.top + (row + 1) * self.lh - 5

    def _t(self, x, y, t, fill, weight=None, size=None, mono=True, anchor='start'):
        fam = MONO if mono else SANS
        s = (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size or self.fs}" '
             f'fill="{fill}" text-anchor="{anchor}" xml:space="preserve" style="white-space:pre"')
        if weight:
            s += f' font-weight="{weight}"'
        return s + f'>{esc(t)}</text>'

    def _cursor(self, x, y):
        return (f'<rect x="{x:.1f}" y="{y - self.fs + 1:.1f}" width="{self.cw * 0.9:.1f}" '
                f'height="{self.fs + 1}" fill="{PAL["muted"]}"/>')

    def _add(self, markup, a, b=None):
        it = dict(markup=markup, iv=[[a, b]])
        self.items.append(it)
        self.tmax = max(self.tmax, a, b or 0)
        return it

    # -- eventos ----------------------------------------------------------
    def cmd(self, text, t0, cps=18, prompt='$ '):
        y, x0 = self._y(self.row), self.padx
        px = x0 + self.cw * len(prompt)
        self._add(self._t(x0, y, prompt, PAL['green'], 'bold'), t0)
        n, dt, ta = len(text), 1 / cps, t0 + 0.3
        self._add(self._cursor(px, y), t0, ta)
        for i in range(1, n + 1):
            a = ta + (i - 1) * dt
            b = ta + i * dt if i < n else ta + n * dt + 0.35
            self._add(self._t(px, y, text[:i], PAL['text']) + self._cursor(px + i * self.cw, y), a, b)
        tenter = ta + n * dt + 0.35
        self._add(self._t(px, y, text, PAL['text']), tenter)
        self.row += 1
        return tenter

    def out(self, text, t, color=None, weight=None):
        if text:
            self._add(self._t(self.padx, self._y(self.row), text, color or PAL['term'], weight), t)
        self.row += 1
        return t

    def burst(self, lines, t, dt=0.06, color=None):
        for ln in lines:
            self.out(ln, t, color)
            t += dt
        return t

    def typed(self, prefix, typed, t0, cps=8):
        """Linha da forma `prefix` + texto digitado pelo usuário (em ciano)."""
        y, x0 = self._y(self.row), self.padx
        self._add(self._t(x0, y, prefix, PAL['term']), t0)
        px = x0 + self.cw * len(prefix)
        n, dt, ta = len(typed), 1 / cps, t0 + 0.4
        self._add(self._cursor(px, y), t0, ta)
        for i in range(1, n + 1):
            a = ta + (i - 1) * dt
            b = ta + i * dt if i < n else ta + n * dt + 0.35
            self._add(self._t(px, y, typed[:i], PAL['cyan']) + self._cursor(px + i * self.cw, y), a, b)
        tend = ta + n * dt + 0.35
        self._add(self._t(px, y, typed, PAL['cyan']), tend)
        self.row += 1
        return tend

    def clear(self, t):
        for it in self.items:
            for iv in it['iv']:
                if iv[1] is None:
                    iv[1] = t
        self.row = 0
        self.tmax = max(self.tmax, t)

    def caption(self, text, a, b, color=None):
        self._add(self._t(self.w / 2, self.cap_y, text, color or PAL['yellow'], None, 13.5,
                          mono=False, anchor='middle'), a, b)

    # -- saída ------------------------------------------------------------
    def build(self, hold=3.0, title='', desc=''):
        D = self.tmax + hold
        c = Canvas(self.w, self.h, D)
        w = self.w
        c.raw(f'<path d="M0.5,34 V12.5 A12,12 0 0 1 12.5,0.5 H{w - 12.5} A12,12 0 0 1 {w - 0.5},12.5 '
              f'V34 Z" fill="{PAL["panel"]}"/>')
        c.line(0.5, 34.5, w - 0.5, 34.5, PAL['border'], 1)
        for i, col in enumerate((PAL['red'], PAL['yellow'], PAL['green'])):
            c.circle(22 + 20 * i, 17, 6, col)
        c.text(w / 2, 22, self.title, PAL['muted'], 12, mono=False, anchor='middle')
        c.line(14, self.sep_y, w - 14, self.sep_y, PAL['border'], 1)
        for it in self.items:
            c.raw(it['markup'], [tuple(x) for x in it['iv']])
        return c.svg(title, desc)


# ---------------------------------------------------------------------------
# Dados reais (transcritos dos prints)
# ---------------------------------------------------------------------------
MEPA_V08 = ['INPP', 'AMEM 3', 'L1: NADA', 'LEIT', 'ARMZ 0,0', 'LEIT', 'ARMZ 0,1', 'CRCT 0',
            'ARMZ 0,2', 'L2: NADA', 'CRVL 0,1', 'CRCT 0', 'CMMA', 'DSVF L3', 'CRVL 0,2',
            'CRVL 0,0', 'SOMA', 'ARMZ 0,2', 'CRVL 0,1', 'CRCT 1', 'SUBT', 'ARMZ 0,1',
            'DSVS L2', 'L3: NADA', 'CRVL 0,2', 'IMPR', 'DMEM 3', 'PARA']

HDR_MEPA = ['-----------------------------------------',
            ' Arquivo de entrada: saida.mepa',
            ' Modo Interativo:    nao',
            ' Iniciando Execução',
            '-----------------------------------------']


def tabela(entries):
    out = ['', '--- TABELA DE SÍMBOLOS ---']
    for idx, nome, cat, esc_, end in entries:
        out.append(f'[{idx}] ID: {nome:<15} | Categoria: {cat:<12} | Escopo: {esc_} | Endereço: {end}')
    out.append('---------------------------')
    return out


TAB_V08 = tabela([(120, 'x', 'VARIAVEL', 0, 0), (121, 'y', 'VARIAVEL', 0, 1), (122, 'z', 'VARIAVEL', 0, 2)])
TAB_MAIOR = tabela([(92, 'maior', 'VARIAVEL', 0, 2), (129, 'num_1', 'VARIAVEL', 0, 0),
                    (130, 'num_2', 'VARIAVEL', 0, 1), (151, 'teste', 'VARIAVEL', 0, 3)])


# ---------------------------------------------------------------------------
def demo_multiplicacao():
    T = Term(rows=35)
    t = 0.6
    t = T.cmd('./compilador v08_multiplicacao.txt', t) + 0.35
    T.caption('1 · Compila: o código MEPA sai na tela (stdout) e a tabela de símbolos em stderr', 0.6, 9.4)
    t = T.burst(MEPA_V08, t, 0.07)
    t = T.burst(TAB_V08, t + 0.2, 0.09)
    T.clear(t + 3.4)
    t = t + 3.8
    t = T.cmd('./compilador v08_multiplicacao.txt > saida.mepa', t) + 0.35
    T.caption('2 · Redireciona só o código MEPA para um arquivo (a tabela continua na tela)', t - 2.6, t + 1.6)
    t = T.burst(TAB_V08, t, 0.08)
    t = T.cmd('./mepa -r -f saida.mepa', t + 0.7) + 0.4
    T.caption('3 · Executa no interpretador da disciplina: entrada 4 e 6  →  saída 24', t - 1.4, t + 6.5)
    t = T.burst(HDR_MEPA, t, 0.1)
    t = T.typed('(entrada):', '4 6', t + 0.3) + 0.4
    t = T.out('(entrada):saida: 24', t, PAL['green'], 'bold') + 0.25
    t = T.out('execução finalizada', t, PAL['muted'])
    return T.build(3.2, 'Demo: compilar e executar v08_multiplicacao',
                   'Terminal animado: compila v08, redireciona para saida.mepa e executa no interpretador (4 6 -> 24).')


def demo_maior():
    T = Term(rows=17)
    t = 0.6
    t = T.cmd('./compilador teste.txt > saida.mepa', t) + 0.35
    T.caption('1 · Compila teste.txt (maior de dois números); o MEPA vai para saida.mepa', 0.6, 7.2)
    t = T.burst(TAB_MAIOR, t, 0.09)
    t = T.cmd('./mepa -r -f saida.mepa', t + 0.7) + 0.4
    T.caption('2 · Executa: entrada 3 e 5  →  imprime o maior: 5', t - 1.4, t + 6)
    t = T.burst(HDR_MEPA, t, 0.1)
    t = T.typed('(entrada):', '3 5', t + 0.3) + 0.4
    t = T.out('(entrada):saida: 5', t, PAL['green'], 'bold') + 0.25
    t = T.out('execução finalizada', t, PAL['muted'])
    return T.build(3.4, 'Demo: programa que calcula o maior de dois números',
                   'Terminal animado: compila teste.txt e executa com entrada 3 5, saída 5.')


def demo_erro():
    T = Term(rows=21)
    t = 0.6
    t = T.cmd('./compilador e02_erro_sintatico.txt', t) + 0.35
    T.caption('1 · Erro sintático: falta a palavra ENTAO no “se”. O compilador para na 1ª ocorrência', 0.6, 8.6)
    t = T.burst(['INPP', 'AMEM 2', 'L1: NADA', 'CRVL 0,0', 'CRVL 0,1', 'CMMA', 'DSVF L2'], t, 0.12)
    t = T.out('Erro sintatico na linha 8 -> Esperado: [ENTAO] | Encontrado: [IDENTIFICADOR]',
              t + 0.3, PAL['red'], 'bold')
    t = T.cmd('./compilador e02_erro_sintatico.txt > saida.mepa', t + 1.6) + 0.4
    T.caption('2 · Com erro, o .mepa fica incompleto: não execute (o interpretador acusa erro; Ctrl+C sai)',
              t - 2.6, t + 7.5)
    t = T.cmd('./mepa -r -f saida.mepa', t + 0.8) + 0.4
    t = T.burst(HDR_MEPA, t, 0.1)
    t = T.out('Erro de sintaxe: syntax error', t + 0.2, PAL['red'], 'bold')
    t = T.out('', t)
    T.out('^C', t + 1.2, PAL['muted'])
    return T.build(3.5, 'Demo: erro sintático',
                   'Terminal animado: erro sintático reportado com a linha e o que foi esperado/encontrado.')


def demo_valgrind():
    T = Term(rows=23, title='bash — valgrind')
    t = 0.6
    t = T.cmd('valgrind --leak-check=full --show-leak-kinds=all \\', t, 26) + 0.2
    t = T.cmd('  --track-origins=yes ./compilador v08_multiplicacao.txt', t, 26, prompt='> ') + 0.4
    T.caption('1 · Programa válido: todos os blocos liberados, 0 erros', 0.6, 9.0)
    v = '==1363== '
    t = T.burst([v + 'Memcheck, a memory error detector',
                 v + 'Using Valgrind-3.22.0 and LibVEX; rerun with -h for copyright info',
                 v + 'Command: ./compilador v08_multiplicacao.txt', v.rstrip()], t, 0.08, PAL['muted'])
    t = T.out('  … código MEPA e tabela de símbolos impressos pelo compilador …', t + 0.2, PAL['dim'])
    t = T.burst([v + 'HEAP SUMMARY:', v + '    in use at exit: 0 bytes in 0 blocks',
                 v + '  total heap usage: 6 allocs, 6 frees, 5,736 bytes allocated', v.rstrip()],
                t + 0.3, 0.09, PAL['term'])
    t = T.out(v + 'All heap blocks were freed -- no leaks are possible', t, PAL['green'], 'bold')
    t = T.out(v.rstrip(), t + 0.05, PAL['term'])
    t = T.out(v + 'ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)', t + 0.1, PAL['green'], 'bold')
    T.clear(t + 3.0)
    t = t + 3.4
    T.caption('2 · Programa com erro (e02): sem vazamentos; resta só o bloco do fopen em main (still reachable)', t - 0.2, t + 11.5)
    t = T.cmd('valgrind --leak-check=full ./compilador e02_erro_sintatico.txt', t, 26) + 0.4
    w = '==1415== '
    t = T.burst([w + 'Command: ./compilador e02_erro_sintatico.txt', w.rstrip()], t, 0.08, PAL['muted'])
    t = T.out('  … código parcial + “Erro sintatico na linha 8 …” …', t + 0.2, PAL['dim'])
    t = T.burst([w + 'HEAP SUMMARY:', w + '    in use at exit: 472 bytes in 1 blocks',
                 w + '  total heap usage: 5 allocs, 4 frees, 5,688 bytes allocated', w.rstrip(),
                 w + '472 bytes in 1 blocks are still reachable in loss record 1 of 1',
                 w + '   at 0x4846828: malloc (in …/vgpreload_memcheck-amd64-linux.so)',
                 w + '   by 0x48E5F5E: __fopen_internal (iofopen.c:65)',
                 w + '   by 0x10BC20: main (in …/Proj2/Portugol/compilador)', w.rstrip()],
                t + 0.3, 0.1, PAL['term'])
    t = T.burst([w + 'LEAK SUMMARY:', w + '   definitely lost: 0 bytes in 0 blocks',
                 w + '   indirectly lost: 0 bytes in 0 blocks', w + '     possibly lost: 0 bytes in 0 blocks'],
                t, 0.1, PAL['green'])
    t = T.out(w + '   still reachable: 472 bytes in 1 blocks', t, PAL['yellow'])
    t = T.out(w.rstrip(), t + 0.05)
    t = T.out(w + 'ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)', t + 0.1, PAL['green'], 'bold')
    return T.build(3.5, 'Demo: verificação de memória com valgrind',
                   'Terminal animado: valgrind sem erros nem vazamentos no compilador.')


ALL = {
    'demo-multiplicacao.svg': demo_multiplicacao,
    'demo-maior.svg': demo_maior,
    'demo-erro.svg': demo_erro,
    'demo-valgrind.svg': demo_valgrind,
}
