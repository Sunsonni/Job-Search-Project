<script setup>
import JobListItem from './JobListItem.vue'

defineProps({
  jobs: { type: Array, required: true },
})
</script>

<template>
  <ul class="job-list">
    <JobListItem
      v-for="job in jobs"
      :key="job.job_url"
      :job="job" />
  </ul>
</template>

<style scoped>
/* Fixed-width columns, so every card is the same size, centered in the page.
   On narrow screens the column shrinks to the full width. */
.job-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 20rem), 20rem));
  justify-content: center;
  gap: 1rem;
  margin: 1.5rem 0 0;
  padding: 0;
  list-style: none;
}
</style>
