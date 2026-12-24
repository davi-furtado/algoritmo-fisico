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
