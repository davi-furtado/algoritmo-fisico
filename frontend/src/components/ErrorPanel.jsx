import { CodeLines } from './CodeLines'

// `help` é nulo quando o problema não é do algoritmo, como a API fora do ar
export function ErrorPanel({ title, help }) {
  return (
    <section className="panel error">
      <h2>{title}</h2>
      {help && (
        <>
          {help.line && <p>Veja a linha {help.line} do pseudocódigo.</p>}
          <h3>Por que isso acontece</h3>
          <p>{help.why}</p>
          <h3>Como consertar</h3>
          <p>{help.fix}</p>
          {help.example && (
            <>
              <h3>Um exemplo que funciona</h3>
              <pre className="code-content">
                <CodeLines value={help.example} language="pseudocode" />
              </pre>
            </>
          )}
        </>
      )}
    </section>
  )
}
