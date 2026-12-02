<template>
	<div class="grid gap-5 p-8">
		<div>
			<div class="text-xl leading-relaxed font-medium">欢迎回来</div>
			<div class="text-sm text-gray-500">使用凭证登录继续</div>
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
			method="post"
			novalidate
			@submit.prevent="userInfoCheck"
			class="cs-form grid auto-cols-fr grid-cols-1 gap-y-5"
		>
			<!-- 邮箱 -->
			<div>
				<label for="account" class="block h-7 text-sm font-medium text-gray-700"
					>登录凭证</label
				>
				<input
					name="username"
					autocomplete="username"
					placeholder="请输入用户名或邮箱地址"
					type="text"
					id="account"
					required
					class="Account w-100 rounded-xl border-2 border-gray-300 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-blue-600 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
				/>
			</div>
			<!-- 密码 -->
			<div>
				<label for="psw" class="block h-7 text-sm font-medium text-gray-700">密码</label>
				<input
					name="password"
					autocomplete="current-password"
					placeholder="••••••••"
					id="psw"
					type="password"
					required
					class="cs-form__psw w-100 rounded-xl border-2 border-gray-300 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-blue-600 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
				/>
			</div>
			<!-- 记住我+忘记密码-->
			<div class="inline-flex w-full items-center justify-between">
				<div class="remember-login relative">
					<label
						for="rememberme"
						class="inline-flex place-items-center gap-2 text-sm text-gray-800"
					>
						<input
							v-model="rememberMe"
							id="rememberme"
							name="rememberMe"
							aria-describedby="remember-login-help"
							type="checkbox"
							class="h-4 w-4 cursor-pointer rounded border-gray-300 text-gray-900 focus:text-gray-900/20"
						/>
						记住登录
					</label>
					<span id="remember-login-help" role="tooltip" class="pointer-events-none absolute bottom-full left-0 z-10 mb-2 w-max max-w-[70vw] rounded-lg bg-gray-800 px-3 py-2 text-xs text-white">勾选后，此设备最长保持登录 30 天。</span>
				</div>
				<div
					@click="AppFlow.toPage('Retrieve')"
					class="cursor-pointer text-sm text-gray-700/80 hover:text-gray-900"
				>
					忘记密码？
				</div>
			</div>
			<!-- 登录按钮 -->
			<div>
				<button
					type="submit"
					:disabled="submitting"
					class="focus:shadow:lg h-10 w-full transform cursor-pointer rounded-xl bg-gray-900 text-white transition duration-250 ease-in-out hover:scale-105 hover:bg-gray-800 hover:shadow-xl focus:bg-gray-900 focus:ring-2 focus:ring-gray-900 focus:ring-offset-2 active:scale-95"
				>
					登录
				</button>
			</div>
		</form>
		<!-- 第三方 -->
		<div
			class="relative grid h-4 grid-cols-[1fr_auto_1fr] grid-rows-1 items-center justify-center pt-1.5"
		>
			<hr class="border-t border-gray-300" />
			<span class="flex w-auto justify-center px-3 text-xs text-gray-500">或使用</span>
			<hr class="border-t border-gray-300" />
		</div>

		<button
			type="button"
			class="h-10 cursor-pointer rounded-lg border border-gray-200 transition hover:bg-gray-50"
			@click="AppFlow.toPage('EmailLogin')"
		>
			邮箱验证码登录
		</button>
		<!-- 注册跳转 -->
		<div class="flex items-center justify-center text-sm font-light text-gray-400">
			<span>还没有账号？</span>
			<span
				@click="AppFlow.toPage('Register')"
				class="cursor-pointer transition hover:font-medium hover:text-gray-900 hover:underline"
				>创建一个</span
			>
		</div>
	</div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { validateEmail, validateInput } from "../../service/UserAuthorization";
import { loginUser } from "../../api/User";
import { useStores } from "../../pinia/Stores";
import { getDeviceId } from "../../service/getDeviceId";
import { sha256Hex } from "../../service/HashEncode";

const { GUInfo, MBox, AppFlow } = useStores();
const rememberMe = ref(false);
const submitting = ref(false);
async function userInfoCheck(event: SubmitEvent) {
	if (submitting.value) return;
	const form = new FormData(event.currentTarget as HTMLFormElement);
	const account = String(form.get("username") ?? "");
	const password = String(form.get("password") ?? "");
	const checkInfo = validateInput({
		account,
		password,
	});
	if (!checkInfo) {
		submitting.value = true;
		try {
			const identity = !validateEmail(account) ? { email: account } : { username: account };
			await loginUser({
				...identity,
				password: await sha256Hex(password),
				deviceId: await getDeviceId(),
				rememberMe: rememberMe.value,
			})
			.then((response) => {
				MBox.useMsgBox("Accept", "登录成功", "欢迎回来" + response.data.data.username);
				GUInfo.Login(response.data.data);
				AppFlow.toPage("");
			})
			.catch((error) => {
				const errorCode = error.response?.data?.code;
				if (errorCode == 100102) {
					MBox.useMsgBox("Error", "输入格式错误", "后端检查了前端没检查，或传参出错");
				} else if (errorCode == 100106) {
					MBox.useMsgBox("Error", "用户不存在", "请核对您的登录凭证与密码");
				} else if (errorCode == 100107) {
					MBox.useMsgBox("Error", "密码错误", "请核对您的登录凭证与密码");
				} else if (errorCode == 100108) {
					MBox.useMsgBox("Error", "用户已登录", "请不要重复登录");
				} else if (errorCode == 600102) {
					MBox.useMsgBox("Error", "设备异常", "请检查你的设备");
				} else if (errorCode == 500102) {
					MBox.useMsgBox("Error", "数据库异常", "请联系管理员");
				} else MBox.useMsgBox("Error", "登录失败", "请稍后重试");
			});
		} catch {
			MBox.useMsgBox("Error", "登录失败", "请稍后重试");
		} finally {
			submitting.value = false;
		}
	} else {
		MBox.useMsgBox(checkInfo.msgType, checkInfo.Title, checkInfo.Text);
	}
}

// function Login
</script>

<style scoped>
[role="tooltip"] { visibility: hidden; }
.remember-login:has(input:focus-visible) [role="tooltip"] { visibility: visible; }
@media (hover: hover) {
  .remember-login:hover [role="tooltip"] { visibility: visible; }
}
</style>
