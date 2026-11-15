<script setup>
import NavBar from './components/NavBar.vue'
import JobPreviewModal from './components/JobPreviewModal.vue'
import AppToast from './components/AppToast.vue'
</script>

<template>
  <NavBar />
  <JobPreviewModal />
  <AppToast />

  <main>
    <RouterView />
  </main>
</template>
