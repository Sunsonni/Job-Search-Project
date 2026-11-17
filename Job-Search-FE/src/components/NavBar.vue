<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'

const links = [
  { label: 'Home', to: { name: 'home' } },
  { label: 'Favorites', to: { name: 'favorites' } },
]

const open = ref(false)
const route = useRoute()

// Close the mobile menu whenever the route changes
watch(() => route.fullPath, () => (open.value = false))
</script>

<template>
  <header class="navbar">
    <div class="navbar-inner">
      <RouterLink
        :to="{ name: 'home' }"
        class="navbar-brand">Job Search</RouterLink>

      <!-- Mobile toggle -->
      <button
        type="button"
        class="navbar-toggle"
        :aria-expanded="open"
        aria-controls="primary-nav"
        aria-label="Toggle navigation"
        @click="open = !open">
        <svg
          class="navbar-toggle-icon"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round">
          <path
            v-if="!open"
            d="M4 6h16M4 12h16M4 18h16" />
          <path
            v-else
            d="M6 6l12 12M18 6L6 18" />
        </svg>
      </button>

      <nav
        id="primary-nav"
        aria-label="Primary"
        class="navbar-links"
        :class="{ 'navbar-links-open': open }">
        <RouterLink
          v-for="link in links"
          :key="link.label"
          :to="link.to"
          class="navbar-link"
          active-class="navbar-link-active">
          {{ link.label }}
        </RouterLink>
      </nav>
    </div>
  </header>
</template>

<style scoped>
.navbar {
  /* Same color as the BSDS secondary buttons */
  --navbar-bg: var(--bs-secondary-base);
  --navbar-hover-bg: color-mix(in srgb, var(--bs-secondary-base), black 20%);
  --navbar-text: #ffffff;
  --navbar-text-muted: rgb(255 255 255 / 0.85);

  background: var(--navbar-bg);
  color: var(--navbar-text);
  box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
}

.navbar-inner {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  padding: 1rem 1.5rem;
}

.navbar-brand {
  color: inherit;
  font-size: 1.25rem;
  font-weight: 700;
  letter-spacing: 0.05em;
  text-decoration: none;
}

/* Mobile toggle */
.navbar-toggle {
  padding: 0.5rem;
  border: 0;
  border-radius: 0.25rem;
  background: transparent;
  color: inherit;
  cursor: pointer;
}

.navbar-toggle:hover {
  background: var(--navbar-hover-bg);
}

.navbar-toggle:focus-visible {
  outline: 2px solid var(--navbar-text);
}

.navbar-toggle-icon {
  display: block;
  width: 1.5rem;
  height: 1.5rem;
}

/* Links (collapsed on mobile until opened) */
.navbar-links {
  display: none;
  flex-direction: column;
  gap: 0.25rem;
  width: 100%;
  padding-top: 1rem;
  font-size: 0.875rem;
  font-weight: 500;
}

.navbar-links-open {
  display: flex;
}

.navbar-link {
  padding: 0.5rem 0.75rem;
  border-radius: 0.25rem;
  color: var(--navbar-text-muted);
  text-decoration: none;
  transition: background-color 0.15s, color 0.15s;
}

.navbar-link:hover,
.navbar-link-active {
  background: var(--navbar-hover-bg);
  color: var(--navbar-text);
}

/* Desktop */
@media (min-width: 640px) {
  .navbar-toggle {
    display: none;
  }

  .navbar-links {
    display: flex;
    flex-direction: row;
    gap: 0.5rem;
    width: auto;
    padding-top: 0;
  }
}
</style>
