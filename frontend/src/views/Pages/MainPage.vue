<template>
	<div class="m-4 rounded-lg border-2 p-2">
		我是主页
		<br />
		目前用户名：{{ GUInfo.username }}
		<br />
		目前昵称：{{ GUInfo.nickname }}
		<br />
		<!--
			原来这里显示 GUInfo.email，但 GUInfo store 里没有 email 字段，
			后端 get_user_info 也不返回邮箱（属于敏感信息，不放进登录态），
			因此这一行是编译错误来源。改为显示昵称。
		-->
		是否管理员：{{ GUInfo.permissionLevel >= 50 }}
	</div>
</template>

<script setup lang="ts">
import { useGlobalUserInfoStore } from "../../pinia/StateRepository.ts";

const GUInfo = useGlobalUserInfoStore();
</script>

<style scoped lang="scss"></style>
