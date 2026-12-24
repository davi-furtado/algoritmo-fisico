import { useEffect, useRef, useState } from 'react'
import { MdImage, MdPhotoCamera } from 'react-icons/md'
import { convertImage } from './api'
import { copyToClipboard } from './clipboard'
import { ActionButton } from './components/ActionButton'
import { CodePanel } from './components/CodePanel'
import { ZoomDialog } from './components/ZoomDialog'

const ACCEPTED_TYPES = 'image/jpeg,image/png,image/bmp,image/webp'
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
  const [loading, setLoading] = useState(false)
  const [zoom, setZoom] = useState(false)
  const [message, setMessage] = useState('')

  // Libera a memória da foto anterior quando ela é trocada
  useEffect(() => () => URL.revokeObjectURL(image), [image])

  async function chooseImage(event) {
    const file = event.target.files?.[0]
    // Permite escolher de novo o mesmo arquivo
    event.target.value = ''
    if (!file) return

    setImage(URL.createObjectURL(file))
    setResult(null)
    setLoading(true)
    setResult(await convertImage(file))
    setLoading(false)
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

  return (
    <main className={`app-shell ${image ? 'with-photo' : ''}`}>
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
          accept="image/*"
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
            <img src={image} alt="Foto do algoritmo" />
            <span>Ampliar</span>
          </button>
        )}
      </div>

      <div className="result-column" aria-live="polite" aria-busy={loading}>
        {loading && (
          <p className="loading">
            <span className="spinner" /> Lendo os blocos...
          </p>
        )}

        {result?.error && (
          <section className="panel error">
            <h2>Atenção</h2>
            <p>{result.error}</p>
          </section>
        )}

        {result?.output && (
          <CodePanel
            variant="output"
            header={<h2>Saída</h2>}
            value={result.output}
            onCopy={copyText}
          />
        )}

        {result?.pseudocode && (
          <CodePanel
            variant="code"
            header={
              <fieldset className="toggle" aria-label="Linguagem do código">
                {LANGUAGES.map(([key, label]) => (
                  <button
                    key={key}
                    type="button"
                    aria-pressed={language === key}
                    onClick={() => setLanguage(key)}
                  >
                    {label}
                  </button>
                ))}
              </fieldset>
            }
            value={result[language]}
            placeholder="O Python aparece aqui quando o algoritmo estiver completo."
            onCopy={copyText}
          />
        )}
      </div>

      <p className="toast" role="status">
        {message}
      </p>

      {zoom && <ZoomDialog src={image} onClose={() => setZoom(false)} />}
    </main>
  )
}
