<template>
	<div class="grid w-full place-items-center">
		<transition name="login_register_button">
			<div
				v-if="loginRegisterBox"
				class="cs-opButton grid h-9.5 w-31 grid-cols-2 grid-rows-1 gap-0 rounded-[18px] border-2 border-[#1D1E2C] text-gray-800"
				:style="opButtonStyle"
			>
				<div
					class="grid cursor-pointer place-items-center rounded-l-[18px] text-[16px] transition duration-300"
					@click="toPage('Login')"
					:style="loginButtonStyle"
					@mouseenter="switchOpButtonStyle(false, false)"
				>
					登录
				</div>
				<div
					class="cs-register_button grid cursor-pointer place-items-center text-[16px] transition duration-300"
					@click="toPage('Register')"
					@mouseenter="switchOpButtonStyle(true, false)"
					@mouseleave="switchOpButtonStyle(false, true)"
					:style="registerButtonStyle"
				>
					注册
				</div>
			</div>
		</transition>
		<div
			@mouseenter="dropDownShow = true"
			@mouseleave="dropDownShow = false"
			class="relative top-0 flex w-auto justify-center"
			@click="bottomClick()"
		>
			<transition name="Account_box">
				<div
					v-if="accountBox"
					class="cs-account flex h-11 w-auto cursor-pointer items-center gap-2 rounded-4xl bg-[#E5E5E599] p-2 pr-4 pl-4 text-black opacity-90 transition duration-500 hover:bg-[#E5e5e5] hover:opacity-100"
				>
					<img
						:src="`${resourcesURL}${GUInfo.avatarLink}`"
						class="h-7 w-7 rounded-2xl object-cover"
					/>
					<div class="max-w-30 truncate overflow-hidden rounded-r-2xl pr-0.5 pl-0.5">
						{{ GUInfo.nickname }}
					</div>
				</div>
			</transition>

			<!-- dropdown外透明边框 -->
			<transition name="dropDown" appear>
				<div class="fixed top-13 z-9 h-auto w-55" v-show="dropDownShow && !dropDownPrevent">
					<div
						class="cs-account__dropDown grid-cols-1fr mt-4 grid place-items-center rounded-xl bg-white p-4 shadow-xl"
					>
						<img
							:src="`${resourcesURL}${GUInfo.avatarLink}`"
							class="h-18 w-18 rounded-[100px] border-2 border-[#FCA311] object-cover"
						/>
						<div class="mt-2 flex text-center text-lg">
							{{ GUInfo.nickname }}
						</div>
						<hr class="mt-2 mb-2 w-46 border border-gray-200" />
						<div class="cursor-pointer" @click="toRoute(`/Profile/${GUInfo.username}`)">
							个人中心
						</div>
						<hr class="mt-2 mb-2 w-46 border border-gray-200" />
						<div
							v-if="GUInfo.permissionLevel >= 50"
							class="cursor-pointer"
							@click="toRoute(`/Profile/${GUInfo.username}`)"
						>
							管理员面板
						</div>
						<hr
							v-if="GUInfo.permissionLevel >= 50"
							class="mt-2 mb-2 w-46 border border-gray-200"
						/>
						<div @click="GUInfo.Logout()" class="cursor-pointer text-red-600">登出</div>
					</div>
				</div>
			</transition>
		</div>
	</div>
</template>

<script setup lang="ts">
import { ref, watch } from "vue";
import { useStores } from "../../pinia/Stores.ts";
import { useRoute, useRouter } from "vue-router";

const resourcesURL = import.meta.env.VITE_RESOURCES_URL;
const dropDownShow = ref(false);
const { GUInfo, MBox, AppFlow } = useStores();
const route = useRoute();
const router = useRouter();
const Props = defineProps<{
	dropDownPrevent?: boolean;
}>();

function toPage(Page: string) {
	AppFlow.$patch((state) => {
		state.whichUserOp = Page;
		MBox.closeMsgBox();
	});
}

function toRoute(aimRoute: string) {
	router.push(aimRoute);
}
function bottomClick() {
	if (Props.dropDownPrevent) {
		toRoute(`/Profile/${GUInfo.username}`);
	}
}
const loginRegisterBox = ref(false);
const accountBox = ref(false);
let Timer: number | undefined;
function authTransitioning() {
	if (GUInfo.isLogin) {
		loginRegisterBox.value = false;
		accountBox.value = false;
		clearTimeout(Timer);
		Timer = setTimeout(() => {
			accountBox.value = true;
		}, 300);
	} else {
		dropDownShow.value = false;
		accountBox.value = false;
		clearTimeout(Timer);
		Timer = setTimeout(() => {
			loginRegisterBox.value = true;
		}, 300);
	}
}

//如果路由守卫判断完登陆状态，会将AppFlow.isReady=true,这时候第一次更新
watch(
	() => AppFlow.isReady,
	() => {
		if (AppFlow.isReady) authTransitioning();
	}
);
//只有登陆状态变了才更新
watch(
	() => GUInfo.isLogin,
	() => {
		authTransitioning();
	}
);

watch(
	() => route.fullPath,
	() => {
		dropDownShow.value = false;
	}
);
const opButtonStyle = ref("");
const loginButtonStyle = ref("color:white");
const registerButtonStyle = ref("color:black");

let switchTimer: number | undefined;
function switchOpButtonStyle(is_switch: boolean, delay: boolean) {
	if (is_switch) {
		clearTimeout(switchTimer);
		opButtonStyle.value = "background-position: left";
		loginButtonStyle.value = "color:black";
		registerButtonStyle.value = "color:white";
	} else {
		if (delay) {
			switchTimer = setTimeout(() => {
				opButtonStyle.value = "";
				loginButtonStyle.value = "color:white";
				registerButtonStyle.value = "color:black";
			}, 800);
		} else {
			clearTimeout(switchTimer);
			opButtonStyle.value = "";
			loginButtonStyle.value = "color:white";
			registerButtonStyle.value = "color:black";
		}
	}
}
</script>

<style scoped lang="scss">
@include b(account) {
	box-shadow: 0 0 10px #eae9e99f;

	@include e(dropDown) {
		box-shadow: 0 0 10px #8b8b8b73;
		// background-color: aqua;
	}
}

@include b(opButton) {
	box-shadow: 0px 0px 15px #a7a7a750;
	background: linear-gradient(
		to right,
		#ffffff 0%,
		#ffffff 12.5%,
		#1d1e2c 12.5%,
		#1d1e2c 87.5%,
		#ffffff 87.5%,
		#ffffff 100%
	);
	background-size: 400% 100%;
	background-position: right;
	transition: background-position 0.5s ease-in-out;
}

.dropDown-enter-from,
.dropDown-leave-to {
	opacity: 0;
}

.dropDown-enter-active,
.dropDown-leave-active {
	transition: opacity 0.3s ease-in-out;
}

.dropDown-enter-to,
.dropDown-leave-from {
	opacity: 1;
}

.login_register_button-enter-from,
.login_register_button-leave-to {
	opacity: 0;
}

.login_register_button-enter-active,
.login_register_button-leave-active {
	transition: opacity 0.3s ease-in-out;
}

.login_register_button-enter-to,
.login_register_button-leave-from {
	opacity: 1;
}

.Account_box-enter-from,
.Account_box-leave-to {
	opacity: 0;
}

.Account_box-enter-active,
.Account_box-leave-active {
	transition: opacity 0.3s ease-in-out;
}

.Account_box-enter-to,
.Account_box-leave-from {
	opacity: 1;
}
</style>
