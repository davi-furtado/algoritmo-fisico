import { useEffect, useRef, useState } from 'react'
import { MdImage, MdPhotoCamera } from 'react-icons/md'
import { convertImage, fetchPreview } from './api'
import { copyToClipboard } from './clipboard'
import { ActionButton } from './components/ActionButton'
import { Backdrop } from './components/Backdrop'
import { CodePanel } from './components/CodePanel'
import { ErrorPanel } from './components/ErrorPanel'
import { GlassToggle } from './components/GlassToggle'
import { Stepper } from './components/Stepper'
import { ZoomDialog } from './components/ZoomDialog'

const ACCEPTED_TYPES =
  'image/jpeg,image/png,image/bmp,image/webp,image/jxl,.jxl'
const LANGUAGES = [
  ['pseudocode', 'Pseudocódigo'],
  ['python', 'Python']
]

export default function App() {
  const galleryRef = useRef(null)
  const cameraRef = useRef(null)
  const toastTimeoutRef = useRef(null)

  const [image, setImage] = useState(null)
  const [result, setResult] = useState(null)
  const [language, setLanguage] = useState('pseudocode')
  // Passo atual do linha a linha, ou null quando ele está desligado
  const [stepIndex, setStepIndex] = useState(null)
  const [loading, setLoading] = useState(false)
  const [zoom, setZoom] = useState(false)
  const [message, setMessage] = useState('')

  const fileRef = useRef(null)

  // Libera a memória da foto anterior quando ela é trocada
  useEffect(() => () => URL.revokeObjectURL(image), [image])

  async function chooseImage(event) {
    const file = event.target.files?.[0]
    // Permite escolher de novo o mesmo arquivo
    event.target.value = ''
    if (!file) return

    fileRef.current = file
    setImage(URL.createObjectURL(file))
    setResult(null)
    setStepIndex(null)
    setLoading(true)
    const converted = await convertImage(file)
    // Erro de montagem não tem Python: mostra a linha no pseudocódigo
    if (converted.help?.line && !converted.help.python_line) {
      setLanguage('pseudocode')
    }
    setResult(converted)
    setLoading(false)
  }

  // Alguns navegadores não mostram .jxl: o programa devolve uma cópia em JPEG
  async function showPreview() {
    const file = fileRef.current
    if (!/\.jxl$/i.test(file.name) && file.type !== 'image/jxl') return
    const url = await fetchPreview(file)
    // A foto pode ter sido trocada enquanto a cópia era feita
    if (url && fileRef.current === file) setImage(url)
  }

  async function copyText(value) {
    let text = 'Copiado!'
    try {
      await copyToClipboard(value)
    } catch {
      text = 'Não foi possível copiar.'
    }
    clearTimeout(toastTimeoutRef.current)
    setMessage(text)
    toastTimeoutRef.current = setTimeout(() => setMessage(''), 1800)
  }

  const steps = result?.steps ?? []
  const step = steps[stepIndex]
  const inPseudocode = language === 'pseudocode'

  // No linha a linha, a saída cresce junto com os passos
  const output = step
    ? steps
        .slice(0, stepIndex + 1)
        .flatMap((item) => item.output ?? [])
        .join('\n')
    : result?.output

  let errorLine = inPseudocode ? result?.help?.line : result?.help?.python_line
  let currentLine
  if (step) {
    currentLine = inPseudocode ? step.line : step.python_line
    errorLine = step.error ? currentLine : undefined
  }

  return (
    <main className={`app-shell ${image ? 'with-photo' : ''}`}>
      <Backdrop />

      <header className="app-header">
        <h1>Algoritmo Físico</h1>
        <p>Fotografe o algoritmo montado com os blocos e veja o que ele faz.</p>
      </header>

      <div className="photo-column">
        <input
          ref={galleryRef}
          type="file"
          accept={ACCEPTED_TYPES}
          hidden
          onChange={chooseImage}
        />
        <input
          ref={cameraRef}
          type="file"
          accept="image/*,.jxl"
          capture="environment"
          hidden
          onChange={chooseImage}
        />
        <div className="actions">
          <ActionButton
            className="camera-button"
            disabled={loading}
            onClick={() => cameraRef.current.click()}
          >
            <MdPhotoCamera aria-hidden="true" focusable="false" /> Tirar foto
          </ActionButton>
          <ActionButton
            className="gallery-button"
            disabled={loading}
            onClick={() => galleryRef.current.click()}
          >
            <MdImage aria-hidden="true" focusable="false" />{' '}
            {image ? 'Escolher outra foto' : 'Escolher foto'}
          </ActionButton>
        </div>

        {image && (
          <button
            type="button"
            className="preview-button"
            onClick={() => setZoom(true)}
          >
            <img src={image} alt="Foto do algoritmo" onError={showPreview} />
            <span>Ampliar</span>
          </button>
        )}
      </div>

      <div
        className={`result-column ${step ? 'stepping' : ''}`}
        aria-live="polite"
        aria-busy={loading}
      >
        {loading && (
          <p className="loading">
            <span className="spinner" /> Lendo os blocos...
          </p>
        )}

        {result?.error && !step && (
          <ErrorPanel
            title={result.error}
            help={result.help}
            language={language}
          />
        )}

        {(output || step) && (
          <CodePanel
            variant="output"
            header={<h2>Saída</h2>}
            value={output}
            placeholder="Nada foi mostrado ainda."
            followEnd={Boolean(step)}
            onCopy={copyText}
          />
        )}

        {result?.pseudocode && (
          <CodePanel
            variant="code"
            header={
              <GlassToggle
                legend="Linguagem do código"
                options={LANGUAGES}
                value={language}
                onChange={setLanguage}
              />
            }
            value={result[language]}
            language={language}
            errorLine={errorLine}
            currentLine={currentLine}
            placeholder="O Python aparece aqui quando o algoritmo estiver completo."
            onCopy={copyText}
          >
            {steps.length > 0 && (
              <Stepper
                steps={steps}
                index={stepIndex}
                onChange={setStepIndex}
              />
            )}
          </CodePanel>
        )}
      </div>

      <p className="toast" role="status">
        {message}
      </p>

      {zoom && <ZoomDialog src={image} onClose={() => setZoom(false)} />}
    </main>
  )
}
