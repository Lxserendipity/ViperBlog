<template>
	<nav aria-label="侧边栏" class="cs-menu shadow-2xl">
		<div class="menu-heading">
			<RouterLink to="/home" @click="$emit('close')">LxsBBS</RouterLink>
			<button type="button" aria-label="关闭侧边栏" @click="$emit('close')">
				<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor"
					stroke-width="1.8" stroke-linecap="round" aria-hidden="true">
					<path d="m6 6 12 12M18 6 6 18" />
				</svg>
			</button>
		</div>
		<RouterLink v-if="GUInfo.isLogin" class="menu-account" :to="profile" @click="$emit('close')">
			<img :src="resourcesURL + GUInfo.avatarLink" alt="" />
			<span><strong>{{ GUInfo.nickname }}</strong><small>@{{ GUInfo.username }}</small></span>
		</RouterLink>
		<button v-else type="button" class="menu-login" @click="$emit('close'); AppFlow.toPage('Login')">登录</button>
		<div class="menu-links">
			<RouterLink to="/home" @click="$emit('close')">首页</RouterLink>
			<RouterLink to="/columns" @click="$emit('close')">专栏</RouterLink>
			<RouterLink v-if="GUInfo.isLogin" :to="profile" @click="$emit('close')">个人主页</RouterLink>
			<RouterLink to="/article/editor/new" @click="$emit('close')">发布文章</RouterLink>
			<RouterLink to="/image-host" @click="$emit('close')">图床</RouterLink>
			<RouterLink v-if="GUInfo.permissionLevel >= 50" to="/admin" @click="$emit('close')">管理员面板</RouterLink>
			<RouterLink v-if="GUInfo.permissionLevel >= SUPER_ADMIN_LEVEL" to="/console" @click="$emit('close')">站点控制台</RouterLink>
		</div>
		<button v-if="GUInfo.isLogin" type="button" class="menu-logout" @click="logout">退出登录</button>
	</nav>
</template>
<script setup lang="ts">
import { computed } from "vue";
import { useRouter } from "vue-router";
import { useStores } from "../../pinia/Stores";
import { SUPER_ADMIN_LEVEL } from "../../api/SiteConsole";
const { GUInfo, AppFlow } = useStores();
const router = useRouter();
const profile = computed(() => "/profile/" + encodeURIComponent(GUInfo.username));
const resourcesURL = import.meta.env.VITE_RESOURCES_URL;
const emit = defineEmits(["close"]);
async function logout() {
	await GUInfo.Logout();
	if (router.currentRoute.value.meta.requiresLogin) await router.push("/home");
	emit("close");
}
</script>
<style scoped>
.cs-menu { display: flex; flex-direction: column; gap: 1.25rem; height: 100%; overflow-y: auto; padding: 1rem 1.1rem max(1.2rem, env(safe-area-inset-bottom)); background: #f7f9f9; color: #252422; }
.menu-heading, .menu-account { display: flex; align-items: center; gap: .7rem; }
.menu-heading { justify-content: space-between; padding-left: .5rem; font-size: 1.35rem; font-weight: 650; letter-spacing: -.025em; }
.menu-heading button { display: grid; place-items: center; width: 2.75rem; height: 2.75rem; border-radius: .75rem; color: #565b59; }
.menu-heading button:hover { background: #e6e9e7; }
.menu-account, .menu-login { padding: .8rem .5rem; border-block: 1px solid #dedfdd; }
.menu-account img { width: 2.75rem; height: 2.75rem; border-radius: 50%; object-fit: cover; }
.menu-account span { min-width: 0; }
.menu-account strong, .menu-account small { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.menu-account small { margin-top: .2rem; font-size: .8rem; }
.menu-account small, .menu-logout { color: #626765; }
.menu-links { display: grid; gap: .4rem; font-size: .98rem; line-height: 1.5; }
.menu-links a, .menu-logout { padding: .65rem .75rem; border-radius: .75rem; }
.menu-links a:hover, .menu-links a.router-link-exact-active { background: #e6e9e7; }
.menu-logout { margin-top: auto; text-align: left; }
button { cursor: pointer; }
</style>
