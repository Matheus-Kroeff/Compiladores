<h1>
  <img src="docs/img/logo-compilador.svg" alt="Ícone de compilador" height="56" align="absmiddle">
  Compilador Portugol → MEPA
</h1>

![Linguagem](https://img.shields.io/badge/linguagem-C-00599C?logo=c&logoColor=white)
![Alvo](https://img.shields.io/badge/alvo-MEPA-orange)
![Valgrind](https://img.shields.io/badge/valgrind-0%20erros-brightgreen)
![Disciplina](https://img.shields.io/badge/Compiladores-Mackenzie-red)

Compilador completo (léxico, sintático, semântico e gerador de código) que traduz programas escritos em **Portugol** para código da **MEPA**, a máquina de pilha usada na disciplina de Compiladores. Trabalho 2 da disciplina, sob orientação do professor **Fabio Lubacheski**.

![Pipeline de compilação](docs/img/pipeline.svg)

> Todas as animações deste README são SVGs (rodam direto no GitHub, sem plugin). As demos de terminal reproduzem **saídas reais** do compilador, do interpretador MEPA e do valgrind.

## Sumário

1. [Demonstração rápida](#1-demonstração-rápida)
2. [Como compilar e executar](#2-como-compilar-e-executar)
3. [A linguagem Portugol](#3-a-linguagem-portugol)
4. [Como o compilador funciona](#4-como-o-compilador-funciona)
5. [Tabela de símbolos](#5-tabela-de-símbolos)
6. [Análise semântica e mensagens de erro](#6-análise-semântica-e-mensagens-de-erro)
7. [Geração de código MEPA](#7-geração-de-código-mepa)
8. [Procedimentos e funções](#8-procedimentos-e-funções)
9. [Decisões de projeto](#9-decisões-de-projeto)
10. [Comportamentos do interpretador MEPA e como foram tratados](#10-comportamentos-do-interpretador-mepa-e-como-foram-tratados)
11. [Testes](#11-testes)
12. [Verificação de memória (valgrind)](#12-verificação-de-memória-valgrind)
13. [Limitações conhecidas](#13-limitações-conhecidas)
14. [Organização dos arquivos](#14-organização-dos-arquivos)
15. [Como as animações foram feitas](#15-como-as-animações-foram-feitas)
16. [Autores e contatos](#16-autores-e-contatos)

---

## 1. Demonstração rápida

Compilando e executando um programa que multiplica dois números por somas sucessivas (`v08_multiplicacao.txt`). O código MEPA vai para a tela, depois para um arquivo, e então roda no interpretador da disciplina (entrada `4` e `6`, saída `24`):

![Demo: compilar e executar v08](docs/img/demo-multiplicacao.svg)

Outro programa: o maior entre dois números (entrada `3` e `5`, saída `5`):

![Demo: maior de dois números](docs/img/demo-maior.svg)

## 2. Como compilar e executar

### Pré-requisitos

| Item | Observação |
|---|---|
| `gcc` | testado em Linux/WSL |
| `hash_mack.o` | função `hashMack`, **fornecida pelo professor**, deve ficar na mesma pasta |
| `mepa` | interpretador MEPA da disciplina (executável), na mesma pasta |
| `valgrind` | opcional, para a verificação de memória |

> ⚠️ **Não sobrescreva o `hash_mack.o`.** Se ele for regravado (por exemplo, ao compilar `testa_hash_mack.c` com `-o hash_mack.o`), o link falha com `multiple definition of main` e `undefined reference to hashMack`. Restaure a versão original (`git restore hash_mack.o`) e confira com `nm hash_mack.o` que o símbolo `hashMack` está definido.

### Compilação

```bash
gcc -Wall -Wno-unused-result -g -Og compilador.c hash_mack.o -o compilador
```

`compilador.c` inclui `lexico.c` e `sintatico.c`; a tabela de símbolos está em `semantico.c`.

### Execução

```bash
./compilador programa.txt
```

A saída mostra o **código MEPA** e a **tabela de símbolos**. Os dois usam canais diferentes:

| Conteúdo | Canal |
|---|---|
| código MEPA | saída padrão (`stdout`) |
| tabela de símbolos | saída de erro (`stderr`) |

Assim as duas aparecem no monitor, mas é possível gravar só o código MEPA e executá-lo direto no interpretador da disciplina:

```bash
./compilador programa.txt > programa.mepa
./mepa -r -f programa.mepa
```

Em caso de erro, o compilador **para na primeira ocorrência** e informa a linha e o tipo do erro (léxico, sintático ou semântico). Nesse caso, **não execute o `.mepa`** (veja [seção 6](#6-análise-semântica-e-mensagens-de-erro)).

## 3. A linguagem Portugol

Gramática (notação EBNF; `{ α }` = zero ou mais vezes, `[ β ]` = opcional):

<details>
<summary><b>Ver a gramática completa</b></summary>

```ebnf
<programa>               ::= algoritmo identificador ';' <bloco> '.'
<bloco>                  ::= <declaração_variáveis> <declaração_de_rotinas> <comando_composto>
<declaração_variáveis>   ::= [ var <lista_variaveis> ';' { <lista_variaveis> ';' } ]
<lista_variaveis>        ::= identificador { ',' identificador } ':' <tipo>
<declaracao_de_rotinas>  ::= { <declaração_de_função> | <declaração_de_procedimento> }

<declaração_de_função>   ::= funcao <tipo> identificador <parametros_formais>
                             <declaracao_de_variaveis> <comando_composto>
<declaracao_de_procedimento> ::= procedimento identificador <parametros_formais>
                             <declaracao_de_variaveis> <comando_composto>

<tipo>                   ::= caractere | inteiro | logico
<parâmetros_formais>     ::= '(' <parâmetro_formal> { ';' <parâmetro_formal> } ')' | '(' ')'
<parâmetro_formal>       ::= [ var ] <lista_variaveis>

<comando_composto>       ::= inicio <comando> { ';' <comando> } fim
<comando>                ::= <comando_atribuição> | <comando_entrada> | <comando_saída>
                           | <comando_condicional> | <comando_repeticao>
                           | <chamada_procedimento> | <comando_composto>

<comando_atribuição>     ::= identificador ':=' <expressão>
<comando_entrada>        ::= leia '(' identificador { ',' identificador } ')'
<comando_saída>          ::= escreva '(' <lista_expressão> ')'
<comando_condicional>    ::= se <expressão> entao <comando> [ senao <comando> ]
<comando_repeticao>      ::= enquanto <expressão> faca <comando>
<chamada_procedimento>   ::= identificador [ '(' <lista_expressão> ')' ]
<lista_expressão>        ::= <expressão> { ',' <expressão> }

<expressão>              ::= <expressão_simples> [ <operador_relacional> <expressão_simples> ]
<operador_relacional>    ::= '<>' | '<' | '<=' | '>=' | '>' | '='
<expressão_simples>      ::= <termo> { <operador_adição> <termo> }
<operador_adição>        ::= '+' | '-' | mod | ou
<termo>                  ::= <fator> { <operador_multiplicação> <fator> }
<operador_multiplicação> ::= '*' | div | e
<fator>                  ::= identificador [ '(' <lista_expressão> ')' ] | constinteiro | constchar
                           | '(' <expressão> ')' | ( '+' | '-' | nao ) <fator> | verdadeiro | falso
```

</details>

Detalhes úteis:

- Comentários usam `{- ... -}`; um comentário que nunca fecha é erro léxico.
- Os testes `v04` e `e04` exercitam maiúsculas e minúsculas em palavras reservadas e identificadores.
- Identificadores são truncados em 15 caracteres.

Exemplo (`v08_multiplicacao.txt`):

```pascal
algoritmo v08;
var x, y, z : inteiro;
inicio
    leia(x, y);
    z := 0;
    enquanto y > 0 faca
    inicio
        z := z + x;
        y := y - 1
    fim;
    escreva(z)
fim.
```

## 4. Como o compilador funciona

O compilador faz **uma única passada** sobre o programa. Não existe uma etapa semântica separada: as verificações semânticas e a geração de código estão dentro das próprias funções do analisador sintático (tradução dirigida pela sintaxe).

| Etapa | Arquivo | O que faz |
|---|---|---|
| Léxico | `lexico.c` | `obter_atomo` agrupa caracteres em átomos (palavras reservadas, identificadores, constantes, operadores), ignora espaços e comentários e acusa erro léxico com a linha. |
| Sintático (ASDR) | `sintatico.c` | Analisador descendente recursivo: uma função por regra da gramática. Pede o próximo átomo ao léxico e o consome conforme a gramática. |
| Semântico | `semantico.c` + chamadas em `sintatico.c` | Tabela de símbolos com hash: insere declarações, busca usos, confere categorias e número de argumentos, calcula endereços. |
| Geração de código | `sintatico.c` | Emite MEPA nas funções da gramática: expressões em pós-fixa, rótulos `Lk`, desvios, chamadas. |
| Execução | `mepa` | Interpretador da disciplina, fora do compilador. |

A animação abaixo mostra duas das construções mais importantes dentro da ASDR: a **atribuição** e o laço **`enquanto`**. Veja como a chamada à tabela de símbolos e a emissão de código acontecem *durante* a análise.

![Geração de código na ASDR: atribuição](docs/img/geracao-atribuicao.svg)

![Geração de código na ASDR: enquanto](docs/img/geracao-enquanto.svg)

Repare em dois pontos:

- As expressões saem em **notação pós-fixa**: o operador só é emitido depois do segundo operando. Não há árvore sintática; a própria ordem das chamadas recursivas produz a pós-fixa.
- Cada `enquanto` pede **dois rótulos novos** (`L2` e `L3` no exemplo). Como todos os rótulos vêm de um único contador, laços e condicionais aninhados nunca colidem.

## 5. Tabela de símbolos

### Estrutura

A tabela é um **vetor de listas encadeadas**, indexado pela função `hashMack` (fornecida pelo professor). Colisões são tratadas por lista encadeada: nomes com o mesmo índice ficam na mesma lista.

Cada entrada guarda:

| Campo | Significado |
|---|---|
| ID | nome do identificador (até 15 caracteres) |
| endereço | deslocamento na memória MEPA (variáveis e locais) ou `-(n+3-i)` (parâmetros) |
| rótulo | rótulo de entrada da rotina (usado no `CHPR`) |
| nº de parâmetros | para funções e procedimentos |
| categoria | variável (impressa como `VARIAVEL`), parâmetro, função ou procedimento |
| escopo | `0` = global, `1` = local |

Operações implementadas em `semantico.c`: busca, inserção, ajuste de endereços de rotinas (parâmetros), remoção dos símbolos locais, impressão e liberação da memória.

### Inserção e busca

Na declaração, o compilador procura o nome no escopo atual. Se não existe, insere. No uso, procura em qualquer escopo (o local primeiro). Se não achar, é erro semântico.

![Tabela de símbolos: inserção e busca](docs/img/tabela-insercao-busca.svg)

### Escopo e sombreamento

Novos símbolos entram **no início** da lista encadeada. Por isso, uma variável local com o mesmo nome de uma global é encontrada primeiro (**sombreamento**). A checagem de "já declarado" compara nome **e** escopo, então esse caso é permitido. Ao fim de cada rotina, os símbolos locais (parâmetros e variáveis locais) são **removidos**.

![Tabela de símbolos: escopo](docs/img/tabela-escopo.svg)

Por isso a tabela impressa no final contém **apenas símbolos globais**:

```text
--- TABELA DE SÍMBOLOS ---
[120] ID: x               | Categoria: VARIAVEL     | Escopo: 0 | Endereço: 0
[121] ID: y               | Categoria: VARIAVEL     | Escopo: 0 | Endereço: 1
[122] ID: z               | Categoria: VARIAVEL     | Escopo: 0 | Endereço: 2
---------------------------
```

O número entre colchetes é o índice do bucket devolvido por `hashMack`.

## 6. Análise semântica e mensagens de erro

Verificações implementadas:

| Verificação | Exemplo |
|---|---|
| identificador declarado mais de uma vez **no mesmo escopo** | `var a : inteiro; A : caractere;` |
| identificador usado **sem declaração** | `z := 5` com `z` não declarada |
| uso incompatível com a categoria | atribuir a um procedimento; usar procedimento dentro de expressão; ler (`leia`) um nome de função |
| atribuição ao nome de função **só dentro dela** | `f := ...` fora de `f` é erro |
| número de argumentos diferente do número de parâmetros | `p(1,2)` para `p(a)` |

Além dessas, o léxico detecta caracteres inválidos e comentários não fechados, e o sintático detecta violações da gramática. Os três tipos de erro informam **a linha**, e o compilador **para no primeiro**.

Exemplo de erro sintático (falta `entao`; arquivo `e02_erro_sintatico.txt`):

![Demo: erro sintático](docs/img/demo-erro.svg)

**Atenção:** como o código MEPA gerado até o erro já foi impresso, ao redirecionar a saída para um arquivo o `.mepa` fica **incompleto**. O interpretador acusa erro de sintaxe e não termina sozinho (use `Ctrl+C`). Se o compilador reportar erro, não execute o arquivo gerado.

## 7. Geração de código MEPA

A MEPA é uma máquina de pilha: `M[]` é a memória/pilha, `s` aponta o topo, e as variáveis globais ficam no início (`D[0]`).

### Esquemas de tradução

| Construção | Código gerado |
|---|---|
| programa | `INPP` · `AMEM n` (n variáveis globais) · [`DSVS L1` · rotinas] · `L1: NADA` · comandos · `DMEM n` · `PARA` |
| constante `k` | `CRCT k` |
| variável | `CRVL nível,endereço` |
| atribuição `v := e` | código de `e` · `ARMZ nível,endereço` |
| `leia(v1, v2)` | para cada variável: `LEIT` · `ARMZ nível,endereço` |
| `escreva(e)` | código de `e` · `IMPR` |
| expressão `a op b` | `a` · `b` · operador (pós-fixa) |
| `se E entao C1 senao C2` | `E` · `DSVF L1` · `C1` · `DSVS L2` · `L1: NADA` · `C2` · `L2: NADA` |
| `enquanto E faca C` | `L1: NADA` · `E` · `DSVF L2` · `C` · `DSVS L1` · `L2: NADA` |
| chamada de procedimento | argumentos · `CHPR Lk` · `DMEM n` (se n > 0) |
| chamada de função | `AMEM 1` · argumentos · `CHPR Lk` · `DMEM n` (se n > 0) |

Operadores (conjunto de instruções da disciplina):

| Operador | Instrução | | Operador | Instrução |
|---|---|---|---|---|
| `+` | `SOMA` | | `<` | `CMME` |
| `-` | `SUBT` | | `>` | `CMMA` |
| `*` | `MULT` | | `=` | `CMIG` |
| `div` | `DIVI` | | `<>` | `CMDG` |
| `e` | `CONJ` | | `<=` | `CMEG` |
| `ou` | `DISJ` | | `>=` | `CMAG` |

### Exemplo completo: `v08_multiplicacao.txt`

| Código Portugol | Código MEPA gerado |
|---|---|
| (início do programa, `var x, y, z`) | `INPP` · `AMEM 3` |
| (início do corpo) | `L1: NADA` |
| `leia(x, y);` | `LEIT` · `ARMZ 0,0` · `LEIT` · `ARMZ 0,1` |
| `z := 0;` | `CRCT 0` · `ARMZ 0,2` |
| `enquanto y > 0 faca` | `L2: NADA` · `CRVL 0,1` · `CRCT 0` · `CMMA` · `DSVF L3` |
| `z := z + x;` | `CRVL 0,2` · `CRVL 0,0` · `SOMA` · `ARMZ 0,2` |
| `y := y - 1` | `CRVL 0,1` · `CRCT 1` · `SUBT` · `ARMZ 0,1` |
| `fim;` (do laço) | `DSVS L2` · `L3: NADA` |
| `escreva(z)` | `CRVL 0,2` · `IMPR` |
| `fim.` | `DMEM 3` · `PARA` |

A animação executa exatamente esse código, instrução por instrução, para `x = 4` e `y = 3` (resultado `12`). Observe a pilha `M[]`, o ponteiro `s` e a instrução destacada:

![Execução do código gerado na pilha MEPA](docs/img/execucao-mepa.svg)

## 8. Procedimentos e funções

### Convenções adotadas

Seguem a Aula 8 (funções) e a Aula 7 (procedimentos):

| Item | Convenção |
|---|---|
| Variáveis globais | nível `0`, endereços a partir de 0 |
| Variáveis locais | nível `1`, endereços a partir de 0 **em cada rotina** |
| i-ésimo de **n** parâmetros | `1, -(n+3-i)`, ou seja, de `-(n+2)` até `-3` |
| Valor de retorno da função | `1, -(n+3)` (é o "parâmetro zero") |
| Retorno da função | atribuir ao nome da função: `f := ...` gera `ARMZ 1,-(n+3)` |
| Entrada da rotina | `Lk: NADA` · `ENPR` |
| Saída da rotina | `RTPR n` |

Como a gramática **não permite rotinas aninhadas**, dois níveis (0 e 1) são suficientes.

Os parâmetros recebem endereços provisórios enquanto a lista é lida, e são **corrigidos** quando o total `n` é conhecido (o deslocamento de cada um depende de `n`).

Uma variável interna (`rotina_atual`) garante que o nome de uma função só pode receber atribuição **dentro da própria função**.

### Fluxo de uma chamada de função

Exemplo didático: `r := dobro(3)`, com `funcao inteiro dobro(x : inteiro)` e uma variável global `r`. O esquema é o da seção 7; o código exato de cada programa aparece ao rodar o compilador. Acompanhe `s` e `D[1]` na animação:

![Chamada de função na pilha](docs/img/chamada-funcao.svg)

Passo a passo:

1. `AMEM 1` reserva a célula do **resultado** (`M[1]`), abaixo dos parâmetros.
2. `CRCT 3` empilha o **argumento** (`M[2]`).
3. `CHPR L2` guarda o **endereço de retorno** (`M[3]`) e salta para a função.
4. `ENPR` guarda o `D[1]` antigo (`M[4]`) e faz `D[1] = 5`. A partir daqui `1,-3` é o parâmetro (`M[2]`) e `1,-4` é o resultado (`M[1]`).
5. O corpo calcula `x * 2` e `ARMZ 1,-4` grava `6` no resultado.
6. `RTPR 1` restaura `D[1]`, volta ao chamador e desempilha o retorno e o `D[1]` antigo.
7. `DMEM 1` remove o parâmetro (veja a seção 10). O resultado fica **no topo da pilha**.
8. `ARMZ 0,0` guarda o resultado em `r`.

Procedimentos são iguais, só que sem a célula de resultado (`AMEM 1`).

## 9. Decisões de projeto

**Tabela de símbolos**

- Novos símbolos entram no início da lista encadeada; assim a variável local de mesmo nome sombreia a global.
- A checagem de "já declarado" considera nome **e** escopo.
- Ao terminar uma rotina, os símbolos locais são removidos da tabela.

**Rótulos**

- Um único contador gera todos os rótulos (`L1`, `L2`, ...), evitando colisões entre o desvio sobre as rotinas, as entradas das rotinas, os `se` e os `enquanto`.
- O código das rotinas fica entre um `DSVS` e o rótulo do programa principal, para que a execução não entre nas rotinas sem chamada.
- O rótulo de entrada de cada rotina é guardado na tabela de símbolos e usado no `CHPR` das chamadas.

**Endereços e níveis**

- Globais: nível 0. Locais: nível 1. Endereços recomeçam em 0 em cada escopo.
- Parâmetros: ver [seção 8](#8-procedimentos-e-funções).

## 10. Comportamentos do interpretador MEPA e como foram tratados

Durante os testes no interpretador da disciplina, identificamos:

| | Comportamento | Como o compilador trata |
|---|---|---|
| a | Só aceita `ENPR` sem argumento, `RTPR n` e `CHPR Lk`. Formas como `ENPR 1`, `RTPR 1,n` ou `CHPR Lk,0` geram erro de sintaxe. | Usa exatamente o formato aceito (como na Aula 7). |
| b | **`RTPR n` não remove os parâmetros** da pilha: com valores diferentes de `n` o resultado foi sempre o mesmo; só desempilha o endereço de retorno e o `D[1]`. Numa função isso deixava os parâmetros acima do valor de retorno. | Gera `DMEM n` logo após cada `CHPR` de rotina com `n > 0` parâmetros. Se o interpretador for corrigido para remover os parâmetros no `RTPR`, basta retirar esse `DMEM`. |
| c | Programa **sem nenhum rótulo** não é executado: o interpretador termina sem executar nada e sem mensagem de erro. | Sempre gera um rótulo (`Lk: NADA`) antes do corpo principal, mesmo sem rotinas. |
| d | Não há instrução de resto da divisão. | O operador `mod` gera `MODI`, mas não executa (ver limitações). |

## 11. Testes

Cada programa de teste traz, em um comentário `{- ... -}` no topo, o resultado esperado. Os de nome `vNN` são programas válidos; os `eNN` devem ser rejeitados.

### Programas válidos

| Arquivo | O que testa | Entrada | Saída esperada |
|---|---|---|---|
| `v01_soma.txt` | leitura, atribuição, soma | `4 7` / `0 0` | `11` / `0` |
| `v02_expressoes.txt` | precedência e parênteses | (nenhuma) | `8`, `11`, `3` |
| `v03_if_aninhado.txt` | `se/senao` aninhado (sinal do número) | `5` / `0` / `-3` | `1` / `0` / `-1` |
| `v04_fatorial.txt` | `enquanto` com bloco; maiúsculas e minúsculas | `5` / `6` / `1` / `0` | `120` / `720` / `1` / `1` |
| `v05_fibonacci.txt` | 5 variáveis (igual ao exemplo da aula) | `3` / `7` / `1` / `0` | `3 2` / `7 13` / `1 1` / `0 0` |
| `v06_while_aninhado.txt` | `enquanto` dentro de `enquanto` | (nenhuma) | `6` |
| `v07_if_em_while.txt` | `se` sem `senao` dentro de `enquanto` (soma dos pares até n) | `10` / `7` / `1` | `30` / `12` / `0` |
| `v08_multiplicacao.txt` | multiplicação por somas sucessivas | `4 3` / `5 0` / `0 7` | `12` / `0` / `0` |

### Programas com erro

| Arquivo | Erro provocado | Esperado |
|---|---|---|
| `e01_erro_lexico.txt` | caractere inválido `@` | erro léxico na linha 8 |
| `e02_erro_sintatico.txt` | falta `entao` no `se` | erro sintático na linha 8 (esperado `ENTAO`) |
| `e03_erro_nao_declarada.txt` | `z` usada sem declaração | erro semântico na linha 8 |
| `e04_erro_redeclarada.txt` | `a` e `A` declaradas (mesmo nome) | erro semântico na linha 6 |
| `e05_erro_comentario.txt` | comentário `{-` nunca fechado | erro léxico, iniciado na linha 8 |

Além desses, o código gerado foi testado no interpretador com procedimentos com parâmetros e variáveis locais, fatorial recursivo, Fibonacci com dupla recursão, chamadas aninhadas (por exemplo, `soma(dobro(3), dez) * 2`) e o exemplo `procedimento2` da Aula 7.

### Como rodar um teste

```bash
./compilador v08_multiplicacao.txt > saida.mepa
./mepa -r -f saida.mepa        # digite as entradas quando aparecer (entrada):
```

Para os programas com erro, rode apenas `./compilador eNN_*.txt` e confira a mensagem (não execute o `.mepa`).

## 12. Verificação de memória (valgrind)

```bash
valgrind --leak-check=full --show-leak-kinds=all --track-origins=yes ./compilador v08_multiplicacao.txt
```

| Cenário | Resultado |
|---|---|
| Programa válido (`v08`) | `in use at exit: 0 bytes`, 6 allocs / 6 frees, **0 erros** |
| Programa com erro (`e02`) | **0 erros**; sem vazamento (`definitely/indirectly/possibly lost: 0`); restam 472 bytes *still reachable*, alocados pelo `fopen` em `main` (provavelmente o arquivo de entrada ainda aberto quando o compilador encerra por causa do erro; o sistema operacional libera ao sair) |

![Demo: valgrind](docs/img/demo-valgrind.svg)

## 13. Limitações conhecidas

- **Operador `mod`:** é reconhecido pelo analisador e gera `MODI`, mas o interpretador da disciplina não tem instrução de resto, então programas que usam `mod` não executam corretamente.
- **Parâmetros `var`:** são aceitos sintaticamente, mas tratados como passagem **por valor** (não geramos `CREN`/`CRVI`/`ARMI`).
- **Erro após código parcial:** quando ocorre um erro, o código MEPA gerado até aquele ponto já foi impresso antes da mensagem.
- **Identificadores:** truncados em 15 caracteres (limite da struct do átomo e da tabela).
- **Parâmetro com o nome da função:** se um parâmetro tiver exatamente o mesmo nome da função a que pertence, o endereço de retorno da função não é atualizado (a busca encontra o parâmetro primeiro).

### Possível extensão: passagem por referência

Para suportar `var`, o chamador empilharia o **endereço** da variável e a rotina acessaria o valor por indireção:

| Instrução | Efeito | Uso |
|---|---|---|
| `CREN m,n` | `s++; M[s] ← D[m]+n` | empilha o endereço de uma variável (no chamador) |
| `CRVI m,n` | `s++; M[s] ← M[M[D[m]+n]]` | lê o valor apontado por um parâmetro `var` |
| `ARMI m,n` | `M[M[D[m]+n]] ← M[s]; s--` | grava no endereço apontado por um parâmetro `var` |

Regra de escolha: parâmetro `var` lido → `CRVI`; gravado → `ARMI`; variável comum passada a um `var` → `CREN`; parâmetro `var` repassado a outro `var` → `CRVL` (copia o endereço).

## 14. Organização dos arquivos

```text
.
├── compilador.c      # main: abre o arquivo, inicia a análise, imprime e libera a tabela
├── lexico.c          # analisador léxico (obter_atomo)
├── sintatico.c       # ASDR + verificações semânticas + geração de código MEPA
├── semantico.c       # tabela de símbolos (TNo, TTabelaSimbolos): busca, inserção,
│                     # ajuste de endereços, remoção de locais, impressão, liberação
├── hash_mack.o       # função hashMack fornecida pelo professor
├── mepa              # interpretador MEPA da disciplina
├── v01_soma.txt … v08_multiplicacao.txt        # testes válidos
├── e01_erro_lexico.txt … e05_erro_comentario.txt  # testes com erro
└── docs/
    ├── img/          # animações SVG usadas neste README
    └── animacoes_src/# scripts que geram as animações
```

## 15. Como as animações foram feitas

As animações são SVGs com animação SMIL, geradas por scripts Python sem dependências externas:

```bash
python3 docs/animacoes_src/build.py     # regenera todos os SVGs em docs/img/
```

- `terminais.py`: demos de terminal com as saídas reais (compilador, interpretador, valgrind).
- `explicacoes.py`: pipeline, tabela de símbolos, geração de código na ASDR e execução na pilha. A execução usa um pequeno simulador MEPA que segue o comportamento do interpretador da disciplina (inclusive o `RTPR n` que não remove os parâmetros).
- `lib.py`: biblioteca mínima (elementos visíveis por intervalos de tempo).

## 16. Autores e contatos

**Disciplina:** Compiladores, Trabalho 2: analisador semântico e geração de código MEPA.
**Docente:** Fabio Lubacheski

| Integrante | RA |
|---|---|
| Matheus Leonardo Cardoso Kroeff | 10426434 |
| Naoto Ushizaki | 10437445 |

Fique à vontade para entrar em contato com os membros da equipe para dúvidas, sugestões ou colaborações no projeto:

* **Matheus Leonardo Cardoso Kroeff**
  * 📧 E-mail: 10426434@mackenzista.com.br
  * 💼 [LinkedIn](https://www.linkedin.com/in/matheus-leonardo-cardoso-kroeff-23838535b/)
  * 🐙 [GitHub](https://github.com/Matheus-Kroeff)

* **Naoto Ushizaki**
  * 📧 E-mail: 10437445@mackenzista.com.br
  * 💼 [LinkedIn](https://www.linkedin.com/in/naoto-ushizaki-30b94a172/)
  * 🐙 [GitHub](https://github.com/mackcoder)
