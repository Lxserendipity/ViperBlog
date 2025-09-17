import { createApp } from 'vue'
import router from './router/route.ts'
import App from './App.vue'
import {createPinia} from 'pinia'


const store = createPinia()

let app = createApp(App)
app.use(store)
app.use(router as any)
app.mount('#app')