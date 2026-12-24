import { highlight } from '../highlight'

// Linha comprida quebra alinhada com o próprio recuo. `errorLine` e
// `currentLine` (a do linha a linha) contam de 1.
export function CodeLines({
  value,
  language,
  numbered = false,
  errorLine,
  currentLine
}) {
  return value.split('\n').map((line, index) => {
    const number = index + 1
    const wrong = number === errorLine
    const current = number === currentLine
    const classes = [
      'code-line',
      numbered && 'numbered',
      current && 'current',
      wrong && 'wrong'
    ]
    return (
      <span
        key={number}
        className={classes.filter(Boolean).join(' ')}
        style={{ '--indent': line.search(/\S|$/) }}
        aria-current={current ? 'step' : undefined}
      >
        {numbered && <span className="line-number">{number}</span>}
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
