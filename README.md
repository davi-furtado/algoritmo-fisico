<div align="center">

# Algoritmo Físico

_Monte um algoritmo com blocos de papel, fotografe e veja o que ele faz._

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green?style=for-the-badge)](LICENSE)

🇧🇷 Português | [🇺🇸 English](en.md)

</div>

## Sobre

O **Algoritmo Físico** reconhece algoritmos montados com blocos físicos
identificados por marcadores ArUco. A imagem é analisada, os blocos são
reconstruídos como pseudocódigo, o algoritmo é convertido para Python e sua
saída é exibida ao usuário.

O repositório contém duas superfícies de uso:

- uma API HTTP em FastAPI;
- um site em React com Vite.

Projeto com bolsa do CNPq, de setembro de 2025 a agosto de 2026.

![Tela do programa com a foto dos blocos, o pseudocódigo reconhecido e a saída](docs/capa.webp)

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

## Instalação

### Requisitos

- Python 3.13 ou superior (o `uv` instala o 3.14, conforme `.python-version`).
- [uv](https://docs.astral.sh/uv/) para instalar e executar o ambiente Python.
- Node.js e npm para compilar o site (`npm run build` em `frontend/`). Não são necessários com o Docker.

As dependências Python incluem FastAPI[standard], OpenCV, NumPy, imagecodecs (para JPEG XL) e Pillow. As dependências do site incluem React, React DOM, Vite e os plugins do Biome.

### Passo a passo

```powershell
git clone https://github.com/davi-furtado/algoritmo-fisico.git
cd algoritmo-fisico
cd frontend
npm install
npm run build
cd ..
uv run main.py
```

O `uv` instala as dependências sozinho na primeira vez. O `npm run build` gera a
pasta `frontend/dist/`, que o `main.py` mostra; depois dele, basta rodar o
`uv run main.py` de novo quando o site mudar.

### Com Docker

Em vez dos passos acima, com o [Docker](https://docs.docker.com/get-started/get-docker/) instalado, rode na pasta do projeto:

```bash
docker build -t algoritmo-fisico .
docker run --rm -p 80:8000 algoritmo-fisico
```

Abra `http://localhost/`. A imagem compila o site sozinha, numa etapa com Node, então não é preciso ter Node instalado.

## Como usar

Com o [uv](https://docs.astral.sh/uv/) instalado, execute na raiz do repositório:

```powershell
uv run main.py
```

O navegador abre sozinho em `http://localhost`. Na primeira vez é preciso
internet para baixar as dependências; depois, o programa funciona sem ela.
Se a porta 80 estiver ocupada ou bloqueada, o programa usa a 8000 e mostra o
endereço no terminal.

### Pelo celular

Com o celular na mesma rede Wi-Fi do computador, abra no navegador dele o
endereço que aparece no terminal (por exemplo, `http://192.168.0.10`). O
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
linha a linha. A documentação interativa fica em `http://localhost/docs`.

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

## Desenvolvimento

### Alterando o site

Só é necessário para quem for modificar o frontend. Com o `main.py` em execução,
abra outro terminal:

```powershell
cd frontend
npm install
npm run dev
```

O Vite informa a URL local, normalmente `http://localhost:5173`, e atualiza a
página a cada mudança. Ao terminar, execute `npm run build`: ele gera
`frontend/dist/`, que o `main.py` mostra aos professores e o Docker usa. Essa
pasta não vai para o git.

#### API em outro computador

O site repassa as fotos para a API que roda no mesmo computador, na porta 80.
Se o `main.py` abrir na 8000, crie o arquivo abaixo com `http://localhost:8000/`.
Para usar uma API em outro endereço, crie `frontend/.env` com a seguinte linha:

```env
VITE_API_URL=http://192.168.0.10/
```

Comandos disponíveis no `frontend/package.json`:

```powershell
npm run dev       # servidor de desenvolvimento
npm run build     # compila o site em frontend/dist/
npm run preview   # servir o build localmente
npm run lint      # Biome
npm run format    # Biome
npm run check     # Biome
```

As fontes ficam em `frontend/public/`, para o site funcionar sem internet:
`JetBrains Mono` no título e nas caixas de código e `Lexend` no resto.

### Testes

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

### Estrutura

Gerada com o [PyleTree](https://github.com/davi-furtado/pyletree) (`pyletree -git -d -n -i "blocks/arucos/*" "frontend/public/*" "pics/*"`); os comentários foram acrescentados à mão:

```text
algoritmo-fisico/
├── .github/
│   └── workflows/
│       └── ci.yml              # confere o código a cada push e pull request
├── blocks/
│   ├── arucos/                 # imagens dos marcadores, em JPEG XL
│   ├── fonts/                  # fonte dos enunciados (Lexend)
│   │   ├── Lexend-400.ttf
│   │   └── OFL.txt
│   ├── assembly.py             # montagem de um algoritmo com as peças
│   ├── blocks.json             # mapeamento dos IDs ArUco
│   ├── blocks.pdf              # blocos físicos para impressão
│   ├── gabarito.pdf            # gabarito do professor
│   ├── generator.py            # geração dos marcadores
│   ├── pdf.py                  # desenho do blocks.pdf
│   ├── problems.pdf            # 30 problemas de lógica para os alunos
│   └── problems.py             # problemas, soluções e seus PDFs
├── core/
│   ├── __init__.py             # torna core/ um pacote Python
│   ├── converter.py            # limpeza e conversão para Python
│   ├── errors.py               # explicações de erro mostradas aos alunos
│   ├── images.py               # abertura das imagens, inclusive JXL
│   ├── interpreter.py          # interpretador seguro do pseudocódigo
│   ├── labels.py               # texto impresso em cada bloco
│   ├── pipeline.py             # entrada única do processamento
│   └── reader.py               # leitura e ordenação dos ArUco
├── docs/
│   ├── capa.webp               # imagem deste README
│   ├── erros-e-cores.md        # documentação dos erros e das cores
│   └── generate.py             # geração do documento acima
├── frontend/
│   ├── public/                 # favicon e fontes
│   ├── src/
│   │   ├── components/         # componentes React
│   │   │   ├── ActionButton.jsx
│   │   │   ├── Backdrop.jsx
│   │   │   ├── CodeLines.jsx
│   │   │   ├── CodePanel.jsx
│   │   │   ├── ErrorPanel.jsx
│   │   │   ├── GlassToggle.jsx
│   │   │   ├── Stepper.jsx
│   │   │   └── ZoomDialog.jsx
│   │   ├── api.js              # envio da foto para a API
│   │   ├── App.jsx             # interface web e integração com a API
│   │   ├── clipboard.js        # cópia de texto
│   │   ├── highlight.js        # cores do código, iguais às das peças
│   │   ├── index.css           # layout e tema visual
│   │   └── index.jsx           # ponto de entrada React
│   ├── .gitignore
│   ├── biome.json              # configuração do Biome
│   ├── index.html
│   ├── package-lock.json
│   ├── package.json
│   └── vite.config.js
├── pics/                       # imagens de teste do kit atual e do antigo (old/)
├── tests/
│   ├── api.py                  # testes da API
│   ├── api_multiple.py         # testes da API com várias imagens
│   ├── blocks_kit_antigo.json  # IDs usados nas fotos de pics/old/
│   ├── core.py                 # testes do núcleo
│   ├── core_multiple.py        # testes do núcleo com várias imagens
│   ├── photos.py               # geração das imagens de pics/
│   ├── results.json            # resultados esperados ou registrados
│   ├── test_api.py             # teste de integração da API com o site
│   ├── test_blocks.py          # testes automáticos do kit de blocos
│   ├── test_core.py            # testes automáticos do núcleo
│   └── test_docs.py            # confere se erros-e-cores.md está em dia
├── .dockerignore
├── .editorconfig
├── .gitattributes
├── .gitignore
├── .python-version
├── Dockerfile                  # imagem Docker
├── en.md                       # este README em inglês
├── LICENSE
├── main.py                     # API FastAPI e endpoint POST /
├── pyproject.toml
├── README.md
├── schemas.py                  # formatos de resposta da API
└── uv.lock
```

## Histórico de versões

- **[2.0.0](https://github.com/davi-furtado/algoritmo-fisico/releases/tag/2.0.0)** (24/12/2026): kit de blocos novo, 30 problemas, execução linha a linha, erros explicados e uso pelo celular.
- **[1.0.0](https://github.com/davi-furtado/algoritmo-fisico/releases/tag/1.0.0)**: primeira versão.

A lista completa está em [releases](https://github.com/davi-furtado/algoritmo-fisico/releases).

## Como contribuir

Encontrou um erro ou tem uma ideia? Abra uma [issue](https://github.com/davi-furtado/algoritmo-fisico/issues). Para enviar uma mudança:

1. Faça um [fork](https://github.com/davi-furtado/algoritmo-fisico/fork) do repositório.
2. Crie um branch: `git checkout -b minha-mudanca`.
3. Faça o commit: `git commit -m "Descreva a mudança"`.
4. Envie o branch: `git push origin minha-mudanca`.
5. Abra um pull request.

Antes de enviar, rode os testes com `uv run python -m unittest discover tests`.

## Autores

- [Davi Reis Furtado](https://github.com/davi-furtado): autor principal do código
- Carlos Eduardo de Oliveira Barbosa: design dos blocos e dos problemas
- Gabriel de Almeida Dias: problemas, apresentações e testes

## Licença

Distribuído sob a licença MIT. Veja o arquivo [LICENSE](LICENSE).
