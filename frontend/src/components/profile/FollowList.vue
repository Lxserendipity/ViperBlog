<template>
	<div class="h-full w-full">
		<ScrollWrapper :displayScrollbar="displayScrollbar" v-show="type == 'following'">
			<div class="grid gap-5 px-5 pb-5">
				<div
					v-if="targetUserFollowInfo.value.followingList.length === 0"
					class="flex w-full content-center justify-center text-xl text-gray-600"
				>
					您还没有关注任何人~
				</div>
				<div v-for="user in targetUserFollowInfo.value.followingList" :key="user.username">
					<div
						class="overfollow-y-auto flex h-20 w-full cursor-pointer items-center justify-between rounded-xl border-2 border-gray-200/30 bg-white p-5 shadow-lg"
						@click="router.push(`/profile/${user.username}`)"
					>
						<div>
							<span class="text-[19px] text-gray-900">
								{{ user.nickname }}
							</span>
							<div class="w-5"></div>
							<span class="text-sm text-gray-600"> @{{ user.username }} </span>
						</div>
						<button
							type="submit"
							class="focus:shadow:md mt-2 h-8 w-18 transform cursor-pointer rounded-xl bg-[#276FBF] text-[15px] text-white transition duration-250 ease-in-out hover:scale-105 hover:bg-[#1e5390] hover:shadow-lg focus:bg-[#153a64] active:scale-95 disabled:bg-gray-300 disabled:text-gray-800 disabled:hover:scale-100 disabled:hover:shadow-none"
							@click.stop="followingTargetUser(user)"
							:disabled="hasFollowTargetUser(user.username)"
							v-if="user.username != GUInfo.username && !isMyProfile?.value"
						>
							{{ targetFollowDesc(user.username) }}
						</button>
					</div>
				</div>
			</div>
		</ScrollWrapper>
		<ScrollWrapper :displayScrollbar="displayScrollbar" v-show="type == 'followers'">
			<div class="grid gap-5 px-5 pb-5">
				<div
					v-if="targetUserFollowInfo.value.followersList.length === 0"
					class="flex w-full content-center justify-center text-xl text-gray-600"
				>
					您还没有粉丝~
				</div>
				<div v-for="user in targetUserFollowInfo.value.followersList" :key="user.username">
					<div
						class="overfollow-y-auto flex h-20 w-full cursor-pointer items-center justify-between rounded-xl border-2 border-gray-200/30 bg-white p-5 shadow-lg"
						@click="router.push(`/profile/${user.username}`)"
					>
						<div>
							<span class="text-[19px] text-gray-900">
								{{ user.nickname }}
							</span>
							<div class="w-5"></div>
							<span class="text-sm text-gray-600"> @{{ user.username }} </span>
						</div>
						<button
							type="submit"
							class="focus:shadow:md mt-2 h-8 w-18 transform cursor-pointer rounded-xl bg-[#276FBF] text-[15px] text-white transition duration-250 ease-in-out hover:scale-105 hover:bg-[#1e5390] hover:shadow-lg focus:bg-[#153a64] active:scale-95 disabled:bg-gray-300 disabled:text-gray-800 disabled:hover:scale-100 disabled:hover:shadow-none"
							@click.stop="followingTargetUser(user)"
							:disabled="hasFollowTargetUser(user.username)"
							v-if="user.username != GUInfo.username"
						>
							{{ targetFollowDesc(user.username) }}
						</button>
					</div>
				</div>
			</div>
		</ScrollWrapper>
	</div>
</template>

<script setup lang="ts">
import { type Ref } from "vue";
import { useStores } from "../../pinia/Stores";
import type { DataFormat, Follow } from "../../service/UserFollowHandler";
import ScrollWrapper from "../wrappers/ScrollWrapper.vue";
import { useRouter } from "vue-router";
const router = useRouter();
const { GUInfo } = useStores();

const Props = defineProps<{
	targetUserFollowInfo: Ref<DataFormat>;
	displayScrollbar: Ref<boolean>;
	isMyProfile?: Ref<boolean>;
	type: "followers" | "following";
}>();
const hasFollowTargetUser = (targetUsername: string): boolean => {
	if (
		Props.targetUserFollowInfo.value.followingList.some(
			(user: any) => user.username == targetUsername
		)
	) {
		return true;
	} else return false;
};
const targetFollowDesc = (targetUsername: string): string => {
	if (
		Props.targetUserFollowInfo.value.followingList.some(
			(user: any) => user.username == targetUsername
		)
	) {
		return "已关注";
	} else return "+ 关注";
};

const emit = defineEmits<{
	(e: "updateFollow", user: Follow): void;
}>();
async function followingTargetUser(TargetUser: Follow) {
	const res = await GUInfo.followingUser(TargetUser.username);
	if (res) {
		emit("updateFollow", TargetUser);
	}
}
</script>

<style scoped lang="scss"></style>
