import { MdContentCopy } from 'react-icons/md'
import { CodeLines } from './CodeLines'

export function CodePanel({
  header,
  value,
  placeholder,
  onCopy,
  variant,
  language,
  errorLine
}) {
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
          {language ? (
            <CodeLines
              value={value}
              language={language}
              errorLine={errorLine}
            />
          ) : (
            value
          )}
        </pre>
      ) : (
        <p className="placeholder">{placeholder}</p>
      )}
    </section>
  )
}
