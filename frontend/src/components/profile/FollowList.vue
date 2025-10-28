<template>
    <div class="h-fit w-full px-8 pt-0 ">
        <div v-if="type == 'following'" class="grid gap-5">
            <div v-for="user in targetUserFollowInfo.value.followingList" :key="user.username">
                <div class="h-20 w-full overfollow-y-auto flex items-center justify-between p-5 
                                rounded-xl bg-white shadow-xl">
                    <div>
                        <span class="text-[19px] text-gray-900">
                            {{ user.nickname }}
                        </span>
                        <div class="w-5"></div>
                        <span class="text-sm text-gray-600">
                            @{{ user.username }}
                        </span>
                    </div>
                    <button type="submit"
                        class="w-18 h-8 mt-2 rounded-xl bg-[#276FBF] text-white cursor-pointer text-[15px]
                                    hover:bg-[#1e5390] active:scale-95 hover:scale-105 transform duration-250 ease-in-out
                                    focus:bg-[#153a64] transition
                                    hover:shadow-lg focus:shadow:md 
                                    disabled:bg-gray-300 disabled:hover:shadow-none disabled:hover:scale-100 disabled:text-gray-800"
                        @click="followingTargetUser(user)" :disabled="hasFollowTargetUser(user.username)"
                        v-if="user.username != GUInfo.username">
                        {{ targetFollowDesc(user.username) }}
                    </button>

                </div>
            </div>
        </div>
        <div v-if="type == 'followers'" class="grid gap-5">
            <div v-for="user in targetUserFollowInfo.value.followersList" :key="user.username">
                <div class="h-20 w-full overfollow-y-auto flex items-center justify-between p-5 
                                rounded-xl bg-white shadow-xl">
                    <div>
                        <span class="text-[19px] text-gray-900">
                            {{ user.nickname }}
                        </span>
                        <div class="w-5"></div>
                        <span class="text-sm text-gray-600">
                            @{{ user.username }}
                        </span>
                    </div>
                    <button type="submit"
                        class="w-18 h-8 mt-2 rounded-xl bg-[#276FBF] text-white cursor-pointer text-[15px]
                                    hover:bg-[#1e5390] active:scale-95 hover:scale-105 transform duration-250 ease-in-out
                                    focus:bg-[#153a64] transition
                                    hover:shadow-lg focus:shadow:md 
                                    disabled:bg-gray-300 disabled:hover:shadow-none disabled:hover:scale-100 disabled:text-gray-800"
                        @click="followingTargetUser(user)" :disabled="hasFollowTargetUser(user.username)"
                        v-if="user.username != GUInfo.username">
                        {{ targetFollowDesc(user.username) }}
                    </button>

                </div>
            </div>
        </div>
    </div>
    <!-- <div class="cursor-pointer" v-if="isAdmin">用户管理</div> -->


</template>

<script setup lang="ts">
import { computed, type Ref } from 'vue';
import { useStores } from '../../pinia/Stores';
import type { DataFormat, Follow } from '../../service/UserFollowHandler';

const { GUInfo } = useStores()

const Props = defineProps<{
    targetUserFollowInfo: Ref<DataFormat>,
    selfUserFollowInfo: Ref<DataFormat>,
    type: 'followers' | 'following'
}>()
const hasFollowTargetUser = (targetUsername: string): boolean => {
    if (Props.targetUserFollowInfo.value.followingList.some((user: any) => (user.username == targetUsername))) {
        return true;
    }
    else return false;
}
const targetFollowDesc = (targetUsername: string): string => {
    if (Props.targetUserFollowInfo.value.followingList.some((user: any) => (user.username == targetUsername))) {
        return '已关注';
    }
    else return '+ 关注';
}
const emit = defineEmits<{
    (e: 'updateFollow', user: Follow): void
}>()
async function followingTargetUser(TargetUser: Follow) {
    const res = await GUInfo.followingUser(TargetUser.username)
    if (res) {
        emit('updateFollow', TargetUser)
    }
}
</script>


<style scoped lang='scss'></style>
