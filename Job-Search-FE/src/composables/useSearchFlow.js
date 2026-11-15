import { ref } from 'vue'
import { API_URL } from '../api'

// The home page is a three-step flow: upload a resume, review the keywords and
// filters, then see the matching jobs. This file holds everything the steps share.

const MAX_RESUME_BYTES = 10 * 1024 * 1024

export const STEPS = [
  { key: 'upload', label: 'Upload' },
  { key: 'review', label: 'Review' },
  { key: 'results', label: 'Jobs' },
]

// "Any" is stored as this word, because a dropdown's value can't be null.
export const ANY = 'any'

// Extra search filters. To add one, add an entry here: `field` is the name the
// backend expects, and the ANY option means "don't filter" (it isn't sent).
// `needsLocation` filters are turned off while "Remote only" is checked.
export const FILTERS = [
  {
    field: 'job_type',
    label: 'Job type',
    options: [
      { label: 'Any', value: ANY },
      { label: 'Full-time', value: 'fulltime' },
      { label: 'Part-time', value: 'parttime' },
      { label: 'Contract', value: 'contract' },
      { label: 'Internship', value: 'internship' },
    ],
  },
  {
    field: 'hours_old',
    label: 'Posted within',
    options: [
      { label: 'Any time', value: ANY },
      { label: 'Past 24 hours', value: 24 },
      { label: 'Past 3 days', value: 72 },
      { label: 'Past week', value: 168 },
      { label: 'Past month', value: 720 },
    ],
  },
  {
    field: 'distance',
    label: 'Distance',
    needsLocation: true,
    options: [
      { label: 'Default (50 miles)', value: ANY },
      { label: 'Within 10 miles', value: 10 },
      { label: 'Within 25 miles', value: 25 },
      { label: 'Within 100 miles', value: 100 },
    ],
  },
]

function defaultFilters() {
  return Object.fromEntries(FILTERS.map((filter) => [filter.field, ANY]))
}

// --- State shared by the three steps ---------------------------------------

const step = ref('upload')

// Step 1: upload
const file = ref(null)
const resume = ref(null) // what the backend parsed out of the file
const uploading = ref(false)
const uploadError = ref('')

// Step 2: review
const keywords = ref([])
const location = ref('')
const remoteOnly = ref(false)
const filters = ref(defaultFilters())

// Step 3: results
const searching = ref(false)
const searchError = ref('')
const searchResult = ref(null)

// --- Actions ----------------------------------------------------------------

function goToStep(key) {
  step.value = key
}

/** Pick a resume file. A different file means the old parse and search no longer apply. */
function selectFile(chosen) {
  uploadError.value = ''
  if (!chosen) return

  const isPdf = chosen.type === 'application/pdf' || chosen.name.toLowerCase().endsWith('.pdf')
  if (!isPdf) {
    uploadError.value = 'Please choose a PDF file.'
    return
  }
  if (chosen.size > MAX_RESUME_BYTES) {
    uploadError.value = 'File exceeds 10 MB limit.'
    return
  }

  file.value = chosen
  resume.value = null
  keywords.value = []
  searchResult.value = null
}

/** Parse the chosen resume, then move on to the review step. */
async function uploadResume() {
  if (!file.value) return

  // Already parsed (the user came back to this step): keep their edits and move on.
  if (resume.value) {
    goToStep('review')
    return
  }

  uploading.value = true
  uploadError.value = ''
  try {
    const body = new FormData()
    body.append('file', file.value)
    const res = await fetch(`${API_URL}/api/resume/parse`, { method: 'POST', body })
    const data = await res.json().catch(() => ({}))
    if (!res.ok) throw new Error(data.detail || `Upload failed (${res.status})`)

    resume.value = data
    keywords.value = data.keywords.map((keyword) => keyword.term)
    goToStep('review')
  } catch (e) {
    uploadError.value = e.message
  } finally {
    uploading.value = false
  }
}

/** Add a keyword the user typed. Returns false if it was empty or already there. */
function addKeyword(text) {
  const term = text.trim()
  const alreadyThere = keywords.value.some((keyword) => keyword.toLowerCase() === term.toLowerCase())
  if (!term || alreadyThere) return false

  keywords.value.push(term)
  return true
}

/** The label of the option currently chosen for a filter, shown on its button. */
function selectedLabel(filter) {
  return filter.options.find((option) => option.value === filters.value[filter.field])?.label
}

/** The filters as the backend expects them: "Any" becomes null. */
function filtersForSearch() {
  return Object.fromEntries(
    Object.entries(filters.value).map(([field, value]) => [field, value === ANY ? null : value]),
  )
}

/**
 * Search for jobs, then show the results step.
 * `refresh` skips the saved results and scrapes the job boards again.
 */
async function searchJobs(refresh = false) {
  searching.value = true
  searchError.value = ''
  try {
    const res = await fetch(`${API_URL}/api/jobs/search`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        keywords: keywords.value,
        location: location.value.trim() || null,
        is_remote: remoteOnly.value,
        ...filtersForSearch(),
        refresh,
      }),
    })
    const data = await res.json().catch(() => ({}))
    if (!res.ok) throw new Error(data.detail || `Search failed (${res.status})`)

    searchResult.value = data
    goToStep('results')
  } catch (e) {
    searchError.value = e.message
  } finally {
    searching.value = false
  }
}

/** Forget everything and go back to the first step. */
function startOver() {
  step.value = 'upload'
  file.value = null
  resume.value = null
  uploadError.value = ''
  keywords.value = []
  location.value = ''
  remoteOnly.value = false
  filters.value = defaultFilters()
  searchError.value = ''
  searchResult.value = null
}

export function useSearchFlow() {
  return {
    step,
    file,
    resume,
    uploading,
    uploadError,
    keywords,
    location,
    remoteOnly,
    filters,
    searching,
    searchError,
    searchResult,
    goToStep,
    selectFile,
    uploadResume,
    addKeyword,
    selectedLabel,
    searchJobs,
    startOver,
  }
}
