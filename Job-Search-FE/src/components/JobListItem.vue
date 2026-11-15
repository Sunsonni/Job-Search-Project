<script setup>
import { BsBadge, BsButton, BsCard, BsCardBody } from '@wwtdev/bsds-components-vue3'
import { BsIcon } from '@wwtdev/bsds-icons-vue3'
import { computed } from 'vue'
import { HEART_COLORS, useFavorites } from '../composables/useFavorites'
import { useJobPreview } from '../composables/useJobPreview'

const props = defineProps({
  // A job from the API. Search results also carry `score` and `matched_keywords`.
  job: { type: Object, required: true },
})

const { favoriteUrls, toggleFavorite } = useFavorites()
const { openPreview } = useJobPreview()

const isFavorite = computed(() => favoriteUrls.value.has(props.job.job_url))

function formatSalary(job) {
  const { min_amount: min, max_amount: max } = job
  if (!min && !max) return ''
  const money = (amount) => `$${Math.round(amount).toLocaleString()}`
  return min && max ? `${money(min)} - ${money(max)}` : money(min || max)
}

const details = computed(() => {
  const { company, location } = props.job
  return [company, location, formatSalary(props.job)].filter(Boolean).join(' · ')
})
</script>

<template>
  <!-- Clicking anywhere on the card opens the quick view, except the heart and the link button -->
  <li
    class="job-item"
    @click="openPreview(job)">
    <!-- The heart sits in the top-left corner of the card -->
    <button
      type="button"
      class="job-favorite"
      :aria-pressed="isFavorite"
      :aria-label="isFavorite ? 'Remove from favorites' : 'Add to favorites'"
      @click.stop="toggleFavorite(job)">
      <BsIcon
        name="icon-heart"
        size="lg"
        :color="isFavorite ? HEART_COLORS.favorite : HEART_COLORS.notFavorite" />
    </button>

    <BsCard class="job-card">
      <BsCardBody>
        <div class="job-content">
          <!-- A real button, so the quick view can also be opened with the keyboard -->
          <button
            type="button"
            class="job-title"
            :title="job.title">
            <span class="job-title-text">{{ job.title }}</span>
          </button>
          <p class="job-details">{{ details }}</p>

          <div
            v-if="job.score !== undefined"
            class="job-match">
            <BsBadge :label="`${job.score}% match`" />
            <span
              v-if="job.matched_keywords.length"
              class="job-keywords">
              {{ job.matched_keywords.join(', ') }}
            </span>
          </div>

          <div class="job-actions">
            <BsButton
              variant="secondary"
              :link-to="job.job_url"
              target="_blank"
              rel="noopener"
              @click.stop>
              View posting
            </BsButton>
          </div>
        </div>
      </BsCardBody>
    </BsCard>
  </li>
</template>

<style scoped>
/* Every card has the same minimum height and fills its grid cell */
.job-item {
  position: relative;
  display: flex;
  min-height: 10rem;
}

.job-card {
  flex: 1;
}

.job-item {
  cursor: pointer;
}

.job-favorite {
  position: absolute;
  top: 0.5rem;
  left: 0.5rem;
  z-index: 1;
  display: inline-flex;
  padding: 0.25rem;
  border: 0;
  border-radius: 999px;
  background: transparent;
  cursor: pointer;
}

.job-favorite:hover {
  background: #f1f5f9;
}

/* Side padding keeps long titles clear of the heart */
.job-content {
  padding: 0 2.5rem;
}

/* Long titles and details are cut off after two lines so cards stay the same size */
.job-title-text,
.job-details {
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  overflow: hidden;
}

.job-title {
  padding: 0;
  border: 0;
  background: none;
  color: #0f172a;
  cursor: pointer;
  font: inherit;
  font-weight: 600;
}

.job-details {
  margin-top: 0.25rem;
  color: #475569;
  font-size: 0.875rem;
}

.job-match {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  margin-top: 0.5rem;
}

.job-actions {
  margin-top: 0.75rem;
}

.job-keywords {
  color: #64748b;
  font-size: 0.875rem;
}
</style>
