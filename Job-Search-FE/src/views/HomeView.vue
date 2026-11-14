<script setup>
import { ref } from 'vue'
import {
  BsAlert,
  BsBadge,
  BsButton,
  BsCard,
  BsCardBody,
  BsCardFooter,
  BsCardHeader,
  BsCardSubtitle,
  BsCardTitle,
  BsSpinner,
} from '@wwtdev/bsds-components-vue3'

const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'
const MAX_BYTES = 10 * 1024 * 1024

const steps = [
  { title: 'Upload', text: 'Drop in a text-based PDF of your resume.' },
  { title: 'Parse', text: 'We extract the text from every page.' },
  { title: 'Search', text: 'Use it to find matching jobs (coming soon).' },
]

function scrollToUpload() {
  document.getElementById('upload')?.scrollIntoView({ behavior: 'smooth' })
}

const file = ref(null)
const result = ref(null)
const error = ref('')
const loading = ref(false)
const dragging = ref(false)

function select(f) {
  error.value = ''
  result.value = null
  if (!f) return
  if (f.type !== 'application/pdf' && !f.name.toLowerCase().endsWith('.pdf')) {
    error.value = 'Please choose a PDF file.'
    return
  }
  if (f.size > MAX_BYTES) {
    error.value = 'File exceeds 10 MB limit.'
    return
  }
  file.value = f
}

function onDrop(e) {
  dragging.value = false
  select(e.dataTransfer.files[0])
}

async function upload() {
  if (!file.value) return
  loading.value = true
  error.value = ''
  result.value = null
  try {
    const body = new FormData()
    body.append('file', file.value)
    const res = await fetch(`${API_URL}/api/resume/parse`, { method: 'POST', body })
    const data = await res.json().catch(() => ({}))
    if (!res.ok) throw new Error(data.detail || `Upload failed (${res.status})`)
    result.value = data
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <!-- Hero -->
  <section class="mx-auto max-w-3xl px-6 pb-8 pt-16 text-center">
    <h1 class="text-4xl font-bold tracking-tight text-slate-900 sm:text-5xl">
      Find your next role, faster
    </h1>
    <p class="mx-auto mt-4 max-w-xl text-lg text-slate-600">
      Upload your resume and we'll read it for you, so you can search for jobs that actually fit.
    </p>
    <div class="mt-8">
      <BsButton variant="primary" @click="scrollToUpload">Upload resume</BsButton>
    </div>
  </section>

  <!-- How it works -->
  <section class="mx-auto grid max-w-4xl gap-4 px-6 pb-12 sm:grid-cols-3">
    <BsCard v-for="(step, i) in steps" :key="step.title">
      <BsCardBody class="text-center">
        <p class="text-sm font-semibold text-slate-500">Step {{ i + 1 }}</p>
        <h3 class="mt-1 font-semibold">{{ step.title }}</h3>
        <p class="mt-1 text-sm text-slate-600">{{ step.text }}</p>
      </BsCardBody>
    </BsCard>
  </section>

  <!-- Upload -->
  <section id="upload" class="mx-auto max-w-3xl px-6 pb-16 text-center">
    <BsCard>
      <BsCardHeader>
        <BsCardTitle>Upload your resume</BsCardTitle>
        <BsCardSubtitle>Upload a text-based PDF and we'll extract its contents.</BsCardSubtitle>
      </BsCardHeader>

      <BsCardBody>
        <label
          class="flex cursor-pointer flex-col items-center justify-center gap-2 rounded-lg border-2 border-dashed p-10 text-center transition"
          :class="dragging ? 'border-slate-900 bg-slate-100' : 'border-slate-300 hover:bg-slate-50'"
          @dragover.prevent="dragging = true"
          @dragleave.prevent="dragging = false"
          @drop.prevent="onDrop"
        >
          <input
            type="file"
            accept="application/pdf,.pdf"
            class="hidden"
            @change="select($event.target.files[0])"
          />
          <template v-if="file">
            <BsBadge label="PDF" />
            <span class="font-medium">{{ file.name }}</span>
            <span class="text-sm text-slate-500">{{ (file.size / 1024).toFixed(0) }} KB · click to change</span>
          </template>
          <template v-else>
            <span class="font-medium">Drag &amp; drop a PDF here</span>
            <span class="text-sm text-slate-500">or click to browse (max 10 MB)</span>
          </template>
        </label>

        <BsAlert
          v-if="error"
          class="mt-4"
          variant="negative"
          title="Couldn't parse resume"
          :description="error"
          hide-dismiss
        />
      </BsCardBody>

      <BsCardFooter>
        <div class="flex items-center justify-center gap-3">
          <BsButton variant="primary" :disabled="!file || loading" @click="upload">
            Parse resume
          </BsButton>
          <BsSpinner v-if="loading" size="sm" label="Parsing resume" />
        </div>
      </BsCardFooter>
    </BsCard>

    <BsCard v-if="result" class="mt-6">
      <BsCardHeader>
        <BsCardTitle>{{ result.filename }}</BsCardTitle>
        <BsCardSubtitle>
          {{ result.page_count }} page(s) · {{ result.char_count }} characters
        </BsCardSubtitle>
      </BsCardHeader>
      <BsCardBody>
        <pre class="max-h-96 overflow-auto whitespace-pre-wrap rounded bg-slate-100 p-4 text-left text-sm">{{ result.text }}</pre>
      </BsCardBody>
    </BsCard>
  </section>
</template>

<style scoped>
/* Center everything inside the BSDS cards (title, subtitle, body, footer) */
:deep(.bs-card),
:deep(.bs-card *) {
  text-align: center;
  justify-items: center;
  justify-content: center;
}

/* ...but keep the parsed resume text readable */
:deep(.bs-card pre) {
  text-align: left;
  justify-content: flex-start;
}
</style>
