import { defineConfig } from 'vite'
// import uni from '@dcloudio/vite-plugin-uni'  
import { resolve } from 'path'  
import vue from '@vitejs/plugin-vue'

// https://vite.dev/config/
export default defineConfig({
  resolve: {  
    alias: {  
      '@': resolve(__dirname, 'src'),  
    }  
  },  
  plugins: [vue()],
  css:{
    preprocessorOptions:{
      scss:{
        additionalData:`@use "@/assets/config/Global.scss" as *;`,

      }
    }
  }
})
