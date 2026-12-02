<template>
	<div class="grid w-[29rem] max-w-[calc(100vw-1rem)] grid-cols-1 gap-5 p-8">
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
					autocomplete="email"
					maxlength="50"
					required
					class="cs-form__email w-full rounded-xl border-2 border-gray-300 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-blue-600 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
				/>
			</div>
			<EmailCodeField v-model="code" :email="userInfo.email" purpose="register" />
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
					class="cs-form__email w-full rounded-xl border-2 border-gray-300 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-blue-600 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
				/>
			</div>
			<!-- 密码 -->
			<div>
				<label for="psw" class="block h-7 text-sm font-medium text-gray-700">密码</label>
				<input
					v-model="userInfo.password"
					placeholder="••••••••"
					id="psw"
					autocomplete="new-password"
					aria-describedby="register-password-hint"
					type="password"
					required
					class="cs-form__psw w-full rounded-xl border-2 border-gray-300 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-blue-600 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
				/>
			</div>
			<p id="register-password-hint" class="-mt-3 text-xs text-gray-600">{{ passwordHint }}</p>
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
					class="cs-form__psw w-full rounded-xl border-2 border-gray-300 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-blue-600 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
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
					:disabled="submitting"
					class="focus:shadow:lg h-10 w-full transform cursor-pointer rounded-xl bg-gray-900 text-white transition duration-250 ease-in-out hover:scale-105 hover:bg-gray-800 hover:shadow-xl focus:bg-gray-900 focus:ring-2 focus:ring-gray-900 focus:ring-offset-2 active:scale-95"
				>
					注册
				</button>
			</div>
		</form>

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
import { ref } from "vue";
import { isAxiosError } from "axios";
import { passwordHint, validateInput } from "../../service/UserAuthorization";
import { registerUser } from "../../api/User";
import { useStores } from "../../pinia/Stores";
import { getDeviceId } from "../../service/getDeviceId";
import EmailCodeField from "./EmailCodeField.vue";

const { GUInfo, MBox, AppFlow } = useStores();
const code = ref("");
const submitting = ref(false);
const userInfo = ref({
	email: "",
	username: "",
	password: "",
	passwordAuth: "",
	agreement: false,
});
async function userInfoCheck() {
	if (submitting.value) return;
	const email = userInfo.value.email.trim();
	const checkInfo = validateInput({ ...userInfo.value, email });
	if (checkInfo) {
		MBox.useMsgBox(checkInfo.msgType, checkInfo.Title, checkInfo.Text);
		return;
	}
	if (!/^[0-9]{6}$/.test(code.value)) {
		MBox.useMsgBox("Warning", "请填写验证码", "请输入邮件中的 6 位验证码。");
		return;
	}
	submitting.value = true;
	const verificationCode = code.value;
	const username = userInfo.value.username;
	try {
		const response = await registerUser({
			email,
			code: verificationCode,
			password: userInfo.value.password,
			username,
			deviceId: await getDeviceId(),
		});
		GUInfo.Login(response.data.data);
		AppFlow.toPage("");
		MBox.useMsgBox("Accept", "注册成功", "您好 " + response.data.data.username);
	} catch (error) {
		const response = isAxiosError(error) ? error.response : undefined;
		const messages: Record<number, string> = {
			100102: "请检查注册信息的格式。",
			100103: "该账号已注册，可返回登录。",
			100108: "当前已登录，请刷新页面。",
			100109: "用户名已被使用，请换一个用户名。",
			100110: "邮箱已被使用，可返回登录。",
			100112: passwordHint,
			600104: "验证码无效或已过期，请检查或重新发送。",
		};
		const message = messages[response?.data?.code] ||
			(response?.status === 429 ? "操作过于频繁，请稍后重试。" : "暂时无法注册，请稍后重试。");
		MBox.useMsgBox("Error", "注册未完成", message);
	} finally {
		submitting.value = false;
	}
}
</script>

<style scoped lang="scss"></style>
