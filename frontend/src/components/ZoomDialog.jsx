import { useEffect, useRef } from 'react'

// <dialog> nativo: Esc fecha, o foco fica preso e volta ao botão de origem.
export function ZoomDialog({ src, onClose }) {
  const dialogRef = useRef(null)

  useEffect(() => {
    const dialog = dialogRef.current
    dialog.showModal()

    function closeOnBackdrop(event) {
      if (event.target === dialog) dialog.close()
    }
    dialog.addEventListener('click', closeOnBackdrop)
    return () => dialog.removeEventListener('click', closeOnBackdrop)
  }, [])

  return (
    <dialog
      ref={dialogRef}
      className="zoom-dialog"
      aria-label="Foto ampliada"
      onClose={onClose}
    >
      <img src={src} alt="Algoritmo ampliado" />
      <button
        type="button"
        className="close-button"
        onClick={() => dialogRef.current.close()}
      >
        Fechar
      </button>
    </dialog>
  )
}
