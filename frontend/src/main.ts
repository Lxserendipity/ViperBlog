import { createApp } from 'vue'
import router from './router/route.ts'
import App from './App.vue'
import pinia from '../store/pinia.ts'


let app = createApp(App)
app.use(pinia)
app.use(router as any)
app.mount('#app')