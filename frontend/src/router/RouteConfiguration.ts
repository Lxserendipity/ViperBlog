import { createWebHistory, createRouter, type RouteRecordRaw } from "vue-router";
import MainPage from "../views/Pages/MainPage.vue";
import Test from "../views/Pages/Test.vue";
import UserProfilePage from "../views/UserProfilePage.vue";
import HomePage from "../views/HomePage.vue";
import beforeEachConfiguration from "./BeforeEachCondiguration";


const routes: Array<RouteRecordRaw> = [
    {
        path: '/main',
        component: MainPage,
        meta: {
            requiresLogin: false
        }
    },
    {
        path: '/Test',
        component: Test,
        meta: {
            requiresLogin: false
        }
    },
    {
        path: '/Profile/:username',
        component: UserProfilePage,
        meta: {
            requiresLogin: true
        }
    },
    {
        path: '/Home',
        component: HomePage,
        meta: {
            requiresLogin: false
        }
    }
]

const router = createRouter({
    history: createWebHistory(),
    routes
})
router.beforeEach((to, from, next) => beforeEachConfiguration(to, from, next))

export default router