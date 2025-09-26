import { createWebHistory, createRouter, type RouteRecordRaw } from "vue-router";
import MainPage from "../views/Pages/MainPage.vue";
import Test from "../views/Pages/Test.vue";


const routes: Array<RouteRecordRaw> = [
    {
        path:'/main',
        component:MainPage
    },
    {
        path:'/Test',
        component:Test
    }
]

const router = createRouter({
    history: createWebHistory(),
    routes
})

export default router