<div align="center">

# Algoritmo Físico

![React](https://img.shields.io/badge/react-%2320232a.svg?style=for-the-badge&logo=react&logoColor=%2361DAFB)
![JavaScript](https://img.shields.io/badge/javascript-%23323330.svg?style=for-the-badge&logo=javascript&logoColor=%23F7DF1E)
![Python](https://img.shields.io/badge/python-%233670A0.svg?style=for-the-badge&logo=python&logoColor=ffdd54)

</div>

O **Algoritmo Físico** reconhece algoritmos montados com blocos físicos
identificados por marcadores ArUco. A imagem é analisada, os blocos são
reconstruídos como pseudocódigo, o algoritmo é convertido para Python e sua
saída é exibida ao usuário.

O repositório contém duas superfícies de uso:

- uma API HTTP em FastAPI;
- um site em React com Vite.

## Funcionalidades

- Detecção de marcadores ArUco em imagens JPG, JPEG, PNG, BMP, WEBP e JPEG XL (JXL).
- Correção da orientação da foto e agrupamento proporcional dos blocos em
  linhas.
- Reconstrução e indentação do pseudocódigo.
- Conversão do pseudocódigo reconhecido para Python.
- Interpretação do algoritmo com limite de passos e limite de saída.
- Erros explicados para o aluno: o que aconteceu, por que, como consertar e um
  exemplo certo, com a linha do problema marcada.
- Upload de imagem pelo navegador, preview, visualização ampliada e cópia dos
  resultados.
- Execução linha a linha, com a explicação de cada passo e o valor das variáveis.
- Materiais PDF para impressão dos blocos e exercícios de lógica.

## Estrutura atual

A árvore foi revisada com `uv run pyletree -g`. O diretório `.git` e os
artefatos gerados (`node_modules` e caches locais) não são
fontes do aplicativo e, por isso, estão omitidos da representação abaixo.

```text
algoritmo-fisico/
├── .editorconfig
├── .gitignore
├── .python-version
├── LICENSE
├── README.md
├── pyproject.toml
├── uv.lock
├── main.py                        # API FastAPI e endpoint POST /
├── schemas.py                     # Formatos de resposta da API
├── blocks/
│   ├── blocks.json                # Mapeamento dos IDs ArUco
│   ├── blocks.pdf                 # Blocos físicos para impressão
│   ├── problems.pdf               # 30 problemas de lógica para os alunos
│   ├── gabarito.pdf               # Gabarito do professor
│   ├── generator.py               # Geração dos marcadores
│   ├── pdf.py                     # Desenho do blocks.pdf
│   ├── problems.py                # Problemas, soluções e seus PDFs
│   ├── assembly.py                # Montagem de um algoritmo com as peças
│   ├── fonts/                     # Fonte dos enunciados (Lexend)
│   └── arucos/                    # Imagens dos marcadores, em JPEG XL
├── core/
│   ├── __init__.py                # Torna core/ um pacote Python
│   ├── converter.py               # Limpeza e conversão para Python
│   ├── errors.py                  # Explicações de erro mostradas aos alunos
│   ├── interpreter.py             # Interpretador seguro do pseudocódigo
│   ├── labels.py                  # Texto impresso em cada bloco
│   ├── pipeline.py                # Entrada única do processamento
│   ├── images.py                  # Abertura das imagens, inclusive JXL
│   └── reader.py                  # Leitura e ordenação dos ArUco
├── docs/
│   ├── erros-e-cores.md           # Documentação dos erros e das cores
│   └── generate.py                # Geração do documento acima
├── frontend/
│   ├── .gitignore
│   ├── biome.json                 # Configuração do Biome
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.js
│   ├── public/
│   │   ├── favicon.svg
│   │   ├── JetBrainsMonoNL-Bold.ttf
│   │   └── Lexend-*.woff2
│   └── src/
│       ├── App.jsx                # Interface web e integração com a API
│       ├── api.js                 # Envio da foto para a API
│       ├── clipboard.js           # Cópia de texto
│       ├── highlight.js           # Cores do código, iguais às das peças
│       ├── index.css              # Layout e tema visual
│       ├── index.jsx              # Ponto de entrada React
│       └── components/            # Componentes React
│           ├── ActionButton.jsx
│           ├── Backdrop.jsx
│           ├── CodeLines.jsx
│           ├── CodePanel.jsx
│           ├── ErrorPanel.jsx
│           ├── GlassToggle.jsx
│           ├── Stepper.jsx
│           └── ZoomDialog.jsx
├── site/                          # Site já compilado, servido pelo main.py
├── pics/                          # Imagens de teste do kit atual
│   └── old/                       # Fotos do kit antigo
└── tests/
    ├── api.py                     # Testes da API
    ├── api_multiple.py            # Testes da API com várias imagens
    ├── core.py                    # Testes do núcleo
    ├── core_multiple.py           # Testes do núcleo com várias imagens
    ├── photos.py                  # Geração das imagens de pics/
    ├── blocks_kit_antigo.json     # IDs usados nas fotos de pics/old/
    ├── test_api.py                # Teste de integração da API com o site
    ├── test_blocks.py             # Testes automáticos do kit de blocos
    ├── test_core.py               # Testes automáticos do núcleo
    ├── test_docs.py               # Confere se erros-e-cores.md está em dia
    └── results.json               # Resultados esperados ou registrados
```

## Requisitos

- Python 3.13 ou superior (o `uv` instala o 3.14, conforme `.python-version`).
- [uv](https://docs.astral.sh/uv/) para instalar e executar o ambiente Python.
- Node.js e npm apenas para quem for alterar o frontend.

As dependências Python incluem FastAPI[standard], OpenCV, NumPy, imagecodecs (para JPEG XL) e Pillow. As dependências do site incluem React, React DOM, Vite e os plugins do Biome.

## Como usar em sala

Com o [uv](https://docs.astral.sh/uv/) instalado, execute na raiz do repositório:

```powershell
uv run main.py
```

O navegador abre sozinho em `http://localhost:8000`. Na primeira vez é preciso
internet para baixar as dependências; depois, o programa funciona sem ela.

### Pelo celular

Com o celular na mesma rede Wi-Fi do computador, abra no navegador dele o
endereço que aparece no terminal (por exemplo, `http://192.168.0.10:8000`). O
botão **Tirar foto** abre a câmera direto. Se a página não abrir, verifique se
o firewall do computador libera o Python em redes privadas; algumas redes de
escola também impedem que os aparelhos se enxerguem.

### Linha a linha

Depois de ler a foto, o botão **Rodar linha a linha** executa o algoritmo aos
poucos. A cada **Avançar**, o site marca a linha executada, explica o que
aconteceu, mostra o valor de cada variável e acrescenta a saída. **Voltar**
desfaz o último passo, e a tecla Enter também avança. Funciona com o
pseudocódigo e com o Python.

O botão aparece quando os blocos estão bem montados, inclusive se o erro só surge
durante a execução, como numa divisão por zero. Se faltar ou sobrar um bloco de
fechamento, por exemplo, é preciso consertar a montagem antes. São guardados até
300 passos (`LIMITE_PASSOS_GUARDADOS`, em `core/interpreter.py`).

## API

O endpoint de processamento é:

```text
POST /
Content-Type: multipart/form-data
Campo: file
```

Formatos aceitos: JPG, JPEG, PNG, BMP, WEBP e JXL. A resposta contém:

```json
{
  "pseudocode": "texto reconhecido",
  "python": "código Python convertido",
  "output": "saída da execução",
  "error": null,
  "help": null,
  "steps": []
}
```

Quando há um erro, `error` traz o título dele e `help`, a explicação para o
aluno: `why` (por que acontece), `fix` (como consertar), `example` (um algoritmo
certo), `line` (a linha do pseudocódigo, contando de 1, ou `null`) e
`python_line` (a mesma linha no Python, ou `null`). Já `steps` traz os passos do
linha a linha. A documentação interativa fica em `http://localhost:8000/docs`.

## Alterando o site

Só é necessário para quem for modificar o frontend. Com o `main.py` em execução,
abra outro terminal:

```powershell
cd frontend
npm install
npm run dev
```

O Vite informa a URL local, normalmente `http://localhost:5173`, e atualiza a
página a cada mudança. Ao terminar, execute `npm run build` e inclua a pasta
`site/` no commit: é ela que o `main.py` mostra aos professores.

### API em outro computador

O site repassa as fotos para a API que roda no mesmo computador, na porta 8000.
Para usar uma API em outro endereço, crie `frontend/.env` com a seguinte linha:

```env
VITE_API_URL=http://192.168.0.10:8000/
```

Comandos disponíveis no `frontend/package.json`:

```powershell
npm run dev       # servidor de desenvolvimento
npm run build     # compila o site na pasta site/
npm run preview   # servir o build localmente
npm run lint      # Biome
npm run format    # Biome
npm run check     # Biome
```

As fontes ficam em `frontend/public/`, para o site funcionar sem internet:
`JetBrains Mono` no título e nas caixas de código e `Lexend` no resto.

## Funcionamento interno

1. `main.py` valida a extensão ou o MIME type da foto enviada.
2. `core.reader` detecta os ArUco, corrige a orientação e ordena os blocos.
3. `core.converter` limpa o texto e gera o pseudocódigo indentado e o Python.
4. `core.interpreter` monta a árvore de comandos e interpreta o algoritmo sem
   executar texto arbitrário via `exec`.
5. `core.pipeline` padroniza a resposta com `pseudocode`, `python`, `output`,
   `error` e `help`.

O interpretador suporta variáveis, expressões aritméticas, comparadores,
condicionais (`se`, `senao se`, `senao`), repetições (`repita`) e laços
(`enquanto`), de acordo com os blocos definidos em `blocks/blocks.json`.

Cada bloco de fechamento tem uma função só: `fim se` fecha o `se`, `fim repita`
fecha o `repita`, `fim enquanto` fecha o `enquanto` e `fim` encerra o algoritmo.
Trocar, esquecer ou deixar sobrar um deles gera uma explicação de erro, assim
como esquecer o `inicio`.

As explicações ficam todas em `core/errors.py`, separadas do resto do código, e
podem ser reescritas para a idade da turma. Os testes executam os exemplos delas
para garantir que funcionam.

Todos os erros e as cores usadas no código estão documentados em
[docs/erros-e-cores.md](docs/erros-e-cores.md).

## Testes

```powershell
uv run python -m unittest discover tests
```

Os testes conferem a API com o site, o kit de blocos, a solução dos 30 problemas,
as regras do interpretador e se a documentação de erros e cores está em dia
(`docs/erros-e-cores.md`; para atualizá-la, rode `uv run docs/generate.py`), e comparam a leitura das fotos de `pics/` com
`tests/results.json`. Quando uma mudança no resultado for
intencional, atualize esse arquivo com `uv run tests/core_multiple.py`.

As fotos de `pics/` estão em JPEG XL sem perdas em relação aos JPEG originais,
que podem ser reconstruídos byte a byte com `imagecodecs.jpegxl_decode_jpeg`.
O navegador que não mostra `.jxl` recebe do programa uma cópia em JPEG.

As imagens de `pics/` são **sintéticas**: `uv run tests/photos.py` desenha as
peças do kit sobre uma mesa, com sombra, perspectiva e ruído. Há uma para cada
problema e outras com erros comuns. As de `pics/old/` são fotos reais, mas do kit
antigo. Fotos reais do kit atual podem ser incluídas em `pics/`; depois, rode
`uv run tests/core_multiple.py`.

## Blocos físicos

> **Kits impressos antes desta versão não funcionam mais.** Os marcadores
> passaram de 0–53 para 100–153, e o site avisa quando a foto só tem peças
> antigas. Imprima o `blocks.pdf` atual e não misture os dois kits.

`blocks/blocks.json` relaciona cada ID do marcador com uma palavra do
pseudocódigo. `blocks/arucos/` contém as imagens dos marcadores. Para gerar ou
atualizar os marcadores:

```powershell
uv run python blocks/generator.py
```

`blocks/blocks.pdf` contém um kit de blocos em 6 folhas. Imprima em A4, deitado,
no tamanho real (100%), de preferência em papel grosso ou plastificado. As
menores peças medem 36 × 20 mm; para um kit ainda maior, imprima em A3 com
141%. As cores, os textos e a quantidade de cada peça ficam em
`blocks/pdf.py`; depois de alterar, gere o arquivo de novo:

```powershell
uv run blocks/pdf.py
```

`blocks/problems.pdf` contém 30 problemas em ordem de dificuldade, e
`blocks/gabarito.pdf` traz uma solução de cada um montada com as peças. Um kit
basta para montar qualquer uma delas. Para mudar os problemas, edite
`blocks/problems.py` e gere os dois arquivos de novo:

```powershell
uv run blocks/problems.py
```

## Licença

Este projeto está licenciado sob a Licença _MIT_.
Para mais detalhes, consulte o arquivo [LICENSE](LICENSE).
