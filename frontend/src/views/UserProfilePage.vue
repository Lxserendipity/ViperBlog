<template>
	<div class="grid h-auto w-full snap-start grid-cols-1 items-start">
		<!-- 标题 -->
		<div class="grid h-full w-full grid-cols-1 rounded-xl bg-[#F4F3EE] shadow-xl">
			<!-- Banner -->
			<div class="profile-banner h-[400px] w-full overflow-hidden">
				<img
					:src="`${resourcesURL}${userInfo.bannerLink}`"
					class="h-full w-full object-cover"
				/>
			</div>
			<!-- 个人信息 -->
			<div class="profile-intro grid h-45 grid-cols-[25vw_1fr_20vw] gap-5">
				<div class="profile-avatar relative mb-10 grid h-33 w-full place-items-end overflow-visible">
					<img
						:src="`${resourcesURL}${userInfo.avatarLink}`"
						class="cs-title__img border-radius absolute bottom-0 m-5 h-50 w-50 rounded-full border-6 border-[#F4F3EE] bg-white object-cover shadow-lg"
					/>
				</div>
				<div class="grid grid-rows-[60px_23px_auto_1fr] items-center gap-3">
					<div
						class="flex min-w-0 flex-wrap items-center gap-x-2 gap-y-1 self-end text-gray-900"
					>
						<span class="max-w-full truncate text-[29px] leading-tight">{{ userInfo?.nickname }}</span>
						<a v-if="userInfo.homepage" :href="userInfo.homepage" target="_blank" rel="noopener noreferrer" class="text-sm underline">个人网站</a>
						<UserTitle :title="userInfo.title" :title-type="userInfo.titleType" />
					</div>
					<div class="grid h-full items-start truncate overflow-hidden text-gray-600">
						@{{ userInfo?.username }}
					</div>
					<div
						class="mt-1 flex h-13 items-start overflow-y-hidden text-start text-gray-800"
					>
						{{ userInfo?.bio }}
					</div>
				</div>
				<div class="mt-10 grid h-20 grid-rows-[2vh_2vh_3vh] items-center gap-4">
					<div
						class="h-10 cursor-pointer items-end text-[17px] transition duration-300 ease-in-out hover:text-blue-900"
						@click="selectedLabel = '关注'"
					>
						关注：{{ targetUserFollowInfo?.followingNumber }}
					</div>
					<div
						class="h-10 cursor-pointer items-end text-[17px] transition duration-500 ease-in-out hover:text-blue-900"
						@click="selectedLabel = '粉丝'"
					>
						粉丝：{{ targetUserFollowInfo?.followersNumber }}
					</div>
					<button
						type="submit"
						class="focus:shadow:md h-9 w-20 transform cursor-pointer rounded-xl bg-gray-900 text-[17px] text-white transition duration-250 ease-in-out hover:scale-105 hover:bg-gray-800 hover:shadow-lg focus:bg-gray-900 focus:ring-2 focus:ring-gray-900 focus:ring-offset-2 active:scale-95 disabled:bg-gray-300 disabled:hover:scale-100 disabled:hover:shadow-none"
						@click="followingTargetUser(targetUsername)"
						v-if="!isMyProfile"
						:disabled="targetUserFollowInfo?.followingStatus"
					>
						{{ targetFollowDesc }}
					</button>
				</div>
			</div>
		</div>

		<!-- 详细内容面板 -->
		<div class="profile-content grid h-screen w-full snap-start grid-cols-[20vw_1fr] gap-5 pt-5">
			<!-- 左手部分 -->
			<div class="profile-sidebar mt-10 ml-15 grid grid-cols-1 grid-rows-[auto_auto_1fr] gap-10">
				<div
					class="grid h-full w-full grid-cols-1 rounded-xl bg-gray-50 p-[13px] text-lg shadow-xl"
				>
					<div v-for="item in menuItems" :key="item.label">
						<div
							v-if="item.condition"
							class="group flex h-13 w-full cursor-pointer items-center justify-start gap-7 overflow-hidden rounded-l-lg rounded-r-xl whitespace-nowrap text-gray-500 transition duration-500 ease-in-out hover:border-l-white hover:text-xl hover:text-blue-900 active:text-lg"
							:class="[
								'h-12 w-[5px]',
								item.label == selectedLabel
									? 'border-l-white bg-white font-medium text-gray-900 shadow-lg'
									: '',
							]"
							@click="selectedLabel = item.label"
						>
							<span
								:class="[
									'h-[47px] w-[5px]',
									item.label == selectedLabel
										? 'shadow-3xl rounded-l-2xl bg-blue-800 transition'
										: '',
								]"
							></span>
							{{ item.label }}
						</div>
					</div>
				</div>
				<div
					class="grid h-full w-full grid-cols-1 rounded-xl bg-gray-50 p-[25px] text-lg shadow-xl transition-opacity duration-300 ease-out"
					:style="{ opacity: opacity }"
				>
					<img
						:src="`${resourcesURL}${userInfo.avatarLink}`"
						class="border-radius mb-1 h-25 w-25 rounded-full bg-white object-cover"
					/>
					<div class="mt-2 ml-1 grid grid-rows-2 items-center gap-1 overflow-hidden">
						<div class="grid h-full items-end text-xl text-gray-900">
							{{ userInfo?.nickname }}
						</div>
						<div class="grid h-full items-start text-sm text-gray-600">
							@{{ userInfo?.username }}
						</div>
						<!-- <div>{{ userInfo?.lastLoginAt }}</div> -->
					</div>
					<div class="mt-4 ml-1 grid h-auto grid-cols-2 items-center gap-3">
						<div class="grid-rows-auto grid h-auto items-center gap-1">
							<div
								class="h-7 cursor-pointer items-end overflow-hidden text-[17px] whitespace-nowrap transition duration-300 ease-in-out hover:text-blue-900"
								@click="selectedLabel = '关注'"
							>
								关注：{{ targetUserFollowInfo?.followingNumber }}
							</div>
							<div
								class="h-7 cursor-pointer items-end overflow-hidden text-[17px] whitespace-nowrap transition duration-500 ease-in-out hover:text-blue-900"
								@click="selectedLabel = '粉丝'"
							>
								粉丝：{{ targetUserFollowInfo?.followersNumber }}
							</div>
						</div>

						<button
							type="submit"
							class="focus:shadow:md h-8 w-18 transform cursor-pointer rounded-xl bg-[#276FBF] text-[15px] text-white transition duration-250 ease-in-out hover:scale-105 hover:bg-[#1e5390] hover:shadow-lg focus:bg-[#153a64] active:scale-95 disabled:bg-gray-300 disabled:text-gray-800 disabled:hover:scale-100 disabled:hover:shadow-none"
							@click="followingTargetUser(userInfo?.username)"
							v-if="!isMyProfile"
							:disabled="targetUserFollowInfo?.followingStatus"
						>
							{{ targetFollowDesc }}
						</button>
					</div>
				</div>
			</div>

			<!-- 显示内容 -->
			<div class="profile-list m-10 overflow-hidden rounded-3xl bg-gray-50 px-3 py-10 shadow-xl">
				<component
					:is="selectedOption"
					v-bind="{ ...componentProps, ...(componentRequired as any) }"
				/>
			</div>
		</div>
	</div>
</template>

<script setup lang="ts">
import { useRoute, useRouter } from "vue-router";
import { computed, onMounted, onUnmounted, ref, watch } from "vue";
import { getUserDetails } from "../api/User";
import { useStores } from "../pinia/Stores";
import ArticleList from "../components/profile/ArticleList.vue";
import UserTitle from "../components/profile/UserTitle.vue";
import type { UserTitle as TitleData } from "../api/Admin";
import FollowList from "../components/profile/FollowList.vue";
import type { Follow, DataFormat } from "../service/UserFollowHandler";
import UserDetailsHandler from "../components/profile/UserDetailsHandler.vue";
const { MBox, GUInfo, AppFlow } = useStores();

const route = useRoute();
const router = useRouter();
const targetUsername = ref<string>(
	Array.isArray(route.params.username) ? route.params.username[0] : route.params.username
); // 从地址中获取用户名
const isMyProfile = ref(false);
const isAdmin = ref(false);
const userInfo = ref({
	bannerLink: `/Resources/user/default/banner/Default.png`,
	avatarLink: `/Resources/user/default/avatar/DefaultUserAvatar.png`,
	nickname: "......",
	username: "......",
	bio: "",
	homepage: null as string | null,
	title: null as TitleData["title"],
	titleType: "normal" as TitleData["titleType"],
});

const targetUserFollowInfo = ref<DataFormat>();
const selfFollowInfo = ref<DataFormat>();
const targetFollowDesc = ref("+ 关注");
const selectedLabel = ref("帖子");
const resourcesURL = import.meta.env.VITE_RESOURCES_URL;
const displayScrollbar = ref(false);

const opacity = computed(() => {
	if (AppFlow.scrollRate < 0.5) {
		return 0;
	} else {
		return (AppFlow.scrollRate - 0.5) * 2;
	}
});

const menuItems = ref([
	{ label: "帖子", condition: true },
	{ label: "关注", condition: true },
	{ label: "粉丝", condition: true },
	{ label: "个人信息", condition: isMyProfile },
	{ label: "用户管理", condition: isAdmin },
]);

const selectedOption = computed(() => {
	switch (selectedLabel.value) {
		case "帖子":
			return ArticleList;
		case "关注":
			return FollowList;
		case "粉丝":
			return FollowList;
		case "个人信息":
			return UserDetailsHandler;
		case "用户管理":
			return UserDetailsHandler;
	}
	return ArticleList;
});
const componentProps = computed(() => {
	switch (selectedLabel.value) {
		case "帖子":
			return {
				targetUsername: targetUsername.value,
				isMyProfile: isMyProfile.value,
				isAdmin: isAdmin.value,
			};
		case "关注":
			return {
				targetUserFollowInfo: targetUserFollowInfo,
				isMyProfile: isMyProfile,
				type: "following",
				onUpdateFollow: updateFollowHandler,
			};
		case "粉丝":
			return {
				targetUserFollowInfo: targetUserFollowInfo,
				type: "followers",
				onUpdateFollow: updateFollowHandler,
			};
		case "个人信息":
			return { userInfo: userInfo, isMyProfile: isMyProfile };
		//暂时没写
		case "用户管理":
			return { userInfo: userInfo, isMyProfile: isMyProfile };
		default:
			return {};
	}
});
const componentRequired = { displayScrollbar: displayScrollbar };

async function getDetails() {
	console.log(`${resourcesURL}/${userInfo.value.avatarLink}`);
	targetUsername.value = Array.isArray(route.params.username)
		? route.params.username[0]
		: route.params.username;
	isMyProfile.value = false;
	isAdmin.value = false;
	targetFollowDesc.value = "+ 关注";
	// -----------------------------------------------------
	console.log("当前用户信息:", GUInfo.username);
	console.log("目标用户名:", targetUsername.value);
	// ------------------------------------------------------
	if (targetUsername.value == GUInfo.username) {
		isMyProfile.value = true;
	}
	await getUserDetails(targetUsername.value)
		.then((response) => {
			userInfo.value = response.data.data;
			isAdmin.value = GUInfo.permissionLevel >= 50 && response.data.data.canManage;
		})
		.catch((error) => {
			console.log(error);
			if (error.response.data.code == 100106) {
				MBox.useMsgBox("Error", "该用户不存在", "请检查用户名");
			} else MBox.useMsgBox("Error", "获取参数未知错误", "检查后端");
		});

	//查询目标用户关系信息
	targetUserFollowInfo.value = await GUInfo.get_follow(targetUsername.value);
	selfFollowInfo.value = await GUInfo.get_follow(GUInfo.username);
	if (!targetUserFollowInfo.value) {
		router.replace("/Home");
	}
	if (targetUserFollowInfo.value.followingStatus) {
		targetFollowDesc.value = "已关注";
	}
}
async function followingTargetUser(aimUsername: string) {
	const res = await GUInfo.followingUser(aimUsername);
	if (res) {
		targetFollowDesc.value = "已关注";
		targetUserFollowInfo.value!.followingStatus = true;
		getDetails();
	}
}
watch(
	() => AppFlow.scrollRate,
	(newVal) => {
		displayScrollbar.value = newVal >= 0.98 ? true : false;
	}
);
watch(
	() => AppFlow.scrollTop,
	(newVal) => {
		if (newVal >= 570) {
			AppFlow.switchTopBar = true;
		} else {
			AppFlow.switchTopBar = false;
		}
	}
);
watch(
	() => GUInfo.isLogin,
	(newVal) => {
		if (!newVal) {
			router.replace("/Home");
		}
	}
);
watch(
	() => route.params,
	() => {
		getDetails(); // 路由变化时刷新
	}
);

onMounted(() => {
	getDetails();
});
onUnmounted(() => {});
defineEmits(["updateFollow"]);
function updateFollowHandler(user: Follow) {
	if (targetUserFollowInfo.value) {
		targetUserFollowInfo.value.followingList.unshift(user);
		targetUserFollowInfo.value.followingNumber++;
	} else {
		router.replace("/Home");
	}
}
</script>

<style scoped lang="scss">
@media (max-width: 900px), (pointer: coarse) {
	.profile-banner { height: clamp(9rem, 31vw, 16rem); }
	.profile-intro { height: auto; padding: 0.75rem; grid-template-columns: 4rem minmax(0, 1fr); gap: 0.75rem; }
	.profile-intro > :last-child { grid-column: 1 / -1; margin: 0; height: auto; grid-template-rows: auto; grid-template-columns: repeat(3, minmax(0, max-content)); }
	.profile-avatar { height: 5rem; margin: 0; }
	.profile-avatar img { position: static; margin: 0; width: 4rem; height: 4rem; border-width: 3px; }
	.profile-content { height: auto; grid-template-columns: minmax(0, 1fr); gap: 0.75rem; }
	.profile-sidebar { margin: 0 0.75rem; gap: 0.75rem; }
	.profile-list { margin: 0.75rem; padding-block: 1rem; }
}

@include b(title) {
	@include e(img) {
		box-shadow: 0 -80px 50px 0px rgba(0, 0, 0, 0.156);
		color: #153a64;
	}
}
</style>
