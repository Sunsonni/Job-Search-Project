<script setup>
import { BsPopBody, BsPopFooter, BsPopHeader, BsToast } from '@wwtdev/bsds-components-vue3'
import { TOAST_DURATION_MS, TOAST_ID, useToast } from '../composables/useToast'

const { toast } = useToast()
</script>

<template>
  <BsToast
    :id="TOAST_ID"
    :duration="TOAST_DURATION_MS"
    :variant="toast.variant">
    <BsPopHeader>{{ toast.title }}</BsPopHeader>
    <BsPopBody>{{ toast.message }}</BsPopBody>
    <BsPopFooter />
  </BsToast>
</template>
