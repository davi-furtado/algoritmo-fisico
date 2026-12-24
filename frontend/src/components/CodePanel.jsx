import { useEffect, useRef } from 'react'
import { MdContentCopy } from 'react-icons/md'
import { CodeLines } from './CodeLines'

export function CodePanel({
  header,
  children,
  value,
  placeholder,
  onCopy,
  variant,
  language,
  errorLine,
  currentLine,
  followEnd = false
}) {
  const codeRef = useRef(null)

  // Rola só a caixa do código, para os botões não saírem do lugar
  const visibleLine = currentLine ?? errorLine
  // biome-ignore lint/correctness/useExhaustiveDependencies: o texto muda com a aba
  useEffect(() => {
    const code = codeRef.current
    const line = visibleLine && code?.children[visibleLine - 1]
    if (line) code.scrollTop = line.offsetTop - code.clientHeight / 2
  }, [visibleLine, value])

  // biome-ignore lint/correctness/useExhaustiveDependencies: rola quando o texto cresce
  useEffect(() => {
    if (followEnd) codeRef.current?.scrollTo(0, codeRef.current.scrollHeight)
  }, [followEnd, value])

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
      {children}
      {value ? (
        <pre ref={codeRef} className="code-content">
          {language ? (
            <CodeLines
              value={value}
              language={language}
              numbered
              errorLine={errorLine}
              currentLine={currentLine}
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
