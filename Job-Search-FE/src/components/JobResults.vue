<script setup>
import { computed } from 'vue'
import { BsButton } from '@wwtdev/bsds-components-vue3'
import JobList from './JobList.vue'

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

const savedAtText = computed(() => {
  if (!props.searchedAt) return ''
  return new Date(`${props.searchedAt.replace(' ', 'T')}Z`).toLocaleString()
})
</script>

<template>
  <section class="job-results">
    <h2 class="results-title">{{ jobs.length }} matching job(s)</h2>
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

    <JobList
      v-else
      :jobs="jobs" />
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
