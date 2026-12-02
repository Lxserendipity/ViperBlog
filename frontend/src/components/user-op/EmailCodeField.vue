<template>
	<div>
		<label :for="`email-code-${purpose}`" class="block h-7 text-sm font-medium text-gray-700">邮箱验证码</label>
		<div class="flex gap-2">
			<input
				:id="`email-code-${purpose}`"
				v-model.trim="code"
				inputmode="numeric"
				autocomplete="one-time-code"
				placeholder="6 位验证码"
				maxlength="6"
				required
				class="min-w-0 flex-1 rounded-xl border-2 border-gray-300 px-3.5 py-2.5 text-gray-900 focus:border-blue-600 focus:outline-none"
			/>
			<button
				type="button"
				:disabled="sending || remaining > 0"
				class="shrink-0 rounded-xl border border-gray-200 px-3 text-sm hover:bg-gray-50 disabled:cursor-default disabled:text-gray-400"
				@click="send"
			>
				{{ remaining > 0 ? `${remaining} 秒后重发` : sending ? "发送中…" : "发送验证码" }}
			</button>
		</div>
		<p v-if="notice" role="status" class="mt-2 text-sm text-gray-500">{{ notice }}</p>
	</div>
</template>

<script setup lang="ts">
import { onUnmounted, ref, watch } from "vue";
import { isAxiosError } from "axios";
import { sendAuthCode, type EmailCodePurpose } from "../../api/User";
import { validateEmail } from "../../service/UserAuthorization";

const props = defineProps<{ email: string; purpose: EmailCodePurpose }>();
const code = defineModel<string>({ required: true });
const sending = ref(false);
const remaining = ref(0);
const notice = ref("");
let timer: number | undefined;
let active = true;

watch(() => props.email, () => {
	code.value = "";
	notice.value = "";
});

onUnmounted(() => {
	active = false;
	window.clearInterval(timer);
});

function countdown(seconds: number) {
	window.clearInterval(timer);
	const until = Date.now() + seconds * 1000;
	remaining.value = seconds;
	timer = window.setInterval(() => {
		remaining.value = Math.max(0, Math.ceil((until - Date.now()) / 1000));
		if (!remaining.value) window.clearInterval(timer);
	}, 1000);
}

async function send() {
	const email = props.email.trim();
	const error = validateEmail(email);
	if (error) {
		notice.value = error;
		return;
	}
	sending.value = true;
	notice.value = "";
	try {
		const { data } = await sendAuthCode(email, props.purpose);
		if (!active || email !== props.email.trim()) return;
		const eligibility = { register: "注册验证码仅发给尚未注册的邮箱", login: "登录验证码仅发给已注册的邮箱", reset: "找回密码验证码仅发给已验证的账号邮箱" };
		notice.value = `${eligibility[props.purpose]}。请查看收件箱或垃圾邮件。验证码自签发起 ${data.data.expiresIn / 60} 分钟内有效。`;
		countdown(data.data.resendAfter);
	} catch (error) {
		if (!active || email !== props.email.trim()) return;
		const response = isAxiosError(error) ? error.response : undefined;
		if (props.purpose === "register" && response?.data?.code === 100110) {
			notice.value = "该邮箱已注册，请直接登录。忘记密码可通过邮箱找回。";
		} else if (response?.status === 429) {
			const retry = Number(response.headers["retry-after"]);
			countdown(retry > 0 ? retry : 60);
			notice.value = `请求过于频繁，请在 ${remaining.value} 秒后重试。`;
		} else {
			notice.value = response?.status === 400 ? "请检查邮箱格式。" : "暂时无法发送验证码，请稍后重试。";
		}
	} finally {
		sending.value = false;
	}
}
</script>
