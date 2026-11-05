<template>
  <header class="bg-slate-900 text-white shadow-md">
    <div class="container mx-auto flex items-center justify-between px-6 py-4">
      <!-- Logo / Brand Name -->
      <div class="text-xl font-bold tracking-wider">
        Will fix this later
      </div>

      <!-- Desktop Navigation Links -->
      <nav class="flex space-x-6 text-sm font-medium">
        <RouterLink v-slot="{ href, navigate }" :to="{ path: '/' }" custom>
            <BsButton variant="primary" :link-to="href" @click="navigate">Home</BsButton>
        </RouterLink>

        <RouterLink v-slot="{ href, navigate }" :to="{ path: '/' }" custom>
          <BsButton variant="primary" :link-to="href" @click="navigate">About</BsButton>
        </RouterLink>
      </nav>    
    </div>
  </header>
</template>

<script setup>
    import { BsButton } from '@wwtdev/bsds-components-vue3';
</script>