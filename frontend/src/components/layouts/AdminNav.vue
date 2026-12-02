<template>
	<nav class="admin-nav" aria-label="管理分区">
		<RouterLink to="/admin">用户管理</RouterLink>
		<RouterLink to="/admin/articles">文章管理</RouterLink>
		<RouterLink to="/admin/columns">专栏管理</RouterLink>
		<RouterLink to="/admin/announcements">公告管理</RouterLink>
		<RouterLink v-if="GUInfo.permissionLevel >= SUPER_ADMIN_LEVEL" to="/console">站点控制台</RouterLink>
	</nav>
</template>

<script setup lang="ts">
import { SUPER_ADMIN_LEVEL } from "../../api/SiteConsole";
import { useStores } from "../../pinia/Stores";
const { GUInfo } = useStores();
</script>

<style scoped>
.admin-nav { display: flex; flex-wrap: wrap; align-self: start; gap: .5rem; margin-bottom: 1.5rem; }
a { border: 2px solid #d5dadf; border-radius: .75rem; background: white; padding: .5rem .9rem; }
a:hover { background: #f2f4f6; }
a.router-link-exact-active { border-color: #242c38; background: #1f2937; color: white; }
@media (min-width: 850px) {
	.admin-nav { position: sticky; top: 5rem; display: grid; }
}
</style>
