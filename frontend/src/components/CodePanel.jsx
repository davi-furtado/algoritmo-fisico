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
        <pre className="code-content">{value}</pre>
      ) : (
        <p className="placeholder">{placeholder}</p>
      )}
    </section>
  )
}
