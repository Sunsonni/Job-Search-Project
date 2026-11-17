<script setup>
import { computed, ref } from 'vue'
import { BsButton } from '@wwtdev/bsds-components-vue3'
import JobList from './JobList.vue'
import { useFavorites } from '../composables/useFavorites'

const props = defineProps({
  // Jobs returned by POST /api/jobs/search, best match first
  jobs: { type: Array, required: true },
  searchTerm: { type: String, default: '' },
  // True when the jobs came from the database instead of a fresh scrape
  cached: { type: Boolean, default: false },
  // When the saved search was made, as a UTC "YYYY-MM-DD HH:MM:SS" string
  searchedAt: { type: String, default: null },
  refreshing: { type: Boolean, default: false },
})

defineEmits(['refresh'])

const { favoriteUrls } = useFavorites()

// Jobs sorted by score, highest first. The sort is stable, so jobs with the same
// score keep the order the backend gave them.
const byScore = computed(() => [...props.jobs].sort((a, b) => b.score - a.score))

// Favorited jobs sit in their own list above the scored ones and don't count toward the top 5.
const favoriteJobs = computed(() => byScore.value.filter((job) => favoriteUrls.value.has(job.job_url)))
const scoredJobs = computed(() => byScore.value.filter((job) => !favoriteUrls.value.has(job.job_url)))

// Only the best matches are shown at first; the rest are one click away.
const TOP_RESULTS = 5
const showAll = ref(false)

const visibleJobs = computed(() => (showAll.value ? scoredJobs.value : scoredJobs.value.slice(0, TOP_RESULTS)))
const hiddenCount = computed(() => scoredJobs.value.length - visibleJobs.value.length)

const savedAtText = computed(() => {
  if (!props.searchedAt) return ''
  return new Date(`${props.searchedAt.replace(' ', 'T')}Z`).toLocaleString()
})
</script>

<template>
  <section class="job-results">
    <h2 class="results-title">
      {{ showAll ? `All ${scoredJobs.length} matching jobs` : `Top ${visibleJobs.length} matching jobs` }}
    </h2>
    <p class="results-subtitle">Searched for "{{ searchTerm }}", best keyword match first.</p>

    <p
      v-if="cached"
      class="results-cached">
      Showing saved results from {{ savedAtText }}.
      <BsButton
        variant="secondary"
        :disabled="refreshing"
        @click="$emit('refresh')">
        Search again
      </BsButton>
    </p>

    <p
      v-if="!jobs.length"
      class="results-empty">
      No jobs found. Try different keywords or a wider location.
    </p>

    <template v-else>
      <section
        v-if="favoriteJobs.length"
        class="results-favorites">
        <h3 class="results-section-title">Favorites</h3>
        <JobList :jobs="favoriteJobs" />
      </section>

      <h3
        v-if="favoriteJobs.length"
        class="results-section-title">Matches</h3>
      <JobList :jobs="visibleJobs" />
    </template>

    <p
      v-if="scoredJobs.length > TOP_RESULTS"
      class="results-more">
      <BsButton
        variant="secondary"
        @click="showAll = !showAll">
        {{ showAll ? 'Show top 5 only' : `Show ${hiddenCount} more` }}
      </BsButton>
    </p>
  </section>
</template>

<style scoped>
.results-title {
  font-size: 1.5rem;
  font-weight: 700;
}

.results-subtitle,
.results-empty {
  margin-top: 0.25rem;
  color: #64748b;
}

.results-section-title {
  margin-top: 1.5rem;
  font-size: 1.125rem;
  font-weight: 600;
}

.results-more {
  margin-top: 1.5rem;
  text-align: center;
}

.results-cached {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  margin-top: 0.75rem;
  color: #475569;
  font-size: 0.875rem;
}
</style>
