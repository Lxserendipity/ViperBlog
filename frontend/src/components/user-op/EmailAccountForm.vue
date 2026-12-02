<template>
	<div class="grid w-[29rem] max-w-[calc(100vw-1rem)] gap-5 p-8">
		<h2 class="text-xl font-medium">{{ reset ? "找回密码" : "邮箱验证码登录" }}</h2>
		<p v-if="reset" class="text-sm text-gray-500">
			使用已验证的邮箱找回密码。首次验证旧账号邮箱，请从邮箱验证码登录入口进入。
		</p>
		<form class="grid min-w-0 gap-4" @submit.prevent="submit">
			<label class="grid gap-1 text-sm font-medium text-gray-700">
				邮箱
				<input v-model.trim="email" type="email" maxlength="50" autocomplete="email" required :class="inputClass" @input="needsPassword = false" />
			</label>
			<EmailCodeField v-model="code" :email="email" :purpose="reset ? 'reset' : 'login'" />
			<label v-if="reset || needsPassword" class="grid gap-1 text-sm font-medium text-gray-700">
				{{ reset ? "新密码" : "当前密码" }}
				<input
					v-model="password"
					type="password"
					:autocomplete="reset ? 'new-password' : 'current-password'"
					required
					:class="inputClass"
				/>
			</label>
			<p v-if="reset" class="-mt-2 text-xs text-gray-600">{{ passwordHint }}</p>
			<label v-if="reset" class="grid gap-1 text-sm font-medium text-gray-700">
				确认新密码
				<input v-model="confirmation" type="password" autocomplete="new-password" required :class="inputClass" />
			</label>
			<label v-else class="flex items-center gap-2 text-sm text-gray-700">
				<input v-model="rememberMe" type="checkbox" /> 记住登录
			</label>
			<p v-if="errorText" role="alert" class="text-sm text-red-600">{{ errorText }}</p>
			<button type="submit" :disabled="submitting" class="h-10 rounded-xl bg-gray-900 text-white hover:bg-gray-800 disabled:opacity-60">
				{{ reset ? "重置密码" : "登录" }}
			</button>
		</form>
		<button type="button" class="h-10 rounded-lg border border-gray-200 hover:bg-gray-50" @click="AppFlow.toPage('Login')">
			返回密码登录
		</button>
	</div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { isAxiosError } from "axios";
import { loginWithEmail, resetWithEmail } from "../../api/User";
import { sha256Hex } from "../../service/HashEncode";
import { getDeviceId } from "../../service/getDeviceId";
import { passwordHint, validatePassword } from "../../service/UserAuthorization";
import { useStores } from "../../pinia/Stores";
import EmailCodeField from "./EmailCodeField.vue";

const { AppFlow, GUInfo, MBox } = useStores();
const reset = AppFlow.whichUserOp === "Retrieve";
const inputClass = "w-full min-w-0 rounded-xl border-2 border-gray-300 px-3.5 py-2.5 text-base text-gray-900 focus:border-blue-600 focus:outline-none";
const email = ref("");
const code = ref("");
const password = ref("");
const confirmation = ref("");
const rememberMe = ref(false);
const needsPassword = ref(false);
const submitting = ref(false);
const errorText = ref("");

async function submit() {
	if (submitting.value) return;
	if (!/^[0-9]{6}$/.test(code.value)) {
		errorText.value = "请输入 6 位验证码。";
		return;
	}
	if (reset) {
		const error = validatePassword(password.value);
		if (error || password.value !== confirmation.value) {
			errorText.value = error || "两次输入的密码不一致。";
			return;
		}
	}
	submitting.value = true;
	errorText.value = "";
	const address = email.value;
	const verificationCode = code.value;
	try {
		if (reset) {
			await resetWithEmail({ email: address, code: verificationCode, password: password.value });
			GUInfo.resetGUInfo();
			AppFlow.toPage("Login");
			MBox.useMsgBox("Accept", "密码已重置", "请使用新密码重新登录。");
		} else {
			const passwordHash = needsPassword.value ? await sha256Hex(password.value) : undefined;
			const response = await loginWithEmail({
				email: address, code: verificationCode, deviceId: await getDeviceId(),
				rememberMe: rememberMe.value, password: passwordHash,
			});
			GUInfo.Login(response.data.data);
			AppFlow.toPage("");
			MBox.useMsgBox("Accept", "登录成功", "欢迎回来 " + response.data.data.username);
		}
	} catch (error) {
		const response = isAxiosError(error) ? error.response : undefined;
		switch (response?.data?.code) {
			case 600106:
				needsPassword.value = true;
				errorText.value = "这个账号的邮箱尚未验证，请再输入当前密码。";
				break;
			case 600107: errorText.value = "当前密码不正确。"; break;
			case 600104: errorText.value = "验证码无效或已过期，请检查或重新发送。"; break;
			case 100108: errorText.value = "当前已登录，请刷新页面。"; break;
			case 100112: errorText.value = passwordHint; break;
			case 100102: errorText.value = "请检查填写的邮箱和验证码。"; break;
			default: errorText.value = response?.status === 429 ? "操作过于频繁，请稍后重试。" : "暂时无法完成，请稍后重试。";
		}
	} finally {
		submitting.value = false;
	}
}
</script>
