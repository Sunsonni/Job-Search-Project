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
import { useSearchFlow } from '../../composables/useSearchFlow'

const { file, resume, uploading, uploadError, selectFile, uploadResume } = useSearchFlow()

const dragging = ref(false)

function onDrop(event) {
  dragging.value = false
  selectFile(event.dataTransfer.files[0])
}
</script>

<template>
  <div class="step">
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
          @drop.prevent="onDrop">
          <input
            type="file"
            accept="application/pdf,.pdf"
            class="dropzone-input"
            @change="selectFile($event.target.files[0])" />
          <template v-if="file">
            <BsBadge label="PDF" />
            <span class="dropzone-label">{{ file.name }}</span>
            <span class="dropzone-hint">{{ (file.size / 1024).toFixed(0) }} KB · click to change</span>
          </template>
          <template v-else>
            <span class="dropzone-label">Drag and drop a PDF here</span>
            <span class="dropzone-hint">or click to browse (max 10 MB)</span>
          </template>
        </label>

        <BsAlert
          v-if="uploadError"
          class="step-error"
          variant="negative"
          title="Couldn't parse resume"
          :description="uploadError"
          hide-dismiss />
      </BsCardBody>

      <BsCardFooter>
        <div class="step-actions">
          <BsButton
            variant="secondary"
            :disabled="!file || uploading"
            @click="uploadResume">
            {{ resume ? 'Continue' : 'Parse resume' }}
          </BsButton>
          <BsSpinner
            v-if="uploading"
            size="sm"
            label="Parsing resume" />
        </div>
      </BsCardFooter>
    </BsCard>
  </div>
</template>

<style scoped>
/* BSDS cards are "width: fit-content" and would shrink to their text, off to one side.
   Fill the section, and let the header, body and footer stretch across the whole card
   (HomeView's blanket centering would otherwise shrink them to their content). */
.step > .bs-card {
  width: 100%;
  justify-content: stretch;
  justify-items: stretch;
}

.step-error {
  margin-top: 1rem;
}

.step-actions {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
}

.dropzone {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  width: 90%;
  min-height: 12rem;
  margin: 0 auto;
  padding: 2.5rem 1.5rem;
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
  font-size: 1.125rem;
  font-weight: 500;
}

.dropzone-hint {
  color: var(--slate-500);
  font-size: 0.875rem;
}
</style>
