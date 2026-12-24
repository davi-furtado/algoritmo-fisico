import { highlight } from '../highlight'

// Linha comprida quebra alinhada com o próprio recuo. `errorLine` conta de 1.
export function CodeLines({ value, language, errorLine }) {
  return value.split('\n').map((line, index) => {
    const wrong = index + 1 === errorLine
    return (
      <span
        // biome-ignore lint/suspicious/noArrayIndexKey: as linhas não mudam de lugar
        key={index}
        className={`code-line ${wrong ? 'wrong' : ''}`}
        style={{ '--indent': line.search(/\S|$/) }}
      >
        {highlight(line.trimStart(), language).map(([text, kind], position) => (
          <span
            // biome-ignore lint/suspicious/noArrayIndexKey: as palavras não mudam de lugar
            key={position}
            className={`token-${kind}`}
          >
            {text}
          </span>
        ))}
        {wrong && <span className="visually-hidden"> (linha com erro)</span>}
      </span>
    )
  })
}
