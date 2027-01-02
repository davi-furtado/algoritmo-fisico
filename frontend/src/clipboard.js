// navigator.clipboard só existe em https ou localhost. Pelo celular o site é
// aberto em http://192.168..., então é preciso copiar pelo método antigo.

export async function copyToClipboard(text) {
  try {
    await navigator.clipboard.writeText(text)
    return
  } catch {
    // Indisponível ou sem permissão: segue para o método antigo
  }

  const area = document.createElement('textarea')
  area.value = text
  area.readOnly = true
  area.style.position = 'fixed'
  area.style.opacity = '0'
  document.body.append(area)
  area.select()
  const copied = document.execCommand('copy')
  area.remove()
  if (!copied) throw new Error('copy failed')
}
