<template>
	<div class="grid gap-5 p-8">
		<div>
			<div class="text-xl leading-relaxed font-medium">重置密码</div>
			<div class="text-sm text-gray-500">来一记大记忆恢复术。</div>
			<hr class="mt-4 w-60 border-gray-200" />
		</div>
		<button
			@click="AppFlow.toPage('')"
			class="absolute top-8 right-8 cursor-pointer transition hover:scale-110 active:scale-95"
		>
			<svg
				xmlns="http://www.w3.org/2000/svg"
				viewBox="0 0 24 24"
				fill="none"
				stroke="currentColor"
				stroke-width="2"
				stroke-linecap="round"
				stroke-linejoin="round"
				class="h-7 w-7"
			>
				<line x1="18" y1="6" x2="6" y2="18" />
				<line x1="6" y1="6" x2="18" y2="18" />
			</svg>
		</button>

		<form
			novalidate
			@submit.prevent="userInfoCheck"
			class="cs-form grid auto-cols-fr grid-cols-1 gap-y-5"
		>
			<div class="flex place-items-center gap-5">
				<div class="mx-5">
					<div class="text-xl">您好，{{ GUInfo.nickname }}</div>
					<div class="text-md mt-3 text-gray-700">请输入新密码</div>
				</div>
				<div>
					<!-- 密码 -->
					<div class="mb-5">
						<label for="psw" class="block h-7 text-sm font-medium text-gray-700"
							>新密码</label
						>
						<input
							v-model="userInfo.password"
							placeholder="••••••••"
							id="psw"
							autocomplete="new-password"
							aria-describedby="new-password-hint"
							type="password"
							required
							class="cs-form__psw w-70 rounded-xl border-2 border-gray-300 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-blue-600 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
						/>
					</div>
					<p id="new-password-hint" class="mb-3 text-xs text-gray-600">{{ passwordHint }}</p>
					<!-- 确认密码 -->
					<div>
						<label for="pswA" class="block h-7 text-sm font-medium text-gray-700"
							>确认密码</label
						>
						<input
							v-model="userInfo.passwordAuth"
							placeholder="••••••••"
							id="pswA"
							autocomplete="new-password"
							type="password"
							required
							class="cs-form__psw w-70 rounded-xl border-2 border-gray-300 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-blue-600 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
						/>
					</div>
				</div>
			</div>

			<!-- 按钮 -->
			<div class="inline-flex w-full items-center justify-between">
				<label
					for="agreement"
					class="inline-flex place-items-center gap-2 text-sm text-red-500"
				>
					<input
						v-model="userInfo.confirmation"
						id="agreement"
						type="checkbox"
						class="h-4 w-4 cursor-pointer rounded border-gray-300 text-gray-900 focus:text-gray-900/20"
					/>
					*密码重置之后，您的原密码将不可用
				</label>
			</div>
			<div>
				<button
					type="submit"
					class="focus:shadow:lg h-10 w-full transform cursor-pointer rounded-xl bg-gray-900 text-white transition duration-250 ease-in-out hover:scale-105 hover:bg-gray-800 hover:shadow-xl focus:bg-gray-900 focus:ring-2 focus:ring-gray-900 focus:ring-offset-2 active:scale-95"
				>
					重置
				</button>
			</div>
		</form>
	</div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { passwordHint, validateInput } from "../../service/UserAuthorization";
import { modifyPassword } from "../../api/User.ts";
import { useStores } from "../../pinia/Stores.ts";
const { GUInfo, MBox, AppFlow } = useStores();

const userInfo = ref({
	password: "",
	passwordAuth: "",
	confirmation: false,
});

async function userInfoCheck() {
	const checkInfo = validateInput(userInfo.value);
	if (!checkInfo) {
		await modifyPassword({ password: userInfo.value.password })
			.then(() => {
				GUInfo.resetGUInfo();
				AppFlow.toPage("Login");
				MBox.useMsgBox("Accept", "修改成功", "请重新登录");
			})
			.catch((error) => {
				if (error.response?.data?.code == 100105) {
					MBox.useMsgBox("Error", "操作过期", "请重新验证");
					AppFlow.toPage("");
				} else if (error.response?.data?.code == 100112) {
					MBox.useMsgBox("Warning", "密码格式错误", passwordHint);
				} else if (error.response?.data?.code == 400101) {
					MBox.useMsgBox("Error", "权限不足", "请联系管理员（伟大的李奇运）");
				} else {
					MBox.useMsgBox("Error", "未知错误", "查看后端");
				}
			});
	} else {
		MBox.useMsgBox(checkInfo.msgType, checkInfo.Title, checkInfo.Text);
	}
}
</script>

<style scoped lang="scss"></style>
