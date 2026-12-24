<!-- Gerado por docs/generate.py. Edite aquele arquivo, não este. -->

# Erros e cores do código

- [Como um erro é mostrado](#como-um-erro-é-mostrado)
- [Erros de montagem](#erros-de-montagem)
- [Erros em contas e perguntas](#erros-em-contas-e-perguntas)
- [Erros durante a execução](#erros-durante-a-execução)
- [Problemas com a foto](#problemas-com-a-foto)
- [Cores do código](#cores-do-código)

## Como um erro é mostrado

Cada erro é uma pequena explicação para o aluno, em até quatro partes:

1. **título**: o que aconteceu;
2. **Por que isso acontece**: a ideia por trás da regra;
3. **Como consertar**: que peça colocar, trocar ou tirar;
4. **Um exemplo que funciona**: um algoritmo certo, quando ajuda.

Quando o erro é de uma linha específica, ela fica marcada em vermelho no
pseudocódigo e no Python, conforme a aba aberta; abaixo, essa linha aparece com
`◀`. Nos erros de montagem só há o pseudocódigo, porque o Python depende de os
blocos estarem completos. O programa mostra um erro por
vez: depois de consertar o primeiro, uma nova foto pode revelar outro.

### Onde mudar

Os textos ficam em `core/errors.py`, no dicionário `ERROS`, e podem ser
reescritos para a idade da turma. Trechos entre chaves, como `{bloco}`, são
trocados pelo nome da peça e precisam ser mantidos. Depois de mudar um texto:

```powershell
uv run docs/generate.py
uv run tests/core_multiple.py
uv run python -m unittest discover tests
```

O primeiro comando atualiza este documento, o segundo, os resultados esperados
das fotos, e o terceiro confere tudo, inclusive se os exemplos funcionam.

### Na API

| Campo | Conteúdo |
| --- | --- |
| `error` | título, ou `null` quando não há erro |
| `help.why` | por que isso acontece |
| `help.fix` | como consertar |
| `help.example` | pseudocódigo do exemplo, ou vazio |
| `help.line` | linha marcada no pseudocódigo, contando de 1, ou `null` |
| `help.python_line` | a mesma linha no Python, ou `null` se não houver |

O código de cada erro, como `falta_fim`, só é usado dentro do programa.

## Erros de montagem

### Faltou o bloco "INÍCIO"

Código: `falta_inicio`

Algoritmo com o erro:

```text
DIGA 9
FIM
```

**Por que isso acontece:** O computador precisa saber por onde começar. Ele procura o "INÍCIO" e segue as peças a partir dali, uma por uma.

**Como consertar:** Coloque o bloco vermelho "INÍCIO" em cima da primeira peça. Se ele já está lá, confira se apareceu inteiro na foto.

Um exemplo que funciona:

```text
INÍCIO
  DIGA 9
FIM
```

### Faltou o bloco "FIM"

Código: `falta_fim`

Algoritmo com o erro:

```text
INÍCIO
  DIGA 9
```

**Por que isso acontece:** Todo algoritmo tem começo e final. O computador segue as peças uma por uma e só sabe que acabou quando encontra o "FIM".

**Como consertar:** Coloque o bloco vermelho "FIM" embaixo da última peça. Se ele já está lá, confira se apareceu inteiro na foto.

Um exemplo que funciona:

```text
INÍCIO
  DIGA 9
FIM
```

### Faltou o bloco "FIM REPITA"

Código: `falta_fechador`

Algoritmo com o erro:

```text
INÍCIO
  REPITA 3 VEZES  ◀
    DIGA 9
FIM
```

**Por que isso acontece:** O "REPITA" abre um grupo de peças. O "FIM REPITA" mostra onde esse grupo termina. Sem ele, o computador não sabe quais peças estão dentro e quais estão fora.

**Como consertar:** Coloque o "FIM REPITA" depois da última peça que faz parte do "REPITA".

Um exemplo que funciona:

```text
INÍCIO
  REPITA 3 VEZES
    DIGA 9
  FIM REPITA
FIM
```

### O "REPITA" foi fechado com o bloco errado

Código: `fechador_trocado`

> Se o fechador encontrado pertence a um bloco de fora, o erro é `falta_fechador`: quem falta é o fechador do bloco de dentro.

Algoritmo com o erro:

```text
INÍCIO
  REPITA 3 VEZES
    DIGA 9
  FIM ENQUANTO  ◀
FIM
```

**Por que isso acontece:** Cada bloco que abre tem o seu próprio bloco que fecha, como uma tampa que só serve no seu pote. O "FIM ENQUANTO" não fecha o "REPITA".

**Como consertar:** Troque "FIM ENQUANTO" por "FIM REPITA".

Um exemplo que funciona:

```text
INÍCIO
  REPITA 3 VEZES
    DIGA 9
  FIM REPITA
FIM
```

### Sobrou o bloco "FIM SE"

Código: `fechador_sobrando`

Algoritmo com o erro:

```text
INÍCIO
  DIGA 9
FIM SE  ◀
FIM
```

**Por que isso acontece:** O "FIM SE" só serve para fechar um "SE", e não há nenhum "SE" aberto antes dele.

**Como consertar:** Tire o "FIM SE" ou coloque o "SE" que estava faltando.

Um exemplo que funciona:

```text
INÍCIO
  FAÇA VALOR VALER 7
  SE VALOR > 5
    DIGA VALOR
  FIM SE
FIM
```

### O "SENÃO" está fora de um "SE"

Código: `senao_sem_se`

> Acontece também quando o `SENÃO` vem depois do `FIM SE`. Só é ignorado o `SENÃO` encostado no fim de outra linha, que é uma peça solta na mesa.

Algoritmo com o erro:

```text
INÍCIO
  REPITA 3 VEZES
    DIGA 9
  SENÃO  ◀
  FIM REPITA
FIM
```

**Por que isso acontece:** O "SENÃO" diz o que fazer quando a pergunta do "SE" tem resposta FALSO. Sem um "SE" aberto, não há pergunta.

**Como consertar:** Coloque o "SENÃO" entre o "SE" e o "FIM SE", ou tire essa peça.

Um exemplo que funciona:

```text
INÍCIO
  FAÇA VALOR VALER 4
  SE VALOR > 5
    DIGA 1
  SENÃO
    DIGA 0
  FIM SE
FIM
```

### O "SENÃO" veio depois de um "SENÃO"

Código: `depois_do_senao`

Algoritmo com o erro:

```text
INÍCIO
  SE 3 > 5
    DIGA 1
  SENÃO
    DIGA 2
  SENÃO  ◀
    DIGA 3
  FIM SE
FIM
```

**Por que isso acontece:** O "SENÃO" é a última opção: ele cuida de todos os casos que sobraram. Por isso nenhuma outra opção pode vir depois dele.

**Como consertar:** Deixe só um "SENÃO" em cada "SE", logo antes do "FIM SE". Os "SENÃO SE" ficam antes dele.

Um exemplo que funciona:

```text
INÍCIO
  FAÇA VALOR VALER 7
  SE VALOR > 9
    DIGA 1
  SENÃO SE VALOR > 5
    DIGA 2
  SENÃO
    DIGA 3
  FIM SE
FIM
```

### Faltou a variável no bloco "FAÇA"

Código: `falta_variavel`

Algoritmo com o erro:

```text
INÍCIO
  FAÇA ___ VALER 7  ◀
FIM
```

**Por que isso acontece:** A variável é como uma caixa com nome. O computador precisa saber em qual caixa guardar o valor.

**Como consertar:** Encaixe uma peça rosa, como "VALOR", no espaço entre "FAÇA" e "VALER".

Um exemplo que funciona:

```text
INÍCIO
  FAÇA VALOR VALER 7
  DIGA VALOR
FIM
```

### O "FAÇA" não pode guardar um valor em "3"

Código: `variavel_errada`

Algoritmo com o erro:

```text
INÍCIO
  FAÇA 3 VALER 7  ◀
FIM
```

**Por que isso acontece:** O espaço entre "FAÇA" e "VALER" é só para o nome da caixa onde o valor vai ficar, e esse nome é sempre uma única peça rosa.

**Como consertar:** Deixe só uma peça rosa, como "VALOR", entre "FAÇA" e "VALER". Confira também se não há outra peça encostada nessa linha.

Um exemplo que funciona:

```text
INÍCIO
  FAÇA VALOR VALER 7
  DIGA VALOR
FIM
```

### Não entendi a linha "VALOR 7"

Código: `bloco_desconhecido`

> Costuma ser um comando cujo quadradinho não foi lido. Peças soltas na mesa, como um número sozinho, não têm essa forma e são ignoradas.

Algoritmo com o erro:

```text
INÍCIO
  VALOR 7  ◀
  DIGA VALOR
FIM
```

**Por que isso acontece:** Cada linha precisa começar com um comando, que diz ao computador o que fazer.

**Como consertar:** Comece a linha com um comando, como "DIGA" ou "FAÇA". Se ele já está lá, confira se todos os quadradinhos pretos e brancos da linha apareceram inteiros na foto.

Um exemplo que funciona:

```text
INÍCIO
  DIGA 9
FIM
```

## Erros em contas e perguntas

### Ficou um espaço vazio no bloco "DIGA"

Código: `espaco_vazio`

Algoritmo com o erro:

```text
INÍCIO
  DIGA  ◀
FIM
```

**Por que isso acontece:** O "DIGA" precisa de um valor para funcionar: um número, uma variável ou uma conta.

**Como consertar:** Encaixe a peça que falta no espaço vazio. Se ela já está lá, confira se o quadradinho preto e branco dela apareceu inteiro na foto.

Um exemplo que funciona:

```text
INÍCIO
  DIGA 9
FIM
```

### Falta um valor depois do sinal "+"

Código: `conta_incompleta`

Algoritmo com o erro:

```text
INÍCIO
  DIGA 3 +  ◀
FIM
```

**Por que isso acontece:** Um sinal sempre trabalha com dois valores, um de cada lado, como em 3 + 2.

**Como consertar:** Encaixe um número ou uma variável depois do "+".

Um exemplo que funciona:

```text
INÍCIO
  DIGA 3 + 2
FIM
```

### Falta um sinal entre "3" e "2"

Código: `falta_sinal`

Algoritmo com o erro:

```text
INÍCIO
  DIGA 3 2  ◀
FIM
```

**Por que isso acontece:** Há dois valores lado a lado, e o computador não sabe o que fazer com eles: somar, comparar, dividir?

**Como consertar:** Coloque um sinal roxo entre "3" e "2", ou tire um dos dois.

Um exemplo que funciona:

```text
INÍCIO
  DIGA 3 + 2
FIM
```

### Sobrou o bloco "DIGA" no meio da linha

Código: `bloco_sobrando`

Algoritmo com o erro:

```text
INÍCIO
  DIGA 3 DIGA 2  ◀
FIM
```

**Por que isso acontece:** Dentro de uma conta só podem entrar números, variáveis e sinais.

**Como consertar:** Tire o "DIGA" dessa linha. Se ele faz parte do algoritmo, coloque-o na linha de baixo.

Um exemplo que funciona:

```text
INÍCIO
  FAÇA VALOR VALER 7
  DIGA VALOR
FIM
```

## Erros durante a execução

### A variável "VALOR" ainda está vazia

Código: `variavel_sem_valor`

Algoritmo com o erro:

```text
INÍCIO
  DIGA VALOR  ◀
  FAÇA VALOR VALER 7
FIM
```

**Por que isso acontece:** O computador lê as peças de cima para baixo. Quando chegou nesta linha, ninguém tinha guardado um valor em "VALOR".

**Como consertar:** Antes desta linha, coloque um "FAÇA VALOR VALER" com o valor que você quer guardar.

Um exemplo que funciona:

```text
INÍCIO
  FAÇA VALOR VALER 7
  DIGA VALOR
FIM
```

### Não dá para dividir por zero

Código: `divisao_por_zero`

Algoritmo com o erro:

```text
INÍCIO
  DIGA 8 / 0  ◀
FIM
```

**Por que isso acontece:** Dividir é repartir em partes iguais. Se você tem 8 balas e nenhum amigo para receber, não há como repartir.

**Como consertar:** Troque o valor que está depois do "/" por um diferente de zero. Se for uma variável, veja que valor ela tem nessa hora.

Um exemplo que funciona:

```text
INÍCIO
  DIGA 8 / 2
FIM
```

### O número ficou grande demais

Código: `numero_grande`

Algoritmo com o erro:

```text
INÍCIO
  FAÇA VALOR VALER 9
  ENQUANTO VERDADEIRO
    FAÇA VALOR VALER VALOR × VALOR  ◀
  FIM ENQUANTO
FIM
```

**Por que isso acontece:** O resultado passou do limite que este programa consegue calcular. Isso costuma acontecer quando uma multiplicação se repete muitas vezes.

**Como consertar:** Diminua o número de repetições ou use números menores.

Um exemplo que funciona:

```text
INÍCIO
  FAÇA VALOR VALER 2
  REPITA 4 VEZES
    FAÇA VALOR VALER VALOR × 2
  FIM REPITA
  DIGA VALOR
FIM
```

### O "REPITA" recebeu um número quebrado

Código: `vezes_quebradas`

Algoritmo com o erro:

```text
INÍCIO
  REPITA 7 / 2 VEZES  ◀
    DIGA 9
  FIM REPITA
FIM
```

**Por que isso acontece:** Dá para repetir algo 3 ou 4 vezes, mas não 3,5 vezes. A quantidade de repetições precisa ser um número inteiro.

**Como consertar:** Use um número inteiro no "REPITA". Para dividir e ficar só com a parte inteira, use o sinal "//".

Um exemplo que funciona:

```text
INÍCIO
  REPITA 7 // 2 VEZES
    DIGA 9
  FIM REPITA
FIM
```

### O "ENQUANTO" não parou de repetir

Código: `laco_infinito`

> É o único erro que também mostra a saída: as primeiras 8 linhas, para o aluno ver o que se repetia.

Algoritmo com o erro:

```text
INÍCIO
  FAÇA VALOR VALER 1
  ENQUANTO VALOR <= 3  ◀
    DIGA VALOR
  FIM ENQUANTO
FIM
```

**Por que isso acontece:** O "ENQUANTO" repete até a resposta da sua pergunta virar FALSO. Aqui ela continuou VERDADEIRO, e o algoritmo ficaria rodando para sempre. Isso se chama laço infinito.

**Como consertar:** Dentro do "ENQUANTO", mude o valor da variável que está na pergunta, para que uma hora a resposta vire FALSO.

Um exemplo que funciona:

```text
INÍCIO
  FAÇA VALOR VALER 1
  ENQUANTO VALOR <= 3
    DIGA VALOR
    FAÇA VALOR VALER VALOR + 1
  FIM ENQUANTO
FIM
```

### O algoritmo tem repetições demais

Código: `voltas_demais`

Algoritmo com o erro:

```text
INÍCIO
  REPITA 20 × 20 VEZES
    REPITA 20 × 20 VEZES  ◀
      REPITA 20 × 20 VEZES
        DIGA 9
      FIM REPITA
    FIM REPITA
  FIM REPITA
FIM
```

**Por que isso acontece:** Quando um "REPITA" fica dentro de outro, as vezes se multiplicam. Aqui a conta ficou tão grande que o programa parou antes do final.

**Como consertar:** Diminua os números dos blocos "REPITA".

Um exemplo que funciona:

```text
INÍCIO
  REPITA 2 VEZES
    REPITA 3 VEZES
      DIGA 9
    FIM REPITA
  FIM REPITA
FIM
```

### Há blocos demais um dentro do outro

Código: `blocos_demais_dentro`

> Proteção interna: um kit não tem peças suficientes para chegar a este limite.

**Por que isso acontece:** O programa tem um limite de grupos que consegue abrir ao mesmo tempo.

**Como consertar:** Feche alguns grupos antes de abrir outros.

### O algoritmo rodou, mas não mostrou nada

Código: `nada_mostrado`

Algoritmo com o erro:

```text
INÍCIO
  FAÇA VALOR VALER 7
FIM
```

**Por que isso acontece:** O computador faz as contas em silêncio. Só aparece na tela o que você manda mostrar com o bloco "DIGA".

**Como consertar:** Coloque um "DIGA" com o valor que você quer ver. Se já existe um, veja se ele apareceu na foto e se não ficou dentro de um "SE" com resposta FALSO ou de um "ENQUANTO" ou "REPITA" que não repetiu.

Um exemplo que funciona:

```text
INÍCIO
  FAÇA VALOR VALER 7
  DIGA VALOR
FIM
```

## Problemas com a foto

### Nenhum bloco foi encontrado na foto

Código: `nenhum_bloco`

**Por que isso acontece:** O programa reconhece cada peça pelo quadradinho preto e branco. Se ele estiver escuro, borrado, cortado ou coberto, a peça não é vista.

**Como consertar:** Tire outra foto com mais luz, de cima, com o algoritmo inteiro aparecendo.

### Encontrei peças, mas elas não formam um algoritmo

Código: `sem_algoritmo`

**Por que isso acontece:** Números, variáveis e sinais sozinhos não dizem o que fazer. Quem dá as ordens são os comandos, como "DIGA" e "FAÇA".

**Como consertar:** Monte as peças entre o "INÍCIO" e o "FIM", com pelo menos um comando, e confira se tudo aparece na foto.

Um exemplo que funciona:

```text
INÍCIO
  DIGA 9
FIM
```

### As peças da foto são de um kit antigo

Código: `kit_antigo`

**Por que isso acontece:** Os quadradinhos das peças mudaram, e o programa só reconhece os novos.

**Como consertar:** Peça ao professor ou à professora o kit atual, impresso do arquivo blocks/blocks.pdf.

### Não consegui abrir essa imagem

Código: `imagem_invalida`

**Por que isso acontece:** O arquivo pode estar incompleto ou não ser uma foto.

**Como consertar:** Escolha outra foto ou tire uma nova.

### Não consegui analisar a foto

Código: `foto_nao_analisada`

**Por que isso acontece:** Algo nessa imagem atrapalhou a leitura das peças.

**Como consertar:** Tire outra foto com mais luz, de cima, com o algoritmo inteiro aparecendo.

## Cores do código

O pseudocódigo, o Python e os exemplos das explicações usam as cores das peças
do kit. Como o comando em Python tem a cor da peça equivalente, o aluno consegue
ligar um ao outro: `DIGA` e `print` são amarelos.

| Cor | Na peça | Na tela | Pseudocódigo | Python |
| --- | --- | --- | --- | --- |
| vermelho | `#ff3b30` | `#ff8f86` | `INÍCIO`, `FIM` | não aparece |
| verde | `#16c253` | `#4fe08a` | `FAÇA`, `VALER` | `=` |
| amarelo | `#ffc800` | `#ffd43d` | `DIGA` | `print` |
| azul | `#1a73ff` | `#86b6ff` | `SE`, `SENÃO SE`, `SENÃO`, `FIM SE` | `if`, `elif`, `else` |
| ciano | `#00c2d1` | `#45dcea` | `REPITA`, `VEZES`, `ENQUANTO`, `FIM REPITA`, `FIM ENQUANTO` | `for`, `_`, `in`, `range`, `int`, `while` |
| laranja | `#ff8a00` | `#ffab4d` | números, `VERDADEIRO`, `FALSO` | números, `True`, `False` |
| rosa | `#ff4fa3` | `#ff94c9` | variáveis, como `VALOR` | o mesmo nome, em minúsculas |
| roxo | `#a03dff` | `#cda3ff` | `+` `-` `×` `/` `//` `%`, `=` `!=` `<` `>` `<=` `>=` | `+` `-` `*` `/` `//` `%`, `==` `!=` `<` `>` `<=` `>=` |

As cores da tela são versões mais claras das impressas, para dar boa leitura no
fundo escuro. O que não tem peça, como `(`, `)`, `:` e `pass`, fica na cor normal
do texto, assim como `___`, que indica um espaço vazio no `FAÇA`.

O sinal `=` muda de cor conforme a aba, porque muda de sentido:

- no pseudocódigo, `=` compara dois valores e é roxo, como os outros sinais;
- em Python, `=` guarda um valor e é verde, como o `FAÇA`; a comparação é `==`,
  em roxo.

A cor nunca é a única pista: as palavras continuam escritas, e a linha com erro
também é anunciada para leitores de tela.

### Onde mudar

| Arquivo | O que define |
| --- | --- |
| `frontend/src/highlight.js` | o grupo de cada palavra |
| `frontend/src/index.css` | as cores na tela, nas classes `.token-...` |
| `blocks/pdf.py` | as cores impressas, em `CORES` |

Não é usada nenhuma biblioteca de cores de código: o vocabulário dos blocos é
pequeno, e as prontas não conhecem o pseudocódigo do kit. Depois de mudar as
cores, execute `npm run build` na pasta `frontend/` e gere este documento de
novo.
