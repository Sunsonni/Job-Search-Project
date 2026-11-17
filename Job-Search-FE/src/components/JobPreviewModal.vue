<script setup>
import { computed } from 'vue'
import {
  BsAlert,
  BsBadge,
  BsButton,
  BsModal,
  BsPopBody,
  BsPopFooter,
  BsPopHeader,
  BsPopSubtitle,
  BsPopTitle,
  BsSpinner,
} from '@wwtdev/bsds-components-vue3'
import { BsIcon } from '@wwtdev/bsds-icons-vue3'
import { HEART_COLORS, useFavorites } from '../composables/useFavorites'
import { PREVIEW_MODAL_ID, useJobPreview } from '../composables/useJobPreview'
import { cleanDescription, shorten } from '../utils/jobText'

const { job, description, loading, error, closePreview } = useJobPreview()
const { favoriteUrls, toggleFavorite } = useFavorites()

const isFavorite = computed(() => !!job.value && favoriteUrls.value.has(job.value.job_url))

const details = computed(() => {
  if (!job.value) return ''
  return [job.value.company, job.value.location].filter(Boolean).join(' · ')
})

const shortDescription = computed(() => shorten(cleanDescription(description.value)))
const isShortened = computed(() => shortDescription.value.endsWith('…'))
</script>

<template>
  <BsModal :id="PREVIEW_MODAL_ID">
    <BsPopHeader>
      <BsPopTitle>{{ job?.title }}</BsPopTitle>
      <BsPopSubtitle>{{ details }}</BsPopSubtitle>
    </BsPopHeader>

    <BsPopBody>
      <!-- Only search results are scored (favorites are not) -->
      <div
        v-if="job?.score !== undefined"
        class="preview-match">
        <BsBadge
          variant="notext"
          color="blue"
          label="percent match"
          :title="`${job.score}% match`"
          :count="job.score"
          :count-max="100"
          show-zero />
        <span
          v-if="job.matched_keywords?.length"
          class="preview-keywords">
          Matched: {{ job.matched_keywords.join(', ') }}
        </span>
      </div>

      <div
        v-if="loading"
        class="preview-status">
        <BsSpinner
          size="sm"
          label="Loading posting" />
      </div>

      <BsAlert
        v-else-if="error"
        variant="negative"
        title="Couldn't load the posting"
        :description="error"
        hide-dismiss />

      <p
        v-else-if="!shortDescription"
        class="preview-empty">This posting has no description.</p>

      <p
        v-else
        class="preview-text">{{ shortDescription }}</p>
    </BsPopBody>

    <BsPopFooter>
      <div class="preview-actions">
        <BsButton
          variant="secondary"
          v-if="job"
          :aria-pressed="isFavorite"
          @click="toggleFavorite(job)">
          <span class="preview-favorite">
            <BsIcon
              name="icon-heart"
              :color="isFavorite ? HEART_COLORS.favorite : HEART_COLORS.notFavorite" />
            {{ isFavorite ? 'Favorited' : 'Favorite' }}
          </span>
        </BsButton>

        <div class="preview-actions-end">
          <BsButton
            variant="secondary"
            @click="closePreview">Close</BsButton>
          <BsButton
            variant="secondary"
            :link-to="job?.job_url"
            target="_blank"
            rel="noopener">
            {{ isShortened ? 'Read the full posting' : 'Open posting' }}
          </BsButton>
        </div>
      </div>
    </BsPopFooter>
  </BsModal>
</template>

<style scoped>
.preview-text {
  max-height: 24rem;
  overflow-y: auto;
  white-space: pre-wrap;
  text-align: left;
}

.preview-match {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.75rem;
}

.preview-keywords {
  color: #64748b;
  font-size: 0.875rem;
}

.preview-status {
  display: flex;
  justify-content: center;
  padding: 1rem 0;
}

.preview-empty {
  color: #64748b;
}

/* Favorite on the left; Close and the posting link on the right */
.preview-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
}

.preview-actions-end {
  display: flex;
  gap: 0.75rem;
  margin-left: auto;
}

.preview-favorite {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
}
</style>
