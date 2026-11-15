<script setup>
import { BsAlert, BsButton, BsSpinner } from '@wwtdev/bsds-components-vue3'
import JobResults from '../JobResults.vue'
import { useSearchFlow } from '../../composables/useSearchFlow'

const { searchResult, searching, searchError, searchJobs, goToStep, startOver } = useSearchFlow()
</script>

<template>
  <div class="step">
    <div class="step-actions">
      <BsButton
        variant="secondary"
        @click="goToStep('review')">Back to filters</BsButton>
      <BsButton
        variant="secondary"
        @click="startOver">Start over</BsButton>
      <BsSpinner
        v-if="searching"
        size="sm"
        label="Searching for jobs" />
    </div>

    <BsAlert
      v-if="searchError"
      class="step-error"
      variant="negative"
      title="Couldn't search for jobs"
      :description="searchError"
      hide-dismiss />

    <JobResults
      v-if="searchResult"
      :jobs="searchResult.jobs"
      :search-term="searchResult.search_term"
      :cached="searchResult.cached"
      :searched-at="searchResult.searched_at"
      :refreshing="searching"
      @refresh="searchJobs(true)" />
  </div>
</template>

<style scoped>
.step-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  margin-bottom: 1.5rem;
}

.step-error {
  margin-bottom: 1.5rem;
}
</style>
