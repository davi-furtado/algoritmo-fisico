import { MdContentCopy } from 'react-icons/md'

export function CodePanel({ header, value, placeholder, onCopy, variant }) {
  return (
    <section className={`panel ${variant}`}>
      <header className="panel-header">
        {header}
        <button
          type="button"
          className="icon-button"
          onClick={() => onCopy(value)}
          disabled={!value}
          title="Copiar"
          aria-label="Copiar"
        >
          <MdContentCopy aria-hidden="true" focusable="false" />
        </button>
      </header>
      {value ? (
        <pre className="code-content">
          {value.split('\n').map((line, index) => (
            <span
              // biome-ignore lint/suspicious/noArrayIndexKey: as linhas não mudam de lugar
              key={index}
              className="code-line"
              style={{ '--indent': line.search(/\S|$/) }}
            >
              {line.trimStart()}
            </span>
          ))}
        </pre>
      ) : (
        <p className="placeholder">{placeholder}</p>
      )}
    </section>
  )
}
