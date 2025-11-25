<template>
	<div class="m-4 rounded-lg border-2 p-2">
		我是主页
		<br />
		目前用户名：{{ GUInfo.username }}
		<br />
		目前邮箱：{{ GUInfo.email }}
		<br />
		目前角色:{{ GUInfo.permissionLevel >= 50 }}
	</div>
</template>

<script setup lang="ts">
import { useGlobalUserInfoStore } from "../../pinia/StateRepository.ts";

const GUInfo = useGlobalUserInfoStore();
</script>

<style scoped lang="scss"></style>
