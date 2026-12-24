import { useEffect, useRef } from 'react'
import {
  MdArrowBack,
  MdArrowForward,
  MdClose,
  MdPlayArrow,
  MdReplay
} from 'react-icons/md'

// Roda o algoritmo linha a linha. `index` é o passo atual, ou null se desligado.
export function Stepper({ steps, index, onChange }) {
  const startRef = useRef(null)
  const nextRef = useRef(null)
  const wasActive = useRef(false)
  const active = index !== null

  useEffect(() => {
    // Ao sair, o foco do teclado volta para o botão que abriu
    if (!active && wasActive.current) {
      startRef.current.focus({ preventScroll: true })
    }
    wasActive.current = active
    if (!active) return
    nextRef.current.focus({ preventScroll: true })
    nextRef.current.closest('.panel').scrollIntoView({ block: 'nearest' })
  }, [active])

  if (!active) {
    return (
      <button
        ref={startRef}
        type="button"
        className="glass-button"
        onClick={() => onChange(0)}
      >
        <MdPlayArrow aria-hidden="true" focusable="false" /> Rodar linha a linha
      </button>
    )
  }

  const step = steps[index]
  const previous = steps[index - 1]?.variables ?? {}
  const names = Object.keys(steps.at(-1).variables)

  return (
    <div className="stepper">
      <div className="stepper-controls">
        <button
          type="button"
          className="glass-button"
          disabled={index === 0}
          onClick={() => onChange(index - 1)}
        >
          <MdArrowBack aria-hidden="true" focusable="false" /> Voltar
        </button>
        <button
          ref={nextRef}
          type="button"
          className="glass-button primary"
          disabled={index === steps.length - 1}
          onClick={() => onChange(index + 1)}
        >
          Avançar <MdArrowForward aria-hidden="true" focusable="false" />
        </button>
        <span className="stepper-count">
          Passo {index + 1} de {steps.length}
        </span>
        <button
          type="button"
          className="icon-button"
          title="Recomeçar"
          aria-label="Recomeçar"
          disabled={index === 0}
          onClick={() => onChange(0)}
        >
          <MdReplay aria-hidden="true" focusable="false" />
        </button>
        <button
          type="button"
          className="icon-button"
          title="Sair do linha a linha"
          aria-label="Sair do linha a linha"
          onClick={() => onChange(null)}
        >
          <MdClose aria-hidden="true" focusable="false" />
        </button>
      </div>

      <p className={`stepper-text ${step.error ? 'wrong' : ''}`}>{step.text}</p>

      {names.length > 0 && (
        <dl className="variables" aria-label="Variáveis">
          {names.map((name) => {
            const value = step.variables[name]
            return (
              <div
                key={name}
                className={value !== previous[name] ? 'changed' : ''}
              >
                <dt>{name}</dt>
                <dd className={value ? '' : 'empty'}>{value ?? 'vazia'}</dd>
              </div>
            )
          })}
        </dl>
      )}
    </div>
  )
}
