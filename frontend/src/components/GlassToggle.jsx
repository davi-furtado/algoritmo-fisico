import { useId } from 'react'

// Botões de opção nativos: as setas do teclado e o leitor de tela já funcionam.
// A camada "lens" repete os textos ampliados e só aparece dentro da gota.
export function GlassToggle({ legend, options, value, onChange }) {
  const name = useId()
  const position = options.findIndex(([key]) => key === value)

  return (
    <fieldset
      className="toggle"
      style={{
        '--count': options.length,
        '--from': position,
        '--to': position
      }}
    >
      <legend className="visually-hidden">{legend}</legend>
      {options.map(([key, label]) => (
        <label key={key}>
          <input
            type="radio"
            name={name}
            checked={key === value}
            onChange={() => onChange(key)}
          />
          <span>{label}</span>
        </label>
      ))}
      <span className="toggle-drop" aria-hidden="true" />
      <span className="toggle-lens" aria-hidden="true">
        {options.map(([key, label]) => (
          <span key={key}>{label}</span>
        ))}
      </span>
    </fieldset>
  )
}
