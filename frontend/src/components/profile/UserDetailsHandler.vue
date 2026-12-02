<template>
	<ScrollWrapper
		:displayScrollbar="displayScrollbar"
		class="h-full"
		@click="clickPosition = null"
	>
		<div class="mx-3 my-5 grid min-w-0 gap-5 sm:mx-10 sm:gap-10">
			<div
				class="grid min-w-0 gap-4 rounded-2xl border-2 border-gray-200/30 bg-white p-4 shadow-lg sm:grid-cols-[80px_2px_minmax(0,1fr)] sm:gap-10 sm:p-8"
			>
				<div class="flex place-items-center text-xl">账户信息</div>
				<div class="hidden border-l border-gray-300 sm:block"></div>
				<div class="account-fields grid min-w-0 gap-3 text-[17px] font-medium">
					<div class="grid grid-cols-[130px_auto_1fr] items-center">
						昵称：
						<div @click.stop @click="clickPosition = 'nickname'" class="font-normal">
							<div
								v-show="clickPosition != 'nickname'"
								class="cursor-pointer hover:text-blue-800"
							>
								{{ userInfo.value.nickname }}
							</div>
							<div v-show="clickPosition == 'nickname'" class="flex">
								<input
									class="w-auto rounded-xl border-2 border-gray-500/30 px-3 py-0.5 shadow-lg hover:border-gray-800"
									v-model="newNickname"
								/>
								<button
									class="mx-5 w-17 transform rounded-lg bg-[#276FBF] px-4 py-0.5 text-white shadow-lg transition duration-250 ease-in-out hover:scale-103 hover:bg-[#1e5390] focus:bg-[#153a64] active:scale-97"
									@click="
										(updateUser({ nickname: newNickname }),
										(GUInfo.nickname = newNickname))
									"
								>
									提交
								</button>
							</div>
						</div>
					</div>
					<div class="grid grid-cols-[130px_1fr]">
						用户名：
						<div class="font-normal">@{{ userInfo.value.username }}</div>
					</div>
					<div class="grid grid-cols-[130px_1fr]">
						邮箱：
						<div class="font-normal">
							{{ userInfo.value.email }}
						</div>
					</div>
					<div class="grid grid-cols-[130px_1fr]">
						头像：
						<div>
							<span
								@click="displayUploadAvatar = true"
								class="cursor-pointer font-normal hover:text-blue-800"
							>
								更换头像
							</span>
						</div>
					</div>
					<div class="grid grid-cols-[130px_1fr]">
						横幅：
						<div>
							<span
								@click="displayUploadBanner = true"
								class="cursor-pointer font-normal hover:text-blue-800"
							>
								更换横幅
							</span>
						</div>
					</div>
					<div class="grid grid-cols-[130px_1fr]">
						密码：
						<div>
							<span
								@click="AppFlow.toPage('TwoFactorAuth', 'ResetPassword')"
								class="cursor-pointer font-normal hover:text-blue-800"
							>
								修改密码
							</span>
							<button
								v-if="GUInfo.isLogin && GUInfo.username === userInfo.value.username"
								type="button"
								aria-haspopup="dialog"
								class="mt-2 block cursor-pointer font-normal text-red-700 underline underline-offset-4 hover:text-red-800"
								@click="AppFlow.toPage('CloseAccount')"
							>注销账号</button>
						</div>
					</div>
				</div>
			</div>

			<div
				class="grid grid-cols-[80px_2px_1fr] gap-10 rounded-2xl border-2 border-gray-200/30 bg-white p-8 shadow-lg"
			>
				<div class="flex w-full place-items-center text-xl">详细信息</div>
				<div class="border-l border-gray-300"></div>
				<div class="grid gap-3 text-[17px] font-medium">
					<div class="grid grid-cols-[130px_1fr]">
						最近登录时间：
						<div class="font-normal">
							{{ userInfo.value.lastLoginAt }}
						</div>
					</div>
					<div class="grid grid-cols-[130px_auto_1fr] items-center">
						个性签名：
						<div
							@click.stop="clickPosition = null"
							@click="clickPosition = 'bio'"
							class="font-normal"
						>
							<div
								v-show="clickPosition != 'bio'"
								class="cursor-pointer hover:text-blue-800"
							>
								{{ userInfo.value.bio }}
							</div>
							<div v-show="clickPosition == 'bio'" class="flex h-full items-center">
								<textarea
									v-model="newBio"
									class="h-[15vh] w-[20vw] rounded-xl border-2 border-gray-500/30 p-2 text-sm shadow-lg hover:border-gray-800"
								/>
								<button
									class="ml-5 h-8 w-17 transform rounded-lg bg-[#276FBF] px-4 py-0.5 text-white shadow-lg transition duration-250 ease-in-out hover:scale-103 hover:bg-[#1e5390] focus:bg-[#153a64] active:scale-97"
									@click="updateUser({ bio: newBio })"
								>
									提交
								</button>
							</div>
						</div>
					</div>
					<div class="grid grid-cols-[130px_auto_1fr] items-center">
						生日：
						<div @click.stop @click="clickPosition = 'birthday'" class="font-normal">
							<div
								v-show="clickPosition != 'birthday'"
								class="cursor-pointer hover:text-blue-800"
							>
								<div v-if="userInfo?.value.birthday">
									{{ userInfo?.value.birthday }}
								</div>
								<div v-else>未知</div>
							</div>
							<div v-show="clickPosition == 'birthday'" class="flex">
								<div
									class="w-auto rounded-xl border-2 border-gray-500/30 px-1 py-px shadow-lg hover:border-gray-800"
								>
									<BrithdayInput
										@updateBirthday="updateBirthday"
										:submit="clickBirthday"
									>
									</BrithdayInput>
								</div>
								<button
									class="mx-5 w-17 transform rounded-lg bg-[#276FBF] px-4 py-0.5 text-white shadow-lg transition duration-250 ease-in-out hover:scale-103 hover:bg-[#1e5390] focus:bg-[#153a64] active:scale-97"
									@click="clickBirthday = true"
								>
									提交
								</button>
							</div>
						</div>
					</div>
					<div class="grid grid-cols-[130px_auto_1fr]">
						地区：
						<div class="w-full cursor-pointer font-normal" @click.stop>
							<div
								class="h-auto w-auto hover:text-blue-800"
								@click="clickPosition = 'locality'"
								ref="localityPosition"
							>
								<div v-if="userInfo?.value.locality">
									{{ userInfo?.value.locality }}
								</div>
								<div v-else>未知</div>
							</div>
							<div
								v-show="clickPosition == 'locality'"
								class="fixed h-[45vh] w-[25vw] overflow-x-hidden rounded-xl shadow-2xl"
								:style="{
									top: `${cityBoxTop}px`,
									left: `${cityBoxLeft}px`,
									bottom: '0',
								}"
							>
								<CitySelect @updateLocality="updateLocalityHandler" />
							</div>
						</div>
					</div>
				</div>
			</div>
		</div>
		<div class="grid w-full place-items-center text-gray-500">*点击对应项目以修改个人信息</div>
		<div v-if="displayUploadBanner">
			<UploadImg
				:is-fixed="true"
				:width-rate="3"
				:height-rate="1"
				@accept="updateBanner"
				@close="displayUploadBanner = false"
			></UploadImg>
		</div>
		<div v-if="displayUploadAvatar">
			<UploadImg
				:is-fixed="true"
				:width-rate="1"
				:height-rate="1"
				@accept="updateAvatar"
				@close="displayUploadAvatar = false"
			></UploadImg>
		</div>
	</ScrollWrapper>
</template>

<script setup lang="ts">
import { onMounted, onUnmounted, ref, watch, type Ref } from "vue";
import { useStores } from "../../pinia/Stores";
import CitySelect from "../pop-up/CitySelect.vue";
import ScrollWrapper from "../wrappers/ScrollWrapper.vue";
import BrithdayInput from "../wrappers/BrithdayInput.vue";
import { blobToUniquePng } from "../../service/FileSave";
import { uploadFile } from "../../api/OtherServer.ts";
import UploadImg from "../pop-up/UploadImg.vue";
const { AppFlow, GUInfo, MBox } = useStores();
const clickPosition = ref();
const localityPosition = ref<HTMLElement | null>();
const newNickname = ref("");
const newBio = ref("");
const cityBoxTop = ref();
const cityBoxLeft = ref();
const clickBirthday = ref(false);
const Props = defineProps<{
	userInfo: Ref;
	displayScrollbar: Ref<boolean>;
	isMyProfile: Ref<boolean>;
}>();
const displayUploadBanner = ref(false);
const displayUploadAvatar = ref(false);

async function updateBanner(img: Blob) {
	try {
		const pngFile = blobToUniquePng(img);
		const formData = new FormData();
		formData.append("files", pngFile);
		formData.append("resource", "user");
		formData.append("objectId", Props.userInfo.value.username);
		formData.append("subType", "banner");

		const response = await uploadFile(formData);
		const urls = response.data.data.urls;
		await updateUser({ bannerLink: urls[0] });
	} catch (err: any) {
		const code = err?.response?.data?.code;
		if (code === 700100) {
			MBox.useMsgBox("Error", "上传失败", "上传参数缺失");
		} else if (code === 700101) {
			MBox.useMsgBox("Error", "上传失败", "未知错误，请联系管理员");
		} else {
			MBox.useMsgBox("Error", "上传失败", err?.response?.data?.message || "请联系管理员");
		}
	}
}
async function updateAvatar(img: Blob) {
	try {
		const pngFile = blobToUniquePng(img);
		const formData = new FormData();
		formData.append("files", pngFile);
		formData.append("resource", "user");
		formData.append("objectId", Props.userInfo.value.username);
		formData.append("subType", "avatar");

		const response = await uploadFile(formData);
		const urls = response.data.data.urls;
		await updateUser({ avatarLink: urls[0] });
		GUInfo.avatarLink = urls[0];
	} catch (err: any) {
		const code = err?.response?.data?.code;
		if (code === 700100) {
			MBox.useMsgBox("Error", "上传失败", "上传参数缺失");
		} else if (code === 700101) {
			MBox.useMsgBox("Error", "上传失败", "未知错误，请联系管理员");
		} else {
			MBox.useMsgBox("Error", "上传失败", err?.response?.data?.message || "请联系管理员");
		}
	}
}
async function updateUser(data: object) {
	const res = await GUInfo.updateUserInfo(Props.userInfo.value.username, data);
	if (res) {
		Props.userInfo.value = { ...Props.userInfo.value, ...data };
		clickPosition.value = null;

		return true;
	}
	return false;
}
async function updateLocalityHandler(locality: string) {
	const res = await updateUser({ locality: locality });
	if (res) {
		clickPosition.value = null;
		Props.userInfo.value.locality = locality;
		updateCityBoxPosition();
	}
}
async function updateBirthday(birthday: string) {
	const res = await updateUser({ birthday: birthday });
	if (res) {
		clickPosition.value = null;
		Props.userInfo.value.birthday = birthday;
	}
	clickBirthday.value = false;
}
watch(
	() => Props.userInfo,
	(val) => {
		if (val) {
			newNickname.value = val.value.nickname ?? "";
			newBio.value = val.value.bio ?? "";
		}
	},
	{ immediate: true }
);
function updateCityBoxPosition() {
	const rect = localityPosition?.value?.getBoundingClientRect();
	if (rect) {
		cityBoxTop.value = rect.top + window.scrollY - 200;
		cityBoxLeft.value = rect.left + window.scrollX + rect.width + 30;
		console.log(rect.width);
	}
}
watch(
	() => AppFlow.scrollRate,
	() => {
		updateCityBoxPosition();
	}
);
onMounted(() => {
	updateCityBoxPosition();
	addEventListener("resize", updateCityBoxPosition);
});
onUnmounted(() => {
	removeEventListener("resize", updateCityBoxPosition);
});
</script>

<style scoped lang="scss">
@media (width < 640px) {
	.account-fields > div {
		grid-template-columns: 6rem minmax(0, 1fr);
		overflow-wrap: anywhere;
	}
}
</style>
