<div align="center">

# Algoritmo Físico

_Build an algorithm with paper blocks, take a photo and see what it does._

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
[![License MIT](https://img.shields.io/badge/license-MIT-green?style=for-the-badge)](LICENSE)

[🇧🇷 Português](README.md) | 🇺🇸 English

</div>

## About

**Algoritmo Físico** (Physical Algorithm) recognizes algorithms built with physical blocks identified by ArUco markers. The image is analyzed, the blocks are rebuilt as pseudocode, the algorithm is converted to Python and its output is shown to the user. The interface, the blocks and the problems are in Portuguese.

It has an HTTP API in FastAPI and a website in React with Vite.

Project funded by a CNPq scholarship, from September 2025 to August 2026.

![Program screen with the photo of the blocks, the recognized pseudocode and the output](docs/capa.webp)

## Features

- ArUco marker detection in JPG, JPEG, PNG, BMP, WEBP and JPEG XL (JXL) images.
- Photo orientation fix and proportional grouping of the blocks into lines.
- Pseudocode reconstruction and indentation.
- Conversion of the recognized pseudocode to Python.
- Algorithm interpretation with a step limit and an output limit.
- Errors explained to the student: what happened, why, how to fix it and a correct example, with the problem line highlighted.
- Image upload in the browser, preview, zoom and copying of the results.
- Line-by-line execution, explaining each step and showing the value of the variables.
- PDF materials to print the blocks and logic exercises.

## Installation

### Requirements

- Python 3.13 or later (`uv` installs 3.14, as set in `.python-version`).
- [uv](https://docs.astral.sh/uv/) to install and run the Python environment.
- Node.js and npm to build the website (`npm run build` in `frontend/`). Not needed with Docker.

### Steps

```powershell
git clone https://github.com/davi-furtado/algoritmo-fisico.git
cd algoritmo-fisico
cd frontend
npm install
npm run build
cd ..
uv run main.py
```

`uv` installs the dependencies on its own the first time. `npm run build` creates the
`frontend/dist/` folder, which `main.py` serves; after it, just run `uv run main.py` again whenever the website changes.

### With Docker

Instead of the steps above, with [Docker](https://docs.docker.com/get-started/get-docker/) installed, run this in the project folder:

```bash
docker build -t algoritmo-fisico .
docker run --rm -p 80:8000 algoritmo-fisico
```

Open `http://localhost/`. The image builds the website itself in a Node step, so you don't need Node installed.

## Usage

Run this in the root of the repository:

```powershell
uv run main.py
```

The browser opens by itself at `http://localhost`. The first run needs internet to download the dependencies; after that, the program works offline. If port 80 is busy or blocked, the program uses 8000 and shows the address in the terminal.

### On a phone

With the phone on the same Wi-Fi network as the computer, open in its browser the address shown in the terminal (for example, `http://192.168.0.10`). The **Tirar foto** (take photo) button opens the camera directly. If the page does not open, check whether the computer's firewall allows Python on private networks; some school networks also keep devices from seeing each other.

### Line by line

After the photo is read, the **Rodar linha a linha** button runs the algorithm step by step. On each **Avançar** (next), the site marks the line, explains what happened, shows the value of each variable and adds the output. **Voltar** (back) undoes the last step. It works with both the pseudocode and the Python code.

## API

```text
POST /
Content-Type: multipart/form-data
Field: file
```

The response contains `pseudocode`, `python`, `output`, `error`, `help` and `steps`. When there is an error, `error` has its title and `help` the explanation for the student: `why`, `fix`, `example`, `line` and `python_line`. The interactive documentation is at `http://localhost:8000/docs`.

## How it works

1. `main.py` validates the extension or MIME type of the photo.
2. `core.reader` detects the ArUco markers, fixes the orientation and sorts the blocks.
3. `core.converter` cleans the text and generates the indented pseudocode and the Python code.
4. `core.interpreter` builds the command tree and interprets the algorithm without running arbitrary text through `exec`.
5. `core.pipeline` standardizes the response.

The errors and the colors used in the code are documented in [docs/erros-e-cores.md](docs/erros-e-cores.md) (in Portuguese).

## Physical blocks

> **Kits printed before this version no longer work.** The markers changed from 0–53 to 100–153. Print the current `blocks.pdf` and do not mix the two kits.

- `blocks/blocks.pdf`: a block kit on 6 sheets. Print it on A4, landscape, at actual size (100%), preferably on thick or laminated paper.
- `blocks/problems.pdf`: 30 problems in order of difficulty.
- `blocks/gabarito.pdf`: a solution for each problem, built with the blocks.

How to change the blocks and problems is in the [Portuguese README](README.md#blocos-físicos).

## Development

### Changing the website

With `main.py` running, open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Vite shows the local URL, usually `http://localhost:5173`. When you are done, run `npm run build`: it creates `frontend/dist/`, which `main.py` serves and Docker uses. That folder is not committed. To use an API at another address, create `frontend/.env` with `VITE_API_URL=http://192.168.0.10/`. Do the same with `http://localhost:8000/` if `main.py` opens on port 8000.

### Tests

```powershell
uv run python -m unittest discover tests
```

The tests check the API with the website, the block kit, the solution of the 30 problems, the interpreter rules and the error documentation, and compare the reading of the photos in `pics/` with `tests/results.json`.

### Structure

Generated with [PyleTree](https://github.com/davi-furtado/pyletree) (`pyletree -git -d -n -i "blocks/arucos/*" "frontend/public/*" "pics/*"`); the comments were added by hand:

```text
algoritmo-fisico/
├── .github/
│   └── workflows/
│       └── ci.yml              # checks the code on every push and pull request
├── blocks/
│   ├── arucos/                 # marker images, in JPEG XL
│   ├── fonts/                  # font of the problem statements (Lexend)
│   │   ├── Lexend-400.ttf
│   │   └── OFL.txt
│   ├── assembly.py             # assembles an algorithm with the pieces
│   ├── blocks.json             # ArUco ID mapping
│   ├── blocks.pdf              # physical blocks to print
│   ├── gabarito.pdf            # teacher's answer key
│   ├── generator.py            # generates the markers
│   ├── pdf.py                  # draws blocks.pdf
│   ├── problems.pdf            # 30 logic problems for the students
│   └── problems.py             # problems, solutions and their PDFs
├── core/
│   ├── __init__.py             # makes core/ a Python package
│   ├── converter.py            # cleanup and conversion to Python
│   ├── errors.py               # error explanations shown to the students
│   ├── images.py               # opens the images, including JXL
│   ├── interpreter.py          # safe pseudocode interpreter
│   ├── labels.py               # text printed on each block
│   ├── pipeline.py             # single entry point of the processing
│   └── reader.py               # reads and sorts the ArUco markers
├── docs/
│   ├── capa.webp               # image of this README
│   ├── erros-e-cores.md        # documentation of errors and colors
│   └── generate.py             # generates the document above
├── frontend/
│   ├── public/                 # favicon and fonts
│   ├── src/
│   │   ├── components/         # React components
│   │   │   ├── ActionButton.jsx
│   │   │   ├── Backdrop.jsx
│   │   │   ├── CodeLines.jsx
│   │   │   ├── CodePanel.jsx
│   │   │   ├── ErrorPanel.jsx
│   │   │   ├── GlassToggle.jsx
│   │   │   ├── Stepper.jsx
│   │   │   └── ZoomDialog.jsx
│   │   ├── api.js              # sends the photo to the API
│   │   ├── App.jsx             # web interface and API integration
│   │   ├── clipboard.js        # copies text
│   │   ├── highlight.js        # code colors, the same as the pieces
│   │   ├── index.css           # layout and visual theme
│   │   └── index.jsx           # React entry point
│   ├── .gitignore
│   ├── biome.json              # Biome settings
│   ├── index.html
│   ├── package-lock.json
│   ├── package.json
│   └── vite.config.js
├── pics/                       # test images of the current kit and the old one (old/)
├── tests/
│   ├── api.py                  # API tests
│   ├── api_multiple.py         # API tests with several images
│   ├── blocks_kit_antigo.json  # IDs used in the photos of pics/old/
│   ├── core.py                 # core tests
│   ├── core_multiple.py        # core tests with several images
│   ├── photos.py               # generates the images in pics/
│   ├── results.json            # expected or recorded results
│   ├── test_api.py             # integration test of the API with the website
│   ├── test_blocks.py          # automated tests of the block kit
│   ├── test_core.py            # automated tests of the core
│   └── test_docs.py            # checks that erros-e-cores.md is up to date
├── .dockerignore
├── .editorconfig
├── .gitattributes
├── .gitignore
├── .python-version
├── Dockerfile                  # Docker image
├── en.md
├── LICENSE
├── main.py                     # FastAPI API and POST / endpoint
├── pyproject.toml
├── README.md                   # this README in Portuguese
├── schemas.py                  # API response formats
└── uv.lock
```

## Release history

- **[2.0.0](https://github.com/davi-furtado/algoritmo-fisico/releases/tag/2.0.0)** (2026-12-24): new block kit, 30 problems, line-by-line execution, explained errors and phone support.
- **[1.0.0](https://github.com/davi-furtado/algoritmo-fisico/releases/tag/1.0.0)**: first release.

The full list is in [releases](https://github.com/davi-furtado/algoritmo-fisico/releases).

## Contributing

Found a bug or have an idea? Open an [issue](https://github.com/davi-furtado/algoritmo-fisico/issues). To send a change:

1. [Fork](https://github.com/davi-furtado/algoritmo-fisico/fork) the repository.
2. Create a branch: `git checkout -b my-change`.
3. Commit your change: `git commit -m "Describe the change"`.
4. Push the branch: `git push origin my-change`.
5. Open a pull request.

Before sending, run the tests with `uv run python -m unittest discover tests`.

## Authors

- [Davi Reis Furtado](https://github.com/davi-furtado): main author of the code
- Carlos Eduardo de Oliveira Barbosa: design of the blocks and problems
- Gabriel de Almeida Dias: problems, presentations and tests

## License

Distributed under the MIT license. See the [LICENSE](LICENSE) file.
