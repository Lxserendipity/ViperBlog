import { createApp } from 'vue'
import router from './router/route.ts'
import App from './App.vue'

createApp(App).use(router as any).mount('#app')
