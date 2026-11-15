<script setup>
import { computed, onMounted } from 'vue'
import { BsProgressBar } from '@wwtdev/bsds-components-vue3'
import UploadStep from '../components/steps/UploadStep.vue'
import ReviewStep from '../components/steps/ReviewStep.vue'
import ResultsStep from '../components/steps/ResultsStep.vue'
import { useFavorites } from '../composables/useFavorites'
import { STEPS, useSearchFlow } from '../composables/useSearchFlow'

const { step } = useSearchFlow()
const { loadFavorites } = useFavorites()

// The component that shows each step
const STEP_COMPONENTS = {
  upload: UploadStep,
  review: ReviewStep,
  results: ResultsStep,
}

const currentStepIndex = computed(() => STEPS.findIndex((item) => item.key === step.value))

// Load saved favorites so the hearts on search results start in the right state.
onMounted(loadFavorites)
</script>

<template>
  <section class="hero">
    <h1 class="hero-title">Smart-ish Job Search</h1>
  </section>

  <section class="wizard">
    <BsProgressBar
      class="wizard-progress"
      :steps="STEPS"
      :current-step="currentStepIndex"
      current-status="in-progress" />

    <!-- Only one step is shown at a time -->
    <Transition
      name="step"
      mode="out-in">
      <component
        :is="STEP_COMPONENTS[step]"
        :key="step" />
    </Transition>
  </section>
</template>

<style scoped>
.hero,
.wizard {
  max-width: 48rem;
  margin: 0 auto;
  padding-left: 1.5rem;
  padding-right: 1.5rem;
}

.hero {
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

.wizard {
  padding-bottom: 4rem;
  text-align: center;
}

.wizard-progress {
  margin-bottom: 1.5rem;
}

/* Fade between steps */
.step-enter-active,
.step-leave-active {
  transition: opacity 0.15s ease;
}

.step-enter-from,
.step-leave-to {
  opacity: 0;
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
}
</style>
