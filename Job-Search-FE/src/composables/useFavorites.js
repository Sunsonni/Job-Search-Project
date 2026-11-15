import { computed, ref } from 'vue'
import { API_URL } from '../api'
import { useToast } from './useToast'

// Heart colors, shared by every heart in the app.
export const HEART_COLORS = { favorite: '#dc2626', notFavorite: '#94a3b8' }

const { showToast } = useToast()

// There are no user accounts. Each browser makes a random id once, keeps it in
// localStorage, and sends it with every favorites request.
const CLIENT_ID_KEY = 'job-search-client-id'

function getClientId() {
  let id = localStorage.getItem(CLIENT_ID_KEY)
  if (!id) {
    id = crypto.randomUUID()
    localStorage.setItem(CLIENT_ID_KEY, id)
  }
  return id
}

function request(path, options = {}) {
  return fetch(`${API_URL}${path}`, {
    ...options,
    headers: { 'X-Client-Id': getClientId(), 'Content-Type': 'application/json' },
  })
}

// Shared by every component that calls useFavorites(), so all hearts stay in sync.
const favorites = ref([])
const error = ref('')
const favoriteUrls = computed(() => new Set(favorites.value.map((job) => job.job_url)))

async function loadFavorites() {
  error.value = ''
  try {
    const res = await request('/api/favorites')
    if (!res.ok) throw new Error(`Could not load favorites (${res.status})`)
    favorites.value = await res.json()
  } catch (e) {
    error.value = e.message
  }
}

async function addFavorite(job) {
  const res = await request('/api/favorites', {
    method: 'POST',
    body: JSON.stringify({ job_url: job.job_url }),
  })
  if (!res.ok) throw new Error(`Could not save favorite (${res.status})`)
}

async function removeFavorite(job) {
  const res = await request(`/api/favorites?job_url=${encodeURIComponent(job.job_url)}`, {
    method: 'DELETE',
  })
  if (!res.ok) throw new Error(`Could not remove favorite (${res.status})`)
}

async function toggleFavorite(job) {
  const wasFavorite = favoriteUrls.value.has(job.job_url)
  const previous = favorites.value
  error.value = ''

  // Update the heart right away, then undo it if the server says no.
  if (wasFavorite) {
    favorites.value = previous.filter((favorite) => favorite.job_url !== job.job_url)
  } else {
    favorites.value = [job, ...previous]
  }

  try {
    await (wasFavorite ? removeFavorite(job) : addFavorite(job))
    showToast(
      wasFavorite
        ? { title: 'Removed from favorites', message: job.title }
        : { title: 'Added to favorites', message: job.title, variant: 'positive' },
    )
  } catch (e) {
    favorites.value = previous
    error.value = e.message
    showToast({
      title: wasFavorite ? "Couldn't remove favorite" : "Couldn't add favorite",
      message: e.message,
      variant: 'negative',
    })
  }
}

export function useFavorites() {
  return { favorites, favoriteUrls, error, loadFavorites, toggleFavorite }
}
