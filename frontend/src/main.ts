import { createApp } from "vue";
import router from "./router/RouteConfiguration.ts";
import App from "./App.vue";
import pinia from "./pinia/Pinia.ts";
import "./assets/styles/base/Reset.css";

let app = createApp(App);
app.use(pinia);
app.use(router as any);
app.mount("#app");
