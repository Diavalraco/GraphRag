import axios from "axios"

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
  timeout: 30000
})

export async function getProviders() {
  const { data } = await api.get("/providers")
  return data
}

export async function getProvider(id) {
  const { data } = await api.get(`/providers/${id}`)
  return data
}

export async function getRelationships(id) {
  const { data } = await api.get(`/relationships/${id}`)
  return data
}

export async function getCredentialingStatus(id) {
  const { data } = await api.get(`/credentialing-status/${id}`)
  return data
}

export async function searchProviders(params) {
  const { data } = await api.get("/search", { params })
  return data
}

export async function sendChat(message, providerId) {
  const { data } = await api.post("/chat", { message, provider_id: providerId || null })
  return data
}
