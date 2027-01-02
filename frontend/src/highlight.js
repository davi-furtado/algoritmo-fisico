// Cada palavra recebe a cor da peça do kit, também no Python: "DIGA" e "print"
// ficam da mesma cor. Os nomes são os de CORES, em blocks/pdf.py.

const WORDS = {
  pseudocode: {
    algoritmo: ['INÍCIO', 'FIM'],
    atribuir: ['FAÇA', 'VALER'],
    mostrar: ['DIGA'],
    condicao: ['SE', 'SENÃO', 'FIM SE'],
    laco: ['REPITA', 'VEZES', 'ENQUANTO', 'FIM REPITA', 'FIM ENQUANTO'],
    valor: ['VERDADEIRO', 'FALSO'],
    operador: ['+', '-', '×', '/', '//', '%', '=', '!=', '<', '>', '<=', '>=']
  },
  python: {
    atribuir: ['='],
    mostrar: ['print'],
    condicao: ['if', 'elif', 'else'],
    laco: ['for', '_', 'in', 'range', 'int', 'while'],
    valor: ['True', 'False'],
    operador: ['+', '-', '*', '/', '//', '%', '==', '!=', '<', '>', '<=', '>='],
    neutro: ['pass']
  }
}

const KINDS = Object.fromEntries(
  Object.entries(WORDS).map(([language, groups]) => [
    language,
    new Map(
      Object.entries(groups).flatMap(([kind, words]) =>
        words.map((word) => [word, kind])
      )
    )
  ])
)

// "FIM SE" é uma peça só, por isso vem antes das palavras separadas
const TOKEN =
  /\s+|FIM (?:SE|REPITA|ENQUANTO)|[\p{L}_][\p{L}\d_]*|\d+|\/\/|[=!<>]=|./gu

function kindOf(token, language) {
  const kind = KINDS[language].get(token)
  if (kind) return kind
  if (/^\d/.test(token)) return 'valor'
  // Sobram as variáveis; "___" é um espaço vazio e ":" e "(" não têm peça
  return /^\p{L}/u.test(token) ? 'variavel' : 'neutro'
}

/** Divide a linha em pares [texto, cor da peça]. */
export function highlight(line, language) {
  return (line.match(TOKEN) ?? []).map((token) => [
    token,
    kindOf(token, language)
  ])
}
