import { createWebHistory, createRouter, type RouteRecordRaw } from "vue-router";
import MainPage from "../views/Pages/MainPage.vue";
import Test from "../views/Pages/Test.vue";
import UserProfilePage from "../views/UserProfilePage.vue";
import HomePage from "../views/HomePage.vue";
import beforeEachConfiguration from "./BeforeEachCondiguration";
import ArticlePage from "../views/ArticlePage.vue";
import ArticleEditor from "../views/ArticleEditor.vue";
import ArticleCreate from "../views/ArticleCreate.vue";

const routes: Array<RouteRecordRaw> = [
	{
		path: "/main",
		component: MainPage,
		meta: {
			requiresLogin: false,
		},
	},
	{
		path: "/Test",
		component: Test,
		meta: {
			requiresLogin: false,
		},
	},
	{
		path: "/profile/:username",
		component: UserProfilePage,
		meta: {
			requiresLogin: true,
		},
	},
	{
		path: "/home",
		component: HomePage,
		meta: {
			requiresLogin: false,
		},
	},
	{
		path: "/article/:articleID",
		component: ArticlePage,
		meta: {
			requiresLogin: false,
		},
	},
	{
		path: "/article/editor/:articleID",
		component: ArticleEditor,
		meta: {
			requiresLogin: true,
		},
	},
	{
		path: "/article/editor/new",
		component: ArticleCreate,
		meta: {
			requiresLogin: true,
		},
	},
	{
		path: "/",
		component: HomePage,
		meta: {
			requiresLogin: false,
		},
	}
];

const router = createRouter({
	history: createWebHistory(),
	routes,

});
router.beforeEach((to, from, next) => beforeEachConfiguration(to, from, next));

export default router;
