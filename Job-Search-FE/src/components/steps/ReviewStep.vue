<script setup>
import { ref } from 'vue'
import {
  BsAlert,
  BsButton,
  BsCard,
  BsCardBody,
  BsCardFooter,
  BsCardHeader,
  BsCardSubtitle,
  BsCardTitle,
  BsDropdown,
  BsOption,
  BsPill,
  BsPillGroup,
  BsSpinner,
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
    <BsCard>
      <BsCardHeader>
        <BsCardTitle>Review keywords and filters</BsCardTitle>
        <BsCardSubtitle>
          Keywords from {{ resume?.filename }}. Set your filters, then remove or add keywords.
        </BsCardSubtitle>
      </BsCardHeader>

      <BsCardBody>
        <div class="review-form">
          <section>
            <h3 class="form-heading">Search filters</h3>

            <div class="location-row">
              <label class="form-field">
                <span class="form-label">Location</span>
                <input
                  v-model="location"
                  class="form-input"
                  type="text"
                  placeholder="e.g. Austin, TX"
                  :disabled="remoteOnly" />
              </label>

              <label class="form-check">
                <input
                  v-model="remoteOnly"
                  type="checkbox" />
                <span>Remote only</span>
              </label>
            </div>

            <!-- One column per entry in FILTERS, side by side -->
            <div class="filter-grid">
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
          </section>

          <section class="keywords-section">
            <h3 class="form-heading">Keywords</h3>

            <form
              class="keyword-add"
              @submit.prevent="submitKeyword">
              <input
                v-model="newKeyword"
                class="form-input"
                type="text"
                placeholder="Add a keyword"
                aria-label="Add a keyword" />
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
          </section>

        </div>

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
      </BsCardBody>

      <BsCardFooter>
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

.review-empty {
  color: var(--slate-500);
}

/* Review form: left-aligned and compact. These selectors start with .review-form
   so they win over the blanket card-centering rule in HomeView. */
.review-form {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
  text-align: left;
}

.review-form .form-heading {
  margin-bottom: 0.5rem;
  color: var(--slate-600);
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.05em;
  text-transform: uppercase;
}

.review-form .keyword-pills {
  justify-content: flex-start;
  margin-top: 0.75rem;
}

/* Divider between the filters and the keywords */
.review-form .keywords-section {
  padding-top: 1.25rem;
  border-top: 1px solid var(--slate-300);
}

.review-form .keyword-add {
  display: flex;
  justify-content: flex-start;
  gap: 0.5rem;
  max-width: 22rem;
}

/* Location and the remote toggle on one row; the dropdown filters in equal columns below */
.review-form .location-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: end;
  justify-content: stretch;
  justify-items: stretch;
  gap: 0.75rem;
}

.review-form .filter-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  justify-content: stretch;
  justify-items: stretch;
  gap: 0.75rem;
  margin-top: 0.75rem;
}

.review-form .form-field {
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  gap: 0.25rem;
}

.review-form .form-label {
  color: var(--slate-600);
  font-size: 0.8125rem;
  text-align: left;
}

/* Same height as the BSDS buttons next to them */
.review-form .form-input {
  flex: 1;
  width: 100%;
  height: 2.5rem;
  padding: 0 0.75rem;
  border: 1px solid var(--slate-300);
  border-radius: 0.375rem;
  font: inherit;
}

.review-form .form-input:focus {
  outline: 2px solid var(--slate-900);
  outline-offset: 1px;
}

.review-form .form-input:disabled {
  background: var(--slate-100);
  color: var(--slate-500);
  cursor: not-allowed;
}

.review-form .filter-trigger {
  justify-content: space-between;
  width: 100%;
  text-align: left;
}

.review-form .form-check {
  display: flex;
  align-items: center;
  justify-content: flex-start;
  gap: 0.5rem;
  height: 2.5rem;
}

.review-text {
  margin-top: 1rem;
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

@media (max-width: 40rem) {
  .review-form .filter-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
