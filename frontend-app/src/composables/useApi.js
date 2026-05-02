const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const API_KEY = import.meta.env.VITE_API_KEY || ''

function authHeaders() {
  const headers = { 'Content-Type': 'application/json' }
  if (API_KEY) {
    headers['Authorization'] = `Bearer ${API_KEY}`
  }
  return headers
}

function uploadHeaders() {
  const headers = {}
  if (API_KEY) {
    headers['Authorization'] = `Bearer ${API_KEY}`
  }
  return headers
}

export function useApi() {
  async function get(path, params = {}) {
    const url = new URL(`${API_URL}${path}`)
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== '') url.searchParams.set(k, v)
    })
    const res = await fetch(url, { headers: authHeaders() })
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Erreur serveur' }))
      throw new Error(err.detail || `Erreur ${res.status}`)
    }
    return res.json()
  }

  async function post(path, body, params = {}) {
    const url = new URL(`${API_URL}${path}`)
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== '') url.searchParams.set(k, v)
    })
    const res = await fetch(url, {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify(body),
    })
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Erreur serveur' }))
      throw new Error(err.detail || `Erreur ${res.status}`)
    }
    return res.json()
  }

  async function del(path) {
    const res = await fetch(`${API_URL}${path}`, {
      method: 'DELETE',
      headers: authHeaders(),
    })
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Erreur serveur' }))
      throw new Error(err.detail || `Erreur ${res.status}`)
    }
    return res.json()
  }

  async function upload(path, file, params = {}) {
    const url = new URL(`${API_URL}${path}`)
    Object.entries(params).forEach(([k, v]) => url.searchParams.set(k, v))
    const formData = new FormData()
    formData.append('file', file)
    const res = await fetch(url, {
      method: 'POST',
      headers: uploadHeaders(),
      body: formData,
    })
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Erreur serveur' }))
      throw new Error(err.detail || `Erreur ${res.status}`)
    }
    return res.json()
  }

  async function postForBlob(path, body) {
    const res = await fetch(`${API_URL}${path}`, {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify(body),
    })
    if (!res.ok) throw new Error('Erreur export')
    return res.blob()
  }

  return { get, post, del, upload, postForBlob }
}
