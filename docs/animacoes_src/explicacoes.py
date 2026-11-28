"""Animações explicativas: pipeline, tabela de símbolos, geração de código,
execução na pilha MEPA e chamada de função."""
import textwrap
from lib import *

ORANGE_OPS = {'DSVS', 'DSVF', 'NADA', 'CHPR', 'ENPR', 'RTPR', 'PARA', 'INPP'}
BLUE_OPS = {'CRVL', 'ARMZ', 'CRCT', 'AMEM', 'DMEM', 'CREN', 'CRVI', 'ARMI'}
GREEN_OPS = {'SOMA', 'SUBT', 'MULT', 'DIVI', 'CMMA', 'CMME', 'CMIG', 'CMDG', 'CMEG', 'CMAG',
             'CONJ', 'DISJ', 'INVR', 'NEGA'}


def op_color(line):
    op = line.split(':')[-1].split()[0]
    if op in ORANGE_OPS:
        return PAL['orange']
    if op in BLUE_OPS:
        return PAL['blue']
    if op in GREEN_OPS:
        return PAL['green']
    return PAL['purple']          # LEIT / IMPR


def group_intervals(vals, times):
    """vals[k] = valor no passo k (ou None); times[k]..times[k+1] = duração do passo."""
    d = {}
    for k, v in enumerate(vals):
        if v is None:
            continue
        a, b = times[k], times[k + 1]
        lst = d.setdefault(v, [])
        if lst and abs(lst[-1][1] - a) < 1e-9:
            lst[-1] = (lst[-1][0], b)
        else:
            lst.append((a, b))
    return d


def wrap_lines(c, x, y, txt, width, fill, size=13, lh=17, mono=False, iv=None, weight=None):
    for i, ln in enumerate(textwrap.wrap(txt, width)):
        c.text(x, y + i * lh, ln, fill, size, mono=mono, iv=iv, weight=weight)


# ===========================================================================
# 1) Pipeline
# ===========================================================================
def pipeline():
    D = 19.0
    c = Canvas(1000, 424, D)
    c.text(24, 34, 'Pipeline de compilação: Portugol → MEPA', PAL['text'], 16, mono=False, weight='700')
    B = {
        'A': (20, 90, 130, 80, 'programa.txt', 'fonte Portugol', PAL['muted']),
        'B': (230, 90, 150, 80, 'Analisador léxico', 'lexico.c', PAL['cyan']),
        'C': (460, 90, 190, 80, 'Analisador sintático', 'sintatico.c · ASDR', PAL['blue']),
        'D': (730, 90, 110, 80, 'saida.mepa', 'código MEPA', PAL['orange']),
        'E': (880, 90, 100, 80, 'Interpretador', './mepa', PAL['green']),
        'S': (330, 250, 250, 74, 'Análise semântica', 'tabela de símbolos · hashMack', PAL['purple']),
        'G': (620, 250, 250, 74, 'Gerador de código', 'printf nas funções da gramática', PAL['pink']),
    }
    PH = 2.9
    ph = {k: (i * PH, (i + 1) * PH) for i, k in enumerate('012345')}
    for k, (x, y, w, h, t, s, col) in B.items():
        c.box(x, y, w, h, t, s, stroke=PAL['border'])
    # setas estáticas
    c.line(150, 130, 228, 130, PAL['muted'], 1.6, 'muted')
    c.line(380, 114, 458, 114, PAL['muted'], 1.6, 'muted')
    c.line(458, 148, 382, 148, PAL['muted'], 1.6, 'muted')
    c.line(650, 130, 728, 130, PAL['muted'], 1.6, 'muted')
    c.line(840, 130, 878, 130, PAL['muted'], 1.6, 'muted')
    c.line(500, 172, 500, 248, PAL['muted'], 1.6, 'muted')
    c.line(540, 248, 540, 172, PAL['muted'], 1.6, 'muted')
    c.line(610, 172, 680, 248, PAL['muted'], 1.6, 'muted')
    for x, y, t in ((189, 122, 'caracteres'), (419, 106, 'átomos'), (419, 190, 'obter_atomo()'),
                    (689, 122, 'MEPA'), (860, 122, 'roda')):
        c.text(x, y, t, PAL['muted'], 11, mono=False, anchor='middle')
    c.text(492, 214, 'insere / busca', PAL['muted'], 11, mono=False, anchor='end')
    c.text(548, 214, 'endereço, tipo', PAL['muted'], 11, mono=False, anchor='start')
    c.text(655, 214, 'emite instruções', PAL['muted'], 11, mono=False, anchor='start')

    def glow(k, phs):
        x, y, w, h, t, s, col = B[k]
        c.rect(x - 4, y - 4, w + 8, h + 8, col, col, 2.5, 13, iv=phs, op=0.13)
        c.rect(x - 4, y - 4, w + 8, h + 8, 'none', col, 2.5, 13, iv=phs)

    def hl_arrow(x1, y1, x2, y2, col, name, phs):
        c.line(x1, y1, x2, y2, col, 2.6, name, iv=phs)

    glow('A', [ph['0']])
    glow('B', [ph['1']])
    hl_arrow(150, 130, 228, 130, PAL['cyan'], 'blue', [ph['1']])
    glow('C', [ph['2']])
    hl_arrow(380, 114, 458, 114, PAL['blue'], 'blue', [ph['2']])
    hl_arrow(458, 148, 382, 148, PAL['blue'], 'blue', [ph['2']])
    glow('S', [ph['3']])
    hl_arrow(500, 172, 500, 248, PAL['purple'], 'purple', [ph['3']])
    hl_arrow(540, 248, 540, 172, PAL['purple'], 'purple', [ph['3']])
    glow('G', [ph['4']])
    hl_arrow(610, 172, 680, 248, PAL['pink'], 'red', [ph['4']])
    hl_arrow(650, 130, 728, 130, PAL['orange'], 'orange', [ph['4']])
    glow('D', [ph['4'], ph['5']])
    glow('E', [ph['5']])
    hl_arrow(840, 130, 878, 130, PAL['green'], 'green', [ph['5']])

    # pacote em movimento
    pos = {'A': (85, 130), 'B': (305, 130), 'C': (555, 130), 'S': (455, 287), 'G': (745, 287),
           'D': (785, 130), 'E': (930, 130)}
    route = [(0, 'A'), (2.9, 'A'), (4.3, 'B'), (5.8, 'B'), (7.2, 'C'), (8.7, 'C'), (10.1, 'S'),
             (11.6, 'S'), (12.8, 'G'), (13.6, 'G'), (14.5, 'D'), (15.9, 'E'), (17.4, 'E')]
    xs = [(t, pos[k][0]) for t, k in route]
    ys = [(t, pos[k][1] + (-52 if k in 'ABCDE' else -50)) for t, k in route]
    c.raw(f'<circle r="7" fill="{PAL["yellow"]}" stroke="{PAL["bg"]}" stroke-width="2">'
          f'{move_anim("cx", xs, D)}{move_anim("cy", ys, D)}</circle>')

    caps = [
        ('1 · Código-fonte', 'Programa em Portugol (.txt): algoritmo, var, inicio … fim.', PAL['muted']),
        ('2 · Análise léxica (lexico.c)', 'Agrupa caracteres em átomos (identificador, constinteiro, :=, palavras reservadas), '
         'ignora espaços e comentários {- -} e acusa erro léxico com a linha.', PAL['cyan']),
        ('3 · Análise sintática descendente recursiva (sintatico.c)', 'Uma função por regra da gramática. Pede o próximo '
         'átomo ao léxico (obter_atomo) e o consome conforme a gramática; para no primeiro erro.', PAL['blue']),
        ('4 · Análise semântica + tabela de símbolos (semantico.c)', 'Chamada de dentro das funções da gramática: insere '
         'declarações, busca usos (hashMack + lista encadeada), confere categoria, escopo e nº de argumentos, e calcula endereços.', PAL['purple']),
        ('5 · Geração de código MEPA', 'Ao fechar cada construção, imprime as instruções (expressões em pós-fixa, rótulos Lk). '
         'O código sai em stdout e a tabela de símbolos em stderr.', PAL['pink']),
        ('6 · Execução', './mepa -r -f saida.mepa interpreta o código gerado e produz a saída do programa.', PAL['green']),
    ]
    for (t, d, col), k in zip(caps, '012345'):
        c.text(24, 356, t, col, 15, mono=False, weight='700', iv=[ph[k]])
        wrap_lines(c, 24, 380, d, 138, PAL['term'], 13, 18, iv=[ph[k]])
    return c.svg('Pipeline de compilação', 'Animação do fluxo: fonte, léxico, sintático (com semântico e gerador), MEPA, interpretador.')


# ===========================================================================
# 2) Tabela de símbolos: inserção e busca
# ===========================================================================
def tabela_insercao_busca():
    S = 3.3
    D = 8 * S + 1.6
    c = Canvas(980, 424, D)
    c.text(24, 34, 'Tabela de símbolos: inserir na declaração, buscar no uso', PAL['text'], 16, mono=False, weight='700')
    rows = {120: 142, 121: 184, 122: 226}
    RH = 34
    c.text(24, 126, 'Vetor de listas (hash)', PAL['muted'], 12, mono=False)
    for idx, y in rows.items():
        c.rect(24, y, 92, RH, PAL['panel'], PAL['border'], 1.5, 6)
        c.text(70, y + 23, f'[{idx}]', PAL['muted'], 14, anchor='middle')
    c.text(70, 274, '⋮', PAL['dim'], 16, anchor='middle')
    c.rect(150, 52, 806, 52, PAL['panel'], PAL['border'], 1.5, 8)
    t0 = [i * S for i in range(9)]
    fs = 17
    cwf = fs * CW

    def iv(i, j=None):
        return [(t0[i], t0[j] if j is not None else t0[i + 1])]

    def src(text, hl, ivs):
        c.text(170, 86, text, PAL['text'], fs, iv=ivs)
        a, n = hl
        c.rect(170 + cwf * a - 3, 66, cwf * n + 6, 28, PAL['blue'], PAL['blue'], 1.5, 5, iv=ivs, op=0.25)

    def hash_arrow(nome, idx, y, ivs, col=None):
        c.rect(22, y - 2, 96, RH + 4, 'none', col or PAL['yellow'], 2.5, 7, iv=ivs)
        c.text(692, y + 14, f'◀ hashMack("{nome}") = {idx}', col or PAL['yellow'], 13, iv=ivs)

    decl = 'var x, y, z : inteiro;'
    for i, nome, idx, end, hl in ((0, 'x', 120, 0, (4, 1)), (1, 'y', 121, 1, (7, 1)), (2, 'z', 122, 2, (10, 1))):
        src(decl, hl, iv(i))
        y = rows[idx]
        hash_arrow(nome, idx, y, iv(i))
        stay = [(t0[i] + 1.0, D)]
        c.rect(150, y, 520, RH, PAL['panel2'], PAL['green'], 1.5, 6, iv=stay)
        c.text(166, y + 23, f'{nome} │ VARIAVEL │ escopo 0 │ endereço {end}', PAL['text'], 14, iv=stay)
    caps = {
        0: 'Declaração: calcula o índice com hashMack, procura o nome no escopo atual (não existe) e insere a entrada {categoria, escopo, endereço}.',
        1: 'Cada nova variável recebe o próximo endereço: y → 1.',
        2: 'Três variáveis → o gerador emite AMEM 3 e reserva M[0], M[1] e M[2].',
    }
    for i, t in caps.items():
        wrap_lines(c, 24, 356, t, 132, PAL['yellow'], 13.5, 18, iv=iv(i))
    c.text(692, 292, 'AMEM 3  →  reserva M[0..2]', PAL['blue'], 15, weight='700', iv=[(t0[2] + 1.2, t0[3])])

    use = 'z := z + x;'
    for i, nome, idx, hl, cap, emit in (
            (3, 'z', 122, (0, 1), 'Uso: busca("z") do lado esquerdo → achou, endereço 2. Fica guardado para o ARMZ do fim.', 'ARMZ 0,2 (no fim)'),
            (4, 'z', 122, (5, 1), 'Uso em expressão: mesma busca (hashMack → bucket → lista). Achou: VARIAVEL, escopo 0, endereço 2.', 'CRVL 0,2'),
            (5, 'x', 120, (9, 1), 'busca("x"): hashMack("x") = 120 → percorre a lista do bucket → endereço 0.', 'CRVL 0,0')):
        src(use, hl, iv(i))
        y = rows[idx]
        hash_arrow(nome, idx, y, iv(i))
        c.rect(146, y - 3, 528, RH + 6, 'none', PAL['cyan'], 2.5, 8, iv=iv(i))
        c.text(692, y + 30, '   achou → ' + emit, PAL['cyan'], 13, weight='700', iv=iv(i))
        wrap_lines(c, 24, 356, cap, 132, PAL['yellow'], 13.5, 18, iv=iv(i))
    ew = [(t0[6], D)]
    yw = 290
    src('w := 1;', (0, 1), ew)
    c.rect(24, yw, 92, RH, PAL['panel'], PAL['red'], 1.5, 6, iv=ew)
    c.text(70, yw + 23, '[h(w)]', PAL['red'], 14, anchor='middle', iv=ew)
    c.text(150, yw + 23, '∅  lista vazia: nome nunca declarado', PAL['red'], 14, iv=ew)
    c.text(692, yw + 14, '◀ hashMack("w") = h(w)', PAL['red'], 13, iv=ew)
    c.text(24, 356, 'Erro semântico: identificador não declarado.', PAL['red'], 14.5, mono=False, weight='700', iv=ew)
    wrap_lines(c, 24, 376, 'A busca não encontra o nome → o compilador para, informa a linha e o tipo do erro. '
               'A redeclaração no mesmo escopo é detectada pela mesma busca, na hora de inserir.',
               132, PAL['yellow'], 13.5, 18, iv=ew)
    return c.svg('Tabela de símbolos: inserção e busca',
                 'Animação: declarações inserem variáveis nos buckets calculados por hashMack; usos fazem busca; nome inexistente gera erro semântico.')


# ===========================================================================
# 3) Tabela de símbolos: escopo e sombreamento
# ===========================================================================
def tabela_escopo():
    D = 25.5
    c = Canvas(980, 392, D)
    c.text(24, 34, 'Escopo: sombreamento e remoção dos símbolos locais', PAL['text'], 16, mono=False, weight='700')
    src_lines = ['var n : inteiro;                 { global }',
                 'procedimento p;',
                 '  var n : inteiro;              { local, mesmo nome }',
                 'inicio  n := 1  fim;             { usa a local }',
                 'inicio  n := 2  fim.             { usa a global }']
    c.rect(24, 52, 560, 124, PAL['panel'], PAL['border'], 1.5, 8)
    for i, ln in enumerate(src_lines):
        c.text(40, 80 + i * 22, ln, PAL['term'], 13)
    S = 4.6
    t = [i * S for i in range(6)]
    t[5] = D

    def iv(i):
        return [(t[i], t[i + 1])]
    # linha realçada no código
    hl_rows = {0: [0], 1: [1, 2], 2: [3], 3: [3], 4: [4]}
    for i, rws in hl_rows.items():
        for r in rws:
            c.rect(28, 62 + r * 22, 552, 22, PAL['blue'], None, 0, 4, iv=iv(i), op=0.22)
    # bucket
    c.text(24, 194, 'Bucket de hashMack("n")', PAL['muted'], 12, mono=False)
    c.rect(24, 200, 96, 44, PAL['panel'], PAL['border'], 1.5, 6)
    c.text(72, 228, '[h(n)]', PAL['muted'], 14, anchor='middle')
    # nó global (sempre, exceto nunca removido)
    gx, lx, ny, nw = 430, 160, 200, 200
    c.rect(gx, ny, nw, 44, PAL['panel2'], PAL['green'], 1.5, 6, iv=[(t[0] + 0.8, D)])
    c.text(gx + 10, ny + 19, 'n · VARIAVEL', PAL['text'], 13, iv=[(t[0] + 0.8, D)])
    c.text(gx + 10, ny + 36, 'escopo 0 · endereço 0', PAL['green'], 12, iv=[(t[0] + 0.8, D)])
    c.line(120, ny + 22, gx - 4, ny + 22, PAL['muted'], 1.5, 'muted', iv=[(t[0] + 0.8, t[1] + 0.8)])
    c.line(120, ny + 22, lx - 4, ny + 22, PAL['muted'], 1.5, 'muted', iv=[(t[1] + 0.8, t[3] + 1.8)])
    c.line(lx + nw + 2, ny + 22, gx - 4, ny + 22, PAL['muted'], 1.5, 'muted', iv=[(t[1] + 0.8, t[3] + 1.8)])
    c.line(120, ny + 22, gx - 4, ny + 22, PAL['muted'], 1.5, 'muted', iv=[(t[3] + 1.8, D)])
    # nó local: aparece no passo 1, some no passo 3 (+1.8s)
    loc_iv = [(t[1] + 0.8, t[3] + 1.8)]
    c.rect(lx, ny, nw, 44, PAL['panel2'], PAL['orange'], 1.5, 6, iv=loc_iv)
    c.text(lx + 10, ny + 19, 'n · VARIAVEL', PAL['text'], 13, iv=loc_iv)
    c.text(lx + 10, ny + 36, 'escopo 1 · endereço 0', PAL['orange'], 12, iv=loc_iv)
    c.text(lx + nw / 2, ny - 10, 'inserido no INÍCIO da lista', PAL['orange'], 11, mono=False, anchor='middle', iv=[(t[1] + 0.8, t[2])])
    # busca passo 2 (usa local) e passo 4 (usa global)
    c.rect(lx - 4, ny - 4, nw + 8, 52, 'none', PAL['cyan'], 2.6, 8, iv=iv(2))
    c.text(lx + nw / 2, ny + 66, 'busca percorre do início → acha a local primeiro', PAL['cyan'], 12, mono=False, anchor='middle', iv=iv(2))
    c.text(lx + nw / 2, ny + 86, 'ARMZ 1,0', PAL['blue'], 15, weight='700', anchor='middle', iv=iv(2))
    c.rect(gx - 4, ny - 4, nw + 8, 52, 'none', PAL['cyan'], 2.6, 8, iv=iv(4))
    c.text(gx + nw / 2, ny + 66, 'só a global existe na lista', PAL['cyan'], 12, mono=False, anchor='middle', iv=iv(4))
    c.text(gx + nw / 2, ny + 86, 'ARMZ 0,0', PAL['blue'], 15, weight='700', anchor='middle', iv=iv(4))
    # remoção passo 3
    c.text(lx + nw / 2, ny + 66, 'removido ao fim da rotina', PAL['red'], 12, mono=False, anchor='middle', iv=[(t[3], t[3] + 1.8)])
    c.line(lx + 4, ny + 22, lx + nw - 4, ny + 22, PAL['red'], 3, iv=[(t[3] + 0.3, t[3] + 1.8)])
    caps = {
        0: 'Variável global: entra na tabela com escopo 0 e endereço 0 (endereços recomeçam em 0 em cada escopo).',
        1: 'Dentro da rotina, um n local é permitido: “já declarado” compara nome E escopo. O novo símbolo entra no início da lista → sombreia o global.',
        2: 'Uso de n dentro de p: a busca percorre a lista do início e encontra a local primeiro. Nível 1 → ARMZ 1,0.',
        3: 'Ao terminar a rotina, os símbolos locais (parâmetros e variáveis) saem da tabela. Por isso a tabela impressa no final mostra só globais.',
        4: 'Depois da rotina, n volta a ser o global: nível 0 → ARMZ 0,0.',
    }
    for i, tx in caps.items():
        wrap_lines(c, 24, 330, tx, 132, PAL['yellow'], 13.5, 18, iv=iv(i))
    return c.svg('Tabela de símbolos: escopo',
                 'Animação: variável local com o mesmo nome de uma global sombreia a global e é removida ao fim da rotina.')


# ===========================================================================
# 4) Geração de código dentro da ASDR
# ===========================================================================
def _gen(title, source_tokens, steps, D_step=2.6, H=400):
    n = len(steps)
    D = n * D_step + 2.8
    c = Canvas(980, H, D)
    c.text(24, 34, title, PAL['text'], 16, mono=False, weight='700')
    fs = 16
    cwf = fs * CW
    toks = source_tokens
    offs, pos = [], 0
    for tk in toks:
        offs.append(pos)
        pos += len(tk) + 1
    text = ' '.join(toks)
    # painéis
    c.rect(24, 52, 580, 58, PAL['panel'], PAL['border'], 1.5, 8)
    c.text(34, 66, 'código-fonte Portugol', PAL['muted'], 11, mono=False)
    c.rect(24, 122, 580, 52, PAL['panel'], PAL['border'], 1.5, 8)
    c.text(34, 136, 'função da gramática em execução (ASDR)', PAL['muted'], 11, mono=False)
    c.rect(24, 186, 580, 52, PAL['panel'], PAL['border'], 1.5, 8)
    c.text(34, 200, 'semântico: tabela de símbolos', PAL['muted'], 11, mono=False)
    c.rect(24, 250, 580, H - 250 - 20, PAL['panel'], PAL['border'], 1.5, 8)
    c.text(34, 264, 'o que acontece', PAL['muted'], 11, mono=False)
    c.rect(624, 52, 332, H - 52 - 20, PAL['panel'], PAL['border'], 1.5, 8)
    c.text(636, 68, 'código MEPA emitido (stdout)', PAL['muted'], 11, mono=False)
    c.text(40, 94, text, PAL['text'], fs)
    emitted_y = 94
    row = 0
    for k, st in enumerate(steps):
        a, b = k * D_step, (k + 1) * D_step if k < n - 1 else D
        iv = [(a, b)]
        if st.get('hl'):
            t0, t1 = st['hl']
            x = 40 + cwf * offs[t0] - 3
            w = cwf * (offs[t1] + len(toks[t1]) - offs[t0]) + 6
            c.rect(x, 74, w, 28, PAL['blue'], PAL['blue'], 1.5, 5, iv=iv, op=0.28)
        c.text(40, 160, st['call'], PAL['blue'], 13, iv=iv)
        if st.get('note'):
            c.text(40, 224, st['note'], PAL['cyan'], 13, iv=iv)
        wrap_lines(c, 40, 284, st['cap'], 78, PAL['yellow'], 13.5, 18, iv=iv)
        for ln in st.get('emit', []):
            y = 94 + row * 19
            col = op_color(ln)
            c.text(640, y, ln, PAL['green'], 14, weight='700', iv=[(a, b)])
            if b < D:
                c.text(640, y, ln, col, 14, iv=[(b, D)])
            row += 1
    return c.svg(title, 'Animação passo a passo da geração de código dentro da análise sintática descendente recursiva.')


def geracao_atribuicao():
    toks = ['z', ':=', 'z', '+', 'x', ';']
    steps = [
        dict(hl=None, call='comando_atribuicao()', cap='Início do comando de atribuição. A gramática é <identificador> := <expressão>.'),
        dict(hl=(0, 0), call='comando_atribuicao → consome(IDENTIFICADOR)', note='busca("z") → VARIAVEL · escopo 0 · endereço 2',
             cap='Semântico: z foi declarada? Sim. Guarda o endereço 2 para gravar o resultado no fim.'),
        dict(hl=(1, 1), call='comando_atribuicao → consome(ATRIBUICAO) → expressao()', cap='Consome “:=” e passa a analisar a expressão do lado direito.'),
        dict(hl=(2, 2), call='expressao → expressao_simples → termo → fator', note='busca("z") → endereço 2',
             emit=['CRVL 0,2'], cap='fator(): identificador em expressão → CRVL nível,endereço. O código sai na hora em que o átomo é consumido.'),
        dict(hl=(3, 3), call='expressao_simples: lê o operador “+”', cap='Guarda o operador. A instrução só é emitida depois do 2º operando (notação pós-fixa).'),
        dict(hl=(4, 4), call='expressao_simples → termo → fator', note='busca("x") → endereço 0', emit=['CRVL 0,0'],
             cap='Segundo operando: CRVL 0,0 (x está no nível 0, endereço 0).'),
        dict(hl=(2, 4), call='expressao_simples: operandos prontos', emit=['SOMA'],
             cap='Com os dois operandos na pilha, emite o operador: SOMA. É assim que a ASDR produz pós-fixa sem montar árvore.'),
        dict(hl=(5, 5), call='comando_atribuicao: fim da expressão', note='endereço guardado no passo 2 → 2', emit=['ARMZ 0,2'],
             cap='Desempilha o resultado e grava em z: ARMZ nível,endereço.'),
    ]
    return _gen('Geração de código na ASDR: z := z + x;', toks, steps, 2.7, 330)


def geracao_enquanto():
    toks = ['enquanto', 'y', '>', '0', 'faca', 'inicio', 'z', ':=', 'z', '+', 'x', ';',
            'y', ':=', 'y', '-', '1', 'fim']
    steps = [
        dict(hl=(0, 0), call='comando_enquanto()', note='L2 = proximo_rotulo() · L3 = proximo_rotulo()', emit=['L2: NADA'],
             cap='Gera os rótulos do laço e marca o ponto para onde o laço volta.'),
        dict(hl=(1, 3), call='expressao → expressao_simples → termo → fator', note='busca("y") → endereço 1',
             emit=['CRVL 0,1', 'CRCT 0', 'CMMA'], cap='A condição vira pós-fixa: y, 0 e depois o relacional CMMA (>).'),
        dict(hl=(4, 4), call='comando_enquanto: consome(FACA)', emit=['DSVF L3'],
             cap='Se a condição der falso (0), desvia para o fim do laço (L3). DSVF desempilha o teste.'),
        dict(hl=(5, 11), call='comando → comando_composto → comando_atribuicao', note='z (end. 2) · x (end. 0)',
             emit=['CRVL 0,2', 'CRVL 0,0', 'SOMA', 'ARMZ 0,2'], cap='Corpo do laço, 1º comando: z := z + x (igual ao exemplo anterior).'),
        dict(hl=(12, 16), call='comando_composto → comando_atribuicao', note='y (end. 1)',
             emit=['CRVL 0,1', 'CRCT 1', 'SUBT', 'ARMZ 0,1'], cap='2º comando: y := y − 1.'),
        dict(hl=(17, 17), call='comando_composto: consome(FIM) · volta a comando_enquanto', emit=['DSVS L2'],
             cap='Fim do corpo: salta de volta ao teste da condição (L2).'),
        dict(hl=None, call='comando_enquanto: fim', emit=['L3: NADA'],
             cap='Marca a saída do laço: é para cá que o DSVF salta quando y > 0 deixa de valer.'),
    ]
    return _gen('Geração de código na ASDR: enquanto y > 0 faca …', toks, steps, 3.0, 430)


# ===========================================================================
# 5) Execução na pilha MEPA (simulador fiel ao interpretador da disciplina)
# ===========================================================================
def assemble(lines):
    prog, labels = [], {}
    for ln in lines:
        lab = None
        if ':' in ln:
            lab, ln = [x.strip() for x in ln.split(':', 1)]
        parts = ln.split(None, 1)
        args = [a.strip() for a in parts[1].split(',')] if len(parts) > 1 else []
        if lab:
            labels[lab] = len(prog)
        prog.append((lab, parts[0], args))
    return prog, labels


def simulate(lines, inputs=(), ncells=6, names=None):
    """RTPR n desempilha só D[1] e o endereço de retorno (como o interpretador da disciplina)."""
    names = names or {}
    prog, labels = assemble(lines)
    M = [None] * 64
    s, pc, D = -1, 0, [0, 0]
    inp, out, tr = list(inputs), [], []

    def nm(addr, m):
        return names.get(addr) if m == 0 else None

    def snap(pc_exec, cap):
        tr.append(dict(pc=pc_exec, M=[M[i] if i <= s else None for i in range(ncells)], s=s, D1=D[1],
                       out=list(out), cap=cap))
    tr.append(dict(pc=None, M=[None] * ncells, s=-1, D1=0, out=[], cap='Início: pilha vazia, s = −1.'))
    while True:
        lab, op, a = prog[pc]
        cur, cap = pc, ''
        npc = pc + 1
        if op == 'INPP':
            s, D = -1, [0, 0]
            cap = 'INPP: inicia a máquina (s = −1, D[0] = D[1] = 0).'
        elif op == 'AMEM':
            n = int(a[0]); s += n
            cap = f'AMEM {n}: reserva {n} posição(ões) na pilha (s = {s}).'
        elif op == 'DMEM':
            n = int(a[0]); s -= n
            cap = f'DMEM {n}: libera {n} posição(ões) (s = {s}).'
        elif op == 'CRCT':
            s += 1; M[s] = int(a[0])
            cap = f'CRCT {a[0]}: empilha a constante {a[0]}.'
        elif op == 'CRVL':
            m, n = int(a[0]), int(a[1]); ad = D[m] + n; s += 1; M[s] = M[ad]
            who = f' ({nm(ad, m)})' if nm(ad, m) else ''
            cap = f'CRVL {m},{n}: empilha M[{ad}]{who} = {M[s]}.'
        elif op == 'ARMZ':
            m, n = int(a[0]), int(a[1]); ad = D[m] + n; M[ad] = M[s]; v = M[s]; s -= 1
            who = f' ({nm(ad, m)})' if nm(ad, m) else ''
            cap = f'ARMZ {m},{n}: desempilha {v} e grava em M[{ad}]{who}.'
        elif op in ('SOMA', 'SUBT', 'MULT', 'CMMA', 'CMME', 'CMIG'):
            y, x = M[s], M[s - 1]; s -= 1
            r = {'SOMA': x + y, 'SUBT': x - y, 'MULT': x * y, 'CMMA': int(x > y), 'CMME': int(x < y), 'CMIG': int(x == y)}[op]
            M[s] = r
            sym = {'SOMA': '+', 'SUBT': '−', 'MULT': '×', 'CMMA': '>', 'CMME': '<', 'CMIG': '='}[op]
            cap = f'{op}: desempilha {x} e {y}, empilha {x} {sym} {y} = {r}.'
        elif op == 'DSVS':
            npc = labels[a[0]]
            cap = f'DSVS {a[0]}: desvia incondicionalmente para {a[0]}.'
        elif op == 'DSVF':
            v = M[s]; s -= 1
            if v == 0:
                npc = labels[a[0]]
                cap = f'DSVF {a[0]}: topo = 0 (falso) → salta para {a[0]}.'
            else:
                cap = f'DSVF {a[0]}: topo = 1 (verdadeiro) → continua.'
        elif op == 'NADA':
            cap = 'NADA: só marca o rótulo; não faz nada.'
        elif op == 'LEIT':
            s += 1; M[s] = inp.pop(0)
            cap = f'LEIT: lê da entrada e empilha {M[s]}.'
        elif op == 'IMPR':
            out.append(M[s]); v = M[s]; s -= 1
            cap = f'IMPR: desempilha {v} e imprime.'
        elif op == 'CHPR':
            s += 1; M[s] = pc + 2; npc = labels[a[0]]
            cap = f'CHPR {a[0]}: empilha o endereço de retorno (linha {pc + 2}) e salta para {a[0]}.'
        elif op == 'ENPR':
            s += 1; M[s] = D[1]; D[1] = s + 1
            cap = f'ENPR: guarda o D[1] antigo ({M[s]}) e faz D[1] = {D[1]} (início do quadro).'
        elif op == 'RTPR':
            D[1] = M[s]; npc = M[s - 1] - 1; s -= 2
            cap = f'RTPR: restaura D[1] = {D[1]}, volta à linha {npc + 1} e desempilha 2 células.'
        elif op == 'PARA':
            cap = 'PARA: fim da execução.'
            snap(cur, cap)
            break
        snap(cur, cap)
        pc = npc
    return tr


def build_exec(title, lines, tr, ncells, notes, comments=None, code_w=300, durs=None, show_d1=False,
               input_txt=None, hold=3.0, desc=''):
    comments = comments or {}
    n = len(tr)
    durs = durs or [0.75] * n
    times = [0.0]
    for d in durs:
        times.append(times[-1] + d)
    D = times[-1] + hold
    times[-1] = D
    LH = 17
    code_h = len(lines) * LH + 22
    H = 48 + code_h + 24
    W = 20 + code_w + 20 + 90 + 120 + 160 + 20 + 240 + 20
    c = Canvas(W, H, D)
    c.text(24, 32, title, PAL['text'], 16, mono=False, weight='700')
    # --- código
    c.rect(20, 48, code_w, code_h, PAL['panel'], PAL['border'], 1.5, 8)
    pcs = [t['pc'] for t in tr]
    for i, ln in enumerate(lines):
        y = 48 + 12 + i * LH
        hv = [None if p != i else 1 for p in pcs]
        for v, ivs in group_intervals(hv, times).items():
            c.rect(24, y + 1, code_w - 8, LH - 1, PAL['blue'], None, 0, 3, iv=ivs, op=0.28)
            c.rect(24, y + 1, 3, LH - 1, PAL['yellow'], iv=ivs)
        c.text(32, y + 13, f'{i + 1:02d}', PAL['dim'], 11.5)
        c.text(58, y + 13, ln, op_color(ln), 12.5)
        if (i + 1) in comments:
            c.text(58 + 12.5 * CW * 15, y + 13, comments[i + 1], PAL['muted'], 11, mono=False, italic=True)
    # --- células
    cx0 = 20 + code_w + 20 + 90
    cwid, chei, gap = 120, 40, 6
    ytop = 70
    base_y = ytop + ncells * (chei + gap) - gap
    for i in range(ncells):
        y = base_y - chei - i * (chei + gap)
        live = [1 if t['s'] >= i else None for t in tr]
        c.rect(cx0, y, cwid, chei, PAL['bg'], PAL['dim'], 1.2, 6)
        for v, ivs in group_intervals(live, times).items():
            c.rect(cx0, y, cwid, chei, PAL['panel2'], PAL['blue'], 1.5, 6, iv=ivs)
        c.text(cx0 + 8, y + 15, f'M[{i}]', PAL['muted'], 11)
        vals = [t['M'][i] for t in tr]
        for v, ivs in group_intervals(vals, times).items():
            c.text(cx0 + cwid - 12, y + 28, str(v), PAL['text'], 16, weight='700', anchor='end', iv=ivs)
        chg = [1 if (tr[k]['M'][i] is not None and (k == 0 or tr[k - 1]['M'][i] != tr[k]['M'][i])) else None
               for k in range(n)]
        for v, ivs in group_intervals(chg, times).items():
            c.rect(cx0 - 2, y - 2, cwid + 4, chei + 4, 'none', PAL['yellow'], 2.5, 8, iv=ivs)
        if i in notes:
            txt, col = notes[i]
            for v, ivs in group_intervals(live, times).items():
                c.text(cx0 + cwid + 12, y + 25, txt, col, 12, mono=False, iv=ivs)
        # ponteiros
        sp = [1 if t['s'] == i else None for t in tr]
        for v, ivs in group_intervals(sp, times).items():
            c.text(cx0 - 10, y + 26, 's ▶', PAL['yellow'], 14, weight='700', anchor='end', iv=ivs)
        if show_d1:
            dp = [1 if (t['D1'] == i and t['D1'] > 0) else None for t in tr]
            for v, ivs in group_intervals(dp, times).items():
                c.text(cx0 - 52, y + 26, 'D[1] ▶', PAL['pink'], 13, weight='700', anchor='end', iv=ivs)
    c.text(cx0, base_y + 22, 'base da pilha ↑ topo', PAL['dim'], 11, mono=False)
    # --- painel direito
    rx = W - 20 - 240
    def panel(y, h, label):
        c.rect(rx, y, 240, h, PAL['panel'], PAL['border'], 1.5, 8)
        c.text(rx + 10, y + 16, label, PAL['muted'], 11, mono=False)
    y = 48
    if input_txt:
        panel(y, 50, 'entrada (LEIT)'); c.text(rx + 10, y + 40, input_txt, PAL['cyan'], 14, weight='700'); y += 60
    panel(y, 62, 'registradores')
    for v, ivs in group_intervals([t['s'] for t in tr], times).items():
        c.text(rx + 10, y + 36, f's = {v}', PAL['yellow'], 15, weight='700', iv=ivs)
    for v, ivs in group_intervals([t['D1'] for t in tr], times).items():
        c.text(rx + 10, y + 55, f'D[1] = {v}', PAL['pink'], 15, weight='700', iv=ivs)
    y += 72
    panel(y, 50, 'saída (IMPR)')
    for v, ivs in group_intervals([' '.join(map(str, t['out'])) or None for t in tr], times).items():
        c.text(rx + 10, y + 40, v, PAL['green'], 15, weight='700', iv=ivs)
    y += 60
    panel(y, H - y - 20, 'o que a instrução faz')
    for k, t in enumerate(tr):
        wrap_lines(c, rx + 10, y + 40, t['cap'], 32, PAL['yellow'], 13, 18, iv=[(times[k], times[k + 1])])
        c.text(rx + 230, y + 16, f'passo {k}/{n - 1}', PAL['dim'], 11, mono=False, anchor='end', iv=[(times[k], times[k + 1])])
    return c.svg(title, desc)


V08 = ['INPP', 'AMEM 3', 'L1: NADA', 'LEIT', 'ARMZ 0,0', 'LEIT', 'ARMZ 0,1', 'CRCT 0',
       'ARMZ 0,2', 'L2: NADA', 'CRVL 0,1', 'CRCT 0', 'CMMA', 'DSVF L3', 'CRVL 0,2',
       'CRVL 0,0', 'SOMA', 'ARMZ 0,2', 'CRVL 0,1', 'CRCT 1', 'SUBT', 'ARMZ 0,1',
       'DSVS L2', 'L3: NADA', 'CRVL 0,2', 'IMPR', 'DMEM 3', 'PARA']


def execucao_mepa():
    tr = simulate(V08, [4, 3], ncells=5, names={0: 'x', 1: 'y', 2: 'z'})
    assert tr[-1]['out'] == [12], tr[-1]['out']
    durs, it = [0.8], 0
    for k in range(1, len(tr)):
        pc = tr[k]['pc']
        if pc == 9:            # L2: NADA (início de cada iteração)
            it += 1
        durs.append(0.75 if it <= 1 else 0.38)
    notes = {0: ('x', PAL['blue']), 1: ('y', PAL['blue']), 2: ('z', PAL['blue']),
             3: ('temporário', PAL['muted']), 4: ('temporário', PAL['muted'])}
    return build_exec('Executando o código gerado para v08 (multiplicação por somas sucessivas)', V08, tr, 5,
                      notes, durs=durs, input_txt='x = 4, y = 3',
                      desc='Execução passo a passo da pilha MEPA para 4 x 3 = 12.')


# ===========================================================================
# 6) Chamada de função na pilha
# ===========================================================================
FUNC = ['INPP', 'AMEM 1', 'DSVS L1', 'L2: NADA', 'ENPR', 'CRVL 1,-3', 'CRCT 2', 'MULT',
        'ARMZ 1,-4', 'RTPR 1', 'L1: NADA', 'AMEM 1', 'CRCT 3', 'CHPR L2', 'DMEM 1',
        'ARMZ 0,0', 'CRVL 0,0', 'IMPR', 'DMEM 1', 'PARA']


def chamada_funcao():
    tr = simulate(FUNC, [], ncells=7, names={0: 'r'})
    assert tr[-1]['out'] == [6], tr[-1]['out']
    comments = {9: '← dobro := x * 2  (retorno, −4)', 12: '← espaço do resultado', 13: '← argumento 3',
                14: '← guarda retorno e salta', 15: '← remove o parâmetro (n = 1)', 16: '← r := dobro(3)'}
    notes = {0: ('r (variável global)', PAL['blue']), 1: ('resultado da função  (1,−4)', PAL['green']),
             2: ('parâmetro x  (1,−3)', PAL['cyan']), 3: ('endereço de retorno (CHPR)', PAL['orange']),
             4: ('D[1] antigo (ENPR)', PAL['pink']), 5: ('temporário', PAL['muted']), 6: ('temporário', PAL['muted'])}
    durs = [0.9] + [1.3] * (len(tr) - 1)
    return build_exec('Chamada de função na pilha: r := dobro(3), com  funcao inteiro dobro(x : inteiro)', FUNC, tr, 7, notes,
                      comments=comments, code_w=420, durs=durs, show_d1=True, hold=3.5,
                      desc='Animação da pilha MEPA numa chamada de função: AMEM 1, argumento, CHPR, ENPR, retorno, DMEM.')


ALL = {
    'pipeline.svg': pipeline,
    'tabela-insercao-busca.svg': tabela_insercao_busca,
    'tabela-escopo.svg': tabela_escopo,
    'geracao-atribuicao.svg': geracao_atribuicao,
    'geracao-enquanto.svg': geracao_enquanto,
    'execucao-mepa.svg': execucao_mepa,
    'chamada-funcao.svg': chamada_funcao,
}
