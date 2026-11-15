import { nextTick, ref } from 'vue'
import { usePop } from '@wwtdev/bsds-components-vue3'

// One toast is shared by the whole app (it lives in App.vue). Anything can show a
// message by calling showToast(), for example: showToast({ title: 'Saved', variant: 'positive' })
export const TOAST_ID = 'app-toast'
export const TOAST_DURATION_MS = 4000

const pop = usePop()

const toast = ref({ title: '', message: '', variant: 'base' })

/**
 * @param {{ title: string, message?: string, variant?: 'base' | 'positive' | 'negative' | 'warning' }} options
 */
async function showToast({ title, message = '', variant = 'base' }) {
  toast.value = { title, message, variant }

  // If a toast is already showing, close it first so the new one gets its own full timer.
  if (pop.isOpen(TOAST_ID)) {
    pop.close(TOAST_ID)
    await nextTick()
  }
  pop.open(TOAST_ID)
}

export function useToast() {
  return { toast, showToast }
}
