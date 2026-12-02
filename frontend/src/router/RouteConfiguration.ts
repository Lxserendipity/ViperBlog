import { createWebHistory, createRouter, type RouteRecordRaw } from "vue-router";
import MainPage from "../views/Pages/MainPage.vue";
import Test from "../views/Pages/Test.vue";
import UserProfilePage from "../views/UserProfilePage.vue";
import HomePage from "../views/HomePage.vue";
import beforeEachConfiguration from "./BeforeEachCondiguration";
import ArticlePage from "../views/ArticlePage.vue";
import ArticleEditor from "../views/ArticleEditor.vue";
import ArticleCreate from "../views/ArticleCreate.vue";
import ImageHostPage from "../views/ImageHostPage.vue";
import AdminPage from "../views/AdminPage.vue";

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
		name: "home",
		component: HomePage,
		meta: {
			requiresLogin: false,
		},
	},
	{
		path: "/image-host",
		component: ImageHostPage,
		meta: { requiresLogin: true },
	},
	{
		path: "/admin",
		component: AdminPage,
		beforeEnter: to => to.query.section === "columns" ? "/admin/columns" : true,
		meta: { requiresLogin: true, requiresAdmin: true },
	},
	{
		path: "/columns",
		component: () => import("../views/ColumnsPage.vue"),
		props: { mode: "browse" },
	},
	{
		path: "/admin/columns",
		component: () => import("../views/ColumnsPage.vue"),
		props: { mode: "manage" },
		meta: { requiresLogin: true, requiresAdmin: true },
	},
	{
		path: "/admin/articles",
		component: () => import("../views/ColumnsPage.vue"),
		props: { mode: "articles" },
		meta: { requiresLogin: true, requiresAdmin: true },
	},
	{
		path: "/admin/announcements",
		component: () => import("../views/ColumnsPage.vue"),
		props: { mode: "announcements" },
		meta: { requiresLogin: true, requiresAdmin: true },
	},
	{
		path: "/admin/announcements/new",
		component: ArticleCreate,
		props: { announcement: true },
		meta: { requiresLogin: true, requiresAdmin: true },
	},
	{
		path: "/console",
		component: () => import("../views/SiteConsolePage.vue"),
		meta: { requiresLogin: true, requiresSuperAdmin: true },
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
