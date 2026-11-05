import '@wwtdev/bsds-components-vue3/components.css'
import '@wwtdev/bsds-icons-vue3/lib/style.css'
import './assets/main.css'

import { createApp } from 'vue'
import App from './App.vue'
import router from './router'

createApp(App).use(router).mount('#app')
