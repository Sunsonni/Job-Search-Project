import { ref } from 'vue'
import { usePop } from '@wwtdev/bsds-components-vue3'
import { API_URL } from '../api'

// One preview modal is shared by the whole app (it lives in App.vue). Any job card
// can open it by calling openPreview(job).
export const PREVIEW_MODAL_ID = 'job-preview'

const pop = usePop(PREVIEW_MODAL_ID)

const job = ref(null) // the listing being previewed
const description = ref('') // its full description, loaded from the backend
const loading = ref(false)
const error = ref('')

// Descriptions we've already loaded, so reopening a job is instant.
const descriptionCache = new Map()

async function openPreview(listing) {
  job.value = listing
  error.value = ''
  description.value = descriptionCache.get(listing.job_url) ?? ''
  pop.open()

  if (descriptionCache.has(listing.job_url)) return

  loading.value = true
  try {
    const res = await fetch(`${API_URL}/api/jobs/preview?job_url=${encodeURIComponent(listing.job_url)}`)
    if (!res.ok) throw new Error(`Could not load the posting (${res.status})`)
    const data = await res.json()
    descriptionCache.set(listing.job_url, data.description || '')

    // The user may have opened a different job while this one was loading.
    if (job.value?.job_url === listing.job_url) description.value = data.description || ''
  } catch (e) {
    if (job.value?.job_url === listing.job_url) error.value = e.message
  } finally {
    loading.value = false
  }
}

function closePreview() {
  pop.close()
}

export function useJobPreview() {
  return { job, description, loading, error, openPreview, closePreview }
}
