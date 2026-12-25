const API_URL = `${(import.meta.env.VITE_API_URL || '/api').replace(/\/+$/, '')}/`

const OFFLINE_MESSAGE =
  'Não consegui falar com o programa que lê os blocos. Verifique se ele está aberto no computador e tente de novo.'

function failure(error) {
  return {
    error,
    help: null,
    steps: [],
    output: '',
    pseudocode: '',
    python: ''
  }
}

/** Endereço de uma cópia em JPEG da foto, ou null se não der. */
export async function fetchPreview(file) {
  const form = new FormData()
  form.append('file', file)
  try {
    const response = await fetch(`${API_URL}preview`, {
      method: 'POST',
      body: form
    })
    return response.ok ? URL.createObjectURL(await response.blob()) : null
  } catch {
    return null
  }
}

export async function convertImage(file) {
  const form = new FormData()
  form.append('file', file)

  let response
  let data
  try {
    response = await fetch(API_URL, { method: 'POST', body: form })
    data = await response.json()
  } catch {
    // Sem conexão, ou o proxy do Vite respondeu sem JSON porque a API caiu
    return failure(OFFLINE_MESSAGE)
  }

  if (response.ok) return data
  return failure(
    typeof data?.detail === 'string'
      ? data.detail
      : 'Não foi possível processar esta foto.'
  )
}
