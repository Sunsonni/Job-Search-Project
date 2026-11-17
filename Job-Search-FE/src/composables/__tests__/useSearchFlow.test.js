import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ANY, FILTERS, useSearchFlow } from '../useSearchFlow'

const flow = useSearchFlow()

function pdf(name = 'cv.pdf', size = 100) {
  return { name, size, type: 'application/pdf' }
}

function mockFetch(response, ok = true, status = 200) {
  const fetchMock = vi.fn().mockResolvedValue({ ok, status, json: async () => response })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

beforeEach(() => {
  flow.startOver()
  vi.unstubAllGlobals()
})

describe('selectFile', () => {
  it('accepts a PDF', () => {
    flow.selectFile(pdf())
    expect(flow.file.value.name).toBe('cv.pdf')
    expect(flow.uploadError.value).toBe('')
  })

  it('rejects other file types', () => {
    flow.selectFile({ name: 'cv.docx', size: 10, type: 'application/msword' })
    expect(flow.file.value).toBeNull()
    expect(flow.uploadError.value).toMatch(/PDF/)
  })

  it('rejects files over 10 MB', () => {
    flow.selectFile(pdf('big.pdf', 11 * 1024 * 1024))
    expect(flow.file.value).toBeNull()
    expect(flow.uploadError.value).toMatch(/10 MB/)
  })

  it('clears the old parse when a new file is chosen', () => {
    flow.keywords.value = ['python']
    flow.selectFile(pdf())
    expect(flow.keywords.value).toEqual([])
    expect(flow.resume.value).toBeNull()
  })
})

describe('addKeyword', () => {
  it('adds a trimmed keyword', () => {
    expect(flow.addKeyword('  vue ')).toBe(true)
    expect(flow.keywords.value).toEqual(['vue'])
  })

  it('ignores empty and duplicate keywords, ignoring case', () => {
    flow.addKeyword('Vue')
    expect(flow.addKeyword('   ')).toBe(false)
    expect(flow.addKeyword('vue')).toBe(false)
    expect(flow.keywords.value).toEqual(['Vue'])
  })
})

describe('selectedLabel', () => {
  it('shows the label of the chosen option', () => {
    const hoursOld = FILTERS.find((filter) => filter.field === 'hours_old')
    expect(flow.selectedLabel(hoursOld)).toBe('Any time')

    flow.filters.value.hours_old = 72
    expect(flow.selectedLabel(hoursOld)).toBe('Past 3 days')
  })
})

describe('uploadResume', () => {
  it('parses the file, fills in keywords and moves to review', async () => {
    mockFetch({ keywords: [{ term: 'python' }, { term: 'vue' }] })
    flow.selectFile(pdf())

    await flow.uploadResume()

    expect(flow.keywords.value).toEqual(['python', 'vue'])
    expect(flow.step.value).toBe('review')
    expect(flow.uploading.value).toBe(false)
  })

  it('shows the server error and stays on the upload step', async () => {
    mockFetch({ detail: 'PDF is password-protected.' }, false, 422)
    flow.selectFile(pdf())

    await flow.uploadResume()

    expect(flow.uploadError.value).toBe('PDF is password-protected.')
    expect(flow.step.value).toBe('upload')
  })

  it('keeps the user’s edits when returning without choosing a new file', async () => {
    const fetchMock = mockFetch({ keywords: [{ term: 'python' }] })
    flow.selectFile(pdf())
    await flow.uploadResume()
    flow.addKeyword('rust')
    flow.goToStep('upload')

    await flow.uploadResume()

    expect(fetchMock).toHaveBeenCalledTimes(1)
    expect(flow.keywords.value).toEqual(['python', 'rust'])
  })
})

describe('searchJobs', () => {
  it('sends keywords, location and filters, turning "Any" into null', async () => {
    const fetchMock = mockFetch({ jobs: [] })
    flow.keywords.value = ['python']
    flow.location.value = ' Austin, TX '
    flow.filters.value.job_type = 'fulltime'

    await flow.searchJobs()

    const body = JSON.parse(fetchMock.mock.calls[0][1].body)
    expect(body).toEqual({
      keywords: ['python'],
      location: 'Austin, TX',
      is_remote: false,
      job_type: 'fulltime',
      hours_old: null,
      distance: null,
      refresh: false,
    })
    expect(flow.step.value).toBe('results')
  })

  it('passes refresh through', async () => {
    const fetchMock = mockFetch({ jobs: [] })
    flow.keywords.value = ['python']

    await flow.searchJobs(true)

    expect(JSON.parse(fetchMock.mock.calls[0][1].body).refresh).toBe(true)
  })

  it('shows the error and stays put when the search fails', async () => {
    mockFetch({ detail: 'Scrape failed' }, false, 502)
    flow.keywords.value = ['python']

    await flow.searchJobs()

    expect(flow.searchError.value).toBe('Scrape failed')
    expect(flow.step.value).toBe('upload')
  })
})

describe('startOver', () => {
  it('resets everything', () => {
    flow.keywords.value = ['python']
    flow.location.value = 'Austin'
    flow.remoteOnly.value = true
    flow.filters.value.job_type = 'contract'
    flow.goToStep('results')

    flow.startOver()

    expect(flow.step.value).toBe('upload')
    expect(flow.keywords.value).toEqual([])
    expect(flow.location.value).toBe('')
    expect(flow.remoteOnly.value).toBe(false)
    expect(flow.filters.value.job_type).toBe(ANY)
  })
})
