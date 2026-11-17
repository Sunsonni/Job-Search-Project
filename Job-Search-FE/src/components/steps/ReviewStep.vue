<script setup>
import { ref } from 'vue'
import {
  BsAlert,
  BsButton,
  BsCard,
  BsCardBody,
  BsCardHeader,
  BsCardSubtitle,
  BsCardTitle,
  BsDropdown,
  BsInput,
  BsOption,
  BsPill,
  BsPillGroup,
  BsSpinner,
  BsSwitch,
} from '@wwtdev/bsds-components-vue3'
import { FILTERS, useSearchFlow } from '../../composables/useSearchFlow'

const {
  resume,
  keywords,
  location,
  remoteOnly,
  filters,
  searching,
  searchError,
  addKeyword,
  selectedLabel,
  searchJobs,
  goToStep,
} = useSearchFlow()

const newKeyword = ref('')

function submitKeyword() {
  addKeyword(newKeyword.value)
  newKeyword.value = ''
}
</script>

<template>
  <div class="step">
    <!-- Two cards side by side: filters on the left, keywords on the right -->
    <div class="review-cards">
      <BsCard>
        <BsCardHeader>
          <BsCardTitle>Search filters</BsCardTitle>
        </BsCardHeader>

        <BsCardBody>
          <!-- One row per field, stacked -->
          <div class="filter-rows">
            <div class="form-field">
              <span class="form-label">Location</span>
              <BsInput
                class="form-input"
                type="text"
                aria-label="Location"
                placeholder="e.g. Austin, TX"
                :model-value="location"
                :disabled="remoteOnly"
                @update:model-value="location = $event" />
            </div>

            <BsSwitch
              class="form-check"
              label="Remote only"
              :model-value="remoteOnly"
              @update:model-value="remoteOnly = $event" />

            <div
              v-for="filter in FILTERS"
              :key="filter.field"
              class="form-field">
              <span class="form-label">{{ filter.label }}</span>

              <BsButton
                variant="secondary"
                class="filter-trigger"
                :pop="`filter-${filter.field}`"
                :disabled="filter.needsLocation && remoteOnly">
                {{ selectedLabel(filter) }}
              </BsButton>
            </div>
          </div>

          <!-- The lists that open from the buttons above -->
          <BsDropdown
            v-for="filter in FILTERS"
            :id="`filter-${filter.field}`"
            :key="filter.field"
            v-model="filters[filter.field]">
            <BsOption
              v-for="option in filter.options"
              :key="option.label"
              :value="option.value">
              {{ option.label }}
            </BsOption>
          </BsDropdown>
        </BsCardBody>
      </BsCard>

      <BsCard>
        <BsCardHeader>
          <BsCardTitle>Keywords</BsCardTitle>
          <BsCardSubtitle>
            Keywords from {{ resume?.filename }}. Set your filters, then remove or add keywords.
          </BsCardSubtitle>
        </BsCardHeader>

        <BsCardBody>
          <div class="keywords-body">
            <form
              class="keyword-add"
              @submit.prevent="submitKeyword">
              <BsInput
                class="form-input"
                type="text"
                placeholder="Add a keyword"
                aria-label="Add a keyword"
                :model-value="newKeyword"
                @update:model-value="newKeyword = $event" />
              <BsButton
                variant="secondary"
                type="submit"
                :disabled="!newKeyword.trim()">Add</BsButton>
            </form>

            <BsPillGroup
              v-if="keywords.length"
              v-model="keywords"
              class="keyword-pills">
              <BsPill
                v-for="term in keywords"
                :key="term"
                :value="term"
                data-variant="filter remove">{{ term }}</BsPill>
            </BsPillGroup>
            <p
              v-else
              class="review-empty">No keywords found automatically. Add some above.</p>

            <details class="review-text">
              <summary>View extracted resume text</summary>
              <pre class="result-text">{{ resume?.text }}</pre>
            </details>

            <BsAlert
              v-if="searchError"
              class="step-error"
              variant="negative"
              title="Couldn't search for jobs"
              :description="searchError"
              hide-dismiss />

            <div class="step-actions">
              <BsButton
                variant="secondary"
                :disabled="searching"
                @click="goToStep('upload')">Back</BsButton>
              <BsButton
                variant="secondary"
                :disabled="!keywords.length || searching"
                @click="searchJobs()">
                Search jobs
              </BsButton>
              <BsSpinner
                v-if="searching"
                size="sm"
                label="Searching for jobs" />
            </div>
          </div>
        </BsCardBody>
      </BsCard>
    </div>
  </div>
</template>

<style scoped>
.review-empty {
  color: var(--slate-500);
}

/* A narrow filters column on the left, a wide keywords column on the right; stacked on
   narrow screens. Both cards are as tall as the taller one.
   BSDS cards are "width: fit-content", so make them fill their column, and stretch the
   header and body across the card (HomeView's blanket centering would shrink them). */
.review-cards {
  display: grid;
  grid-template-columns: minmax(16rem, 1fr) minmax(0, 2fr);
  align-items: stretch;
  justify-content: stretch;
  justify-items: stretch;
  gap: 1.5rem;
}

.review-cards > .bs-card {
  /* When one card grows taller, keep the other card's content at its top
     instead of spreading it across the extra height. */
  align-content: start;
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
  justify-content: flex-end;
  gap: 0.75rem;
  margin-top: 1.5rem;
}

/* Card contents are left-aligned. These selectors start with the card's class so they
   win over the blanket card-centering rule in HomeView. */
.review-cards .filter-rows,
.review-cards .keywords-body {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  text-align: left;
}

.review-cards .form-field {
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  gap: 0.25rem;
}

.review-cards .form-label {
  color: var(--slate-600);
  font-size: 0.8125rem;
  text-align: left;
}

/* BsInput supplies its own look; just let it fill its row */
.review-cards .form-input {
  flex: 1;
  width: 100%;
}

.review-cards .filter-trigger {
  justify-content: space-between;
  width: 100%;
  text-align: left;
}

.review-cards .form-check {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  margin: 0;
}

.review-cards .keyword-add {
  display: flex;
  align-items: center;
  justify-content: flex-start;
  gap: 0.5rem;
}

.review-cards .keyword-pills {
  justify-content: flex-start;
}

.review-text {
  margin-top: 1.5rem;
  text-align: left;
}

.review-text summary {
  cursor: pointer;
  color: var(--slate-600);
}

.result-text {
  max-height: 24rem;
  overflow: auto;
  padding: 1rem;
  border-radius: 0.25rem;
  background: var(--slate-100);
  font-size: 0.875rem;
  text-align: left;
  white-space: pre-wrap;
}

@media (max-width: 48rem) {
  .review-cards {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
