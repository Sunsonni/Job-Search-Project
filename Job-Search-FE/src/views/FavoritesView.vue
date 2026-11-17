<script setup>
import { computed, onMounted } from 'vue'
import { BsAlert } from '@wwtdev/bsds-components-vue3'
import JobList from '../components/JobList.vue'
import { useFavorites } from '../composables/useFavorites'
import { useSearchFlow } from '../composables/useSearchFlow'

const { favorites, error, loadFavorites } = useFavorites()
const { searchResult } = useSearchFlow()

// Saved favorites have no score of their own. If the job was in the latest search,
// borrow its score and matched keywords from there.
const scoredFavorites = computed(() => {
  const latestScores = new Map((searchResult.value?.jobs ?? []).map((job) => [job.job_url, job]))
  return favorites.value.map((favorite) => {
    const result = latestScores.get(favorite.job_url)
    return result ? { ...favorite, score: result.score, matched_keywords: result.matched_keywords } : favorite
  })
})

onMounted(loadFavorites)
</script>

<template>
  <section class="favorites">
    <h1 class="favorites-title">Your favorites</h1>
    <p class="favorites-subtitle">Jobs you've saved on this browser.</p>

    <BsAlert
      v-if="error"
      class="favorites-error"
      variant="negative"
      title="Something went wrong"
      :description="error"
      hide-dismiss />

    <p
      v-if="!favorites.length && !error"
      class="favorites-empty">
      No favorites yet. Search for jobs on the
      <RouterLink :to="{ name: 'home' }">home page</RouterLink>
      and click the heart on any listing.
    </p>

    <JobList
      v-else
      :jobs="scoredFavorites" />
  </section>
</template>

<style scoped>
.favorites {
  max-width: 48rem;
  margin: 0 auto;
  padding: 4rem 1.5rem;
  text-align: center;
}

.favorites-title {
  font-size: 2rem;
  font-weight: 700;
}

.favorites-subtitle,
.favorites-empty {
  margin-top: 0.5rem;
  color: #64748b;
}

.favorites-error {
  margin-top: 1rem;
}
</style>
