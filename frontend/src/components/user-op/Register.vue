<template>
	<div class="grid gap-5 p-8">
		<div>
			<div class="text-xl leading-relaxed font-medium">欢迎加入！</div>
			<div class="text-sm text-gray-500">你的故事，从这里启程。</div>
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
			<!-- 邮箱 -->
			<div>
				<label for="email" class="block h-7 text-sm font-medium text-gray-700">邮箱</label>
				<input
					v-model="userInfo.email"
					placeholder="you@example.com"
					type="email"
					id="email"
					required
					class="cs-form__email w-100 rounded-xl border border-gray-400 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
				/>
			</div>
			<!-- 用户名 -->
			<div>
				<label for="username" class="block h-7 text-sm font-medium text-gray-700"
					>用户名</label
				>
				<input
					v-model="userInfo.username"
					placeholder="Username"
					type="username"
					id="username"
					required
					class="cs-form__email w-100 rounded-xl border border-gray-400 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
				/>
			</div>
			<!-- 密码 -->
			<div>
				<label for="psw" class="block h-7 text-sm font-medium text-gray-700">密码</label>
				<input
					v-model="userInfo.password"
					placeholder="••••••••"
					id="psw"
					type="password"
					required
					class="cs-form__psw w-100 rounded-xl border border-gray-400 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
				/>
			</div>
			<!-- 确认密码 -->
			<div>
				<label for="pswA" class="block h-7 text-sm font-medium text-gray-700"
					>确认密码</label
				>
				<input
					v-model="userInfo.passwordAuth"
					placeholder="••••••••"
					id="pswA"
					type="password"
					required
					class="cs-form__psw w-100 rounded-xl border border-gray-400 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
				/>
			</div>
			<!-- 用户协议 -->
			<div class="inline-flex w-full items-center justify-between">
				<label
					for="agreement"
					class="inline-flex place-items-center gap-2 text-sm text-gray-800"
				>
					<input
						v-model="userInfo.agreement"
						id="agreement"
						type="checkbox"
						class="h-4 w-4 cursor-pointer rounded border-gray-300 text-gray-900 focus:text-gray-900/20"
					/>
					已阅读并同意
					<span
						class="cursor-pointer transition hover:font-medium hover:text-gray-900 hover:underline"
					>
						《无中生有的用户协议》
					</span>
				</label>
			</div>
			<!-- 注册按钮 -->
			<div>
				<button
					type="submit"
					class="focus:shadow:lg h-10 w-full transform cursor-pointer rounded-xl bg-gray-900 text-white transition duration-250 ease-in-out hover:scale-105 hover:bg-gray-800 hover:shadow-xl focus:bg-gray-900 focus:ring-2 focus:ring-gray-900 focus:ring-offset-2 active:scale-95"
				>
					注册
				</button>
			</div>

			<!-- 第三方 -->
		</form>
		<div class="relative py-2">
			<div class="absolute inset-0 flex items-center">
				<div class="w-full border-t border-gray-200"></div>
			</div>
			<div class="relative flex justify-center">
				<span class="bg-white px-3 text-xs text-gray-500">或使用</span>
			</div>
		</div>

		<div class="grid grid-cols-3 gap-3">
			<button
				type="button"
				class="h-10 cursor-pointer rounded-lg border border-gray-200 transition hover:bg-gray-50"
			>
				接口1(不会)
			</button>
			<button
				type="button"
				class="h-10 cursor-pointer rounded-lg border border-gray-200 transition hover:bg-gray-50"
			>
				接口2(不会)
			</button>
			<button
				type="button"
				class="h-10 cursor-pointer rounded-lg border border-gray-200 transition hover:bg-gray-50"
			>
				接口3(不会)
			</button>
		</div>

		<div class="flex items-center justify-center text-sm font-light text-gray-400">
			<span>已有账号？</span>
			<span
				@click="AppFlow.toPage('Login')"
				class="cursor-pointer transition hover:font-medium hover:text-gray-900 hover:underline"
			>
				去登录
			</span>
		</div>
	</div>
</template>

<script setup lang="ts">
import { onMounted, ref, watch } from "vue";
import { validateInput } from "../../service/UserAuthorization";
import { registerUser } from "../../api/User";
import { useStores } from "../../pinia/Stores";
import { getDeviceId } from "../../service/getDeviceId";
import { sha256Hex } from "../../service/HashEncode";

const { GUInfo, MBox, AppFlow } = useStores();
const userInfo = ref({
	email: "",
	username: "",
	password: "",
	passwordAuth: "",
	agreement: false,
	deviceId: "",
});
onMounted(async () => {
	userInfo.value.deviceId = await getDeviceId();
});
async function userInfoCheck() {
	const checkInfo = validateInput(userInfo.value);
	if (!checkInfo) {
		await registerUser({
			email: userInfo.value.email,
			password: await sha256Hex(userInfo.value.password),
			username: userInfo.value.username,
			deviceId: userInfo.value.deviceId,
		})
			.then((response) => {
				console.log("then", response.data);
				MBox.useMsgBox("Accept", "注册成功", "您好" + response.data.data.username);
				GUInfo.Login(response.data.data);
				AppFlow.toPage("");
			})
			.catch((error) => {
				console.log(error.response.data);

				const errorCode = error.response.data.code;
				console.log("error", errorCode);
				if (errorCode == 100102) {
					MBox.useMsgBox("Error", "输入格式错误", "后端检查了前端没检查,或传参出错");
				} else if (errorCode == 100103) {
					MBox.useMsgBox("Warning", "用户已注册", "去登录？", "是", "否");
					watch(
						() => MBox.isMsgBoxButton1Click,
						() => {
							AppFlow.toPage("Login");
						}
					);
					watch(
						() => MBox.isMsgBoxButton2Click,
						() => {
							MBox.closeMsgBox();
						}
					);
				} else if (errorCode == 100109) {
					MBox.useMsgBox("Error", "用户名已被使用", "请检查您的用户名");
				} else if (errorCode == 100110) {
					MBox.useMsgBox("Error", "邮箱已被使用", "请检查您的邮箱");
				} else if (errorCode == 500103) {
					MBox.useMsgBox("Error", "未知错误", "请联系管理员（伟大的李奇运大人）");
				} else if (errorCode == 100108) {
					MBox.useMsgBox("Error", "用户已登录", "请不要重复登录");
				} else if (errorCode == 600102) {
					MBox.useMsgBox("Error", "设备异常", "请检查你的设备");
				} else if (errorCode == 500102) {
					MBox.useMsgBox("Error", "数据库异常", "请联系管理员");
				}
			});
	} else {
		MBox.useMsgBox(checkInfo.msgType, checkInfo.Title, checkInfo.Text);
	}
}
</script>

<style scoped lang="scss"></style>
