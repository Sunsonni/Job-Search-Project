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
  <section class="hero">
    <h1 class="hero-title">Smart-ish Job Search</h1>
  </section>

  <!-- How it works -->
  <section class="steps">
    <BsCard v-for="(step, i) in steps" :key="step.title">
      <BsCardBody>
        <p class="step-number">Step {{ i + 1 }}</p>
        <h3 class="step-title">{{ step.title }}</h3>
        <p class="step-text">{{ step.text }}</p>
      </BsCardBody>
    </BsCard>
  </section>

  <!-- Upload -->
  <section id="upload" class="upload">
    <BsCard>
      <BsCardHeader>
        <BsCardTitle>Upload your resume</BsCardTitle>
        <BsCardSubtitle>Upload a text-based PDF and we'll extract its contents.</BsCardSubtitle>
      </BsCardHeader>

      <BsCardBody>
        <label
          class="dropzone"
          :class="{ 'dropzone-dragging': dragging }"
          @dragover.prevent="dragging = true"
          @dragleave.prevent="dragging = false"
          @drop.prevent="onDrop"
        >
          <input
            type="file"
            accept="application/pdf,.pdf"
            class="dropzone-input"
            @change="select($event.target.files[0])"
          />
          <template v-if="file">
            <BsBadge label="PDF" />
            <span class="dropzone-label">{{ file.name }}</span>
            <span class="dropzone-hint">{{ (file.size / 1024).toFixed(0) }} KB · click to change</span>
          </template>
          <template v-else>
            <span class="dropzone-label">Drag &amp; drop a PDF here</span>
            <span class="dropzone-hint">or click to browse (max 10 MB)</span>
          </template>
        </label>

        <BsAlert
          v-if="error"
          class="upload-error"
          variant="negative"
          title="Couldn't parse resume"
          :description="error"
          hide-dismiss
        />
      </BsCardBody>

      <BsCardFooter>
        <div class="upload-actions">
          <BsButton variant="primary" :disabled="!file || loading" @click="upload">
            Parse resume
          </BsButton>
          <BsSpinner v-if="loading" size="sm" label="Parsing resume" />
        </div>
      </BsCardFooter>
    </BsCard>

    <BsCard v-if="result" class="upload-result">
      <BsCardHeader>
        <BsCardTitle>{{ result.filename }}</BsCardTitle>
        <BsCardSubtitle>
          {{ result.page_count }} page(s) · {{ result.char_count }} characters
        </BsCardSubtitle>
      </BsCardHeader>
      <BsCardBody>
        <pre class="result-text">{{ result.text }}</pre>
      </BsCardBody>
    </BsCard>
  </section>
</template>

<style scoped>
.hero,
.steps,
.upload {
  --slate-50: #f8fafc;
  --slate-100: #f1f5f9;
  --slate-300: #cbd5e1;
  --slate-500: #64748b;
  --slate-600: #475569;
  --slate-900: #0f172a;

  margin: 0 auto;
  padding-left: 1.5rem;
  padding-right: 1.5rem;
}

/* Hero */
.hero {
  max-width: 48rem;
  padding-top: 4rem;
  padding-bottom: 2rem;
  text-align: center;
}

.hero-title {
  color: var(--slate-900);
  font-size: 2.25rem;
  font-weight: 700;
  letter-spacing: -0.025em;
  line-height: 1.1;
}

.hero-subtitle {
  max-width: 36rem;
  margin: 1rem auto 0;
  color: var(--slate-600);
  font-size: 1.125rem;
}

.hero-actions {
  margin-top: 2rem;
}

/* How it works */
.steps {
  display: grid;
  gap: 1rem;
  max-width: 56rem;
  padding-bottom: 3rem;
}

.step-number {
  color: var(--slate-500);
  font-size: 0.875rem;
  font-weight: 600;
}

.step-title {
  margin-top: 0.25rem;
  font-weight: 600;
}

.step-text {
  margin-top: 0.25rem;
  color: var(--slate-600);
  font-size: 0.875rem;
}

/* Upload */
.upload {
  max-width: 48rem;
  padding-bottom: 4rem;
  text-align: center;
}

.upload-error {
  margin-top: 1rem;
}

.upload-actions {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
}

.upload-result {
  margin-top: 1.5rem;
}

.dropzone {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 2.5rem;
  border: 2px dashed var(--slate-300);
  border-radius: 0.5rem;
  cursor: pointer;
  text-align: center;
  transition: background-color 0.15s, border-color 0.15s;
}

.dropzone:hover {
  background: var(--slate-50);
}

.dropzone-dragging,
.dropzone-dragging:hover {
  border-color: var(--slate-900);
  background: var(--slate-100);
}

.dropzone-input {
  display: none;
}

.dropzone-label {
  font-weight: 500;
}

.dropzone-hint {
  color: var(--slate-500);
  font-size: 0.875rem;
}

.result-text {
  max-height: 24rem;
  overflow: auto;
  padding: 1rem;
  border-radius: 0.25rem;
  background: var(--slate-100);
  font-size: 0.875rem;
  white-space: pre-wrap;
}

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

@media (min-width: 640px) {
  .hero-title {
    font-size: 3rem;
  }

  .steps {
    grid-template-columns: repeat(3, 1fr);
  }
}
</style>
