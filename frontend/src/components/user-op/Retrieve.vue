<template>
	<div class="grid gap-5 p-8">
		<div>
			<div class="text-xl leading-relaxed font-medium">忘记密码</div>
			<div class="mb-5 w-80 text-sm text-gray-500">
				失之东隅，收之桑榆。完成验证以重置密码。
			</div>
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
			@submit.prevent="userInfoCheck()"
			class="cs-form grid auto-cols-fr grid-cols-1 gap-y-5"
		>
			<!-- 邮箱 -->
			<div>
				<label
					for="email"
					class="block h-7 text-sm font-medium text-gray-700"
					>邮箱</label
				>
				<div class="relative flex w-full items-center">
					<input
						v-model="userInfo.email"
						placeholder="you@example.com"
						type="email"
						id="email"
						required
						class="cs-form__email pr-35S w-100 rounded-xl border border-gray-400 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
					/>
					<button
						type="button"
						class="absolute right-1.5 flex h-[75%] cursor-pointer items-center justify-center rounded-lg bg-gray-900 p-1.5 pt-[7px] text-sm text-white transition duration-150 hover:scale-102 hover:bg-gray-800 hover:shadow-lg active:scale-98 disabled:bg-gray-300 disabled:hover:scale-100 disabled:hover:shadow-none"
						@click="sendCode"
						:disabled="isSendCode"
					>
						{{ sendCodeButtonText }}{{ time }}
					</button>
				</div>
				<!-- 验证码 -->
				<div>
					<input
						v-if="isSendCode"
						v-model="emailVerifyCode"
						placeholder="验证码"
						type="text"
						id="emailVerifyCode"
						required
						class="cs-form__email pr-35S mt-5 w-100 rounded-xl border border-gray-400 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
					/>
				</div>
			</div>
			<!-- 登录按钮 -->
			<div>
				<button
					type="submit"
					class="focus:shadow:lg mt-5 h-10 w-full transform cursor-pointer rounded-xl bg-gray-900 text-white transition duration-250 ease-in-out hover:scale-105 hover:bg-gray-800 hover:shadow-xl focus:bg-gray-900 focus:ring-2 focus:ring-gray-900 focus:ring-offset-2 active:scale-95"
				>
					继续
				</button>
			</div>

			<!-- 登陆注册跳转 -->
		</form>
		<div
			class="relative grid h-4 grid-cols-[1fr_auto_1fr] grid-rows-1 items-center justify-center pt-1.5"
		>
			<hr class="border-t border-gray-300" />
			<span class="flex w-auto justify-center px-3 text-xs text-gray-500"
				>或使用</span
			>
			<hr class="border-t border-gray-300" />
		</div>

		<div class="grid grid-cols-2 gap-3">
			<button
				@click="AppFlow.toPage('Login')"
				type="button"
				class="h-10 cursor-pointer rounded-lg border border-gray-200 transition hover:bg-gray-50"
			>
				登录
			</button>
			<button
				@click="AppFlow.toPage('Register')"
				type="button"
				class="h-10 cursor-pointer rounded-lg border border-gray-200 transition hover:bg-gray-50"
			>
				注册
			</button>
		</div>
	</div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { validateInput } from '../../service/UserAuthorization';
import { sendAuthCode, verifyAuthCode } from '../../api/User.ts';
import { useStores } from '../../pinia/Stores.ts';

const { GUInfo, MBox, AppFlow } = useStores();
const sendCodeButtonText = ref('获取验证码');
const isSendCode = ref(false);
const time = ref();

const userInfo = ref({
	email: '',
});

const emailVerifyCode = ref('');
async function userInfoCheck() {
	//验证码没写，搭了个框架
	const checkInfo = validateInput(userInfo.value);
	if (!checkInfo) {
		console.log(emailVerifyCode.value);
		await verifyAuthCode({
			email: userInfo.value.email,
			verify_code: emailVerifyCode.value,
		})
			.then((response) => {
				GUInfo.isUserRecoveringPassword = true;
				GUInfo.nickname = response.data.data.nickname;
				AppFlow.toPage('ResetPassword');
			})
			.catch((error) => {
				if (error.response.data.code == 600101) {
					MBox.useMsgBox(
						'Error',
						'验证码错误或已过期',
						'请您重新检查邮箱中的验证码'
					);
				}
			});
	} else {
		MBox.useMsgBox(checkInfo.msgType, checkInfo.Title, checkInfo.Text);
	}
}

async function sendCode() {
	const checkInfo = validateInput(userInfo.value);
	if (!checkInfo) {
		await sendAuthCode({ email: userInfo.value.email })
			.then(() => {
				isSendCode.value = true;
				sendCodeButtonText.value = '重新发送';
				let clock = 60;
				time.value = '（' + clock + '）';
				const Timer = setInterval(() => {
					clock--;
					time.value = '（' + clock + '）';
					if (clock === 0) {
						clearInterval(Timer);
						time.value = null;
						sendCodeButtonText.value = '获取验证码';
					}
				}, 1000);
				MBox.useMsgBox('Accept', '验证码已发送', '请查看您的邮箱');
			})
			.catch((error) => {
				if (error.response.data.code == 100106) {
					MBox.useMsgBox(
						'Error',
						'邮箱未注册',
						'请检查邮箱输入是否正确'
					);
				} else {
					MBox.useMsgBox(
						'Error',
						'发送验证码错误',
						'查看后端send_code_handler'
					);
					console.log(error.response);
				}
			});
	} else {
		MBox.useMsgBox(checkInfo.msgType, checkInfo.Title, checkInfo.Text);
	}
}

// function Login
</script>

<style scoped lang="scss"></style>
