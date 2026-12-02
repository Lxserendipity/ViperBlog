<template>
	<form role="dialog" aria-modal="true" aria-labelledby="closure-title"
		class="grid w-[29rem] max-w-[calc(100vw-1rem)] gap-5 p-8" @submit.prevent="submitClosure">
		<h2 id="closure-title" class="text-xl font-medium">注销账号</h2>
		<div class="grid gap-2 text-sm leading-relaxed text-gray-600">
			<p>永久注销 @{{ GUInfo.username }} 后，所有设备将退出登录，个人资料和关注关系将被删除。此操作无法撤销。</p>
			<p>已发布文章将保留，署名为「已注销用户」。图床图片按原有效期保留。</p>
		</div>
		<label class="grid gap-1 text-sm font-medium text-gray-700">
			输入当前密码确认
			<input v-model="closurePassword" type="password" autocomplete="current-password" required
				class="h-10 w-full rounded-xl border-2 border-gray-200 px-3 font-normal" />
		</label>
		<div class="grid grid-cols-2 gap-3">
			<button type="button" class="h-10 rounded-xl border border-gray-200 hover:bg-gray-50"
				:disabled="closing" @click="AppFlow.toPage('')">取消</button>
			<button type="submit" class="h-10 rounded-xl bg-red-700 text-white hover:bg-red-800 disabled:opacity-50"
				:disabled="closing || !closurePassword">{{ closing ? "正在注销…" : "确认永久注销" }}</button>
		</div>
	</form>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { useStores } from "../../pinia/Stores";
import { closeOwnAccount } from "../../api/User";
import { sha256Hex } from "../../service/HashEncode";
import { isAxiosError } from "axios";

const { AppFlow, GUInfo, MBox } = useStores();
const closurePassword = ref("");
const closing = ref(false);
const emit = defineEmits<{ busy: [value: boolean] }>();

async function submitClosure() {
	if (closing.value || !closurePassword.value) return;
	closing.value = true;
	emit("busy", true);
	try {
		await closeOwnAccount(await sha256Hex(closurePassword.value));
		AppFlow.toPage("");
		GUInfo.resetGUInfo();
		AppFlow.invalidateFeed();
		MBox.useMsgBox("Accept", "账号已注销", "你已退出登录。");
	} catch (error) {
		const response = isAxiosError(error) ? error.response : undefined;
		const detail = response?.data?.code === 100107 ? "当前密码不正确。" :
			response?.status === 409 ? "请先设置另一位超级管理员，再注销当前账号。" : "请稍后重试。";
		MBox.useMsgBox("Error", "注销失败", detail);
	} finally {
		closing.value = false;
		emit("busy", false);
	}
}
</script>
