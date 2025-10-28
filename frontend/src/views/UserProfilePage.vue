<template>
    <div class="fixed ml-100">{{ scrollRate }}{{ atTheTop }}{{ atTheBottom }}</div>
    <div class="grid grid-cols-1 items-start w-full h-full overflow-y-auto bg-[#EEF0F2]" ref="scrollElement"
        @scroll="updateScroll">
        <!-- 标题 -->
        <div class="bg-[#F4F3EE] w-full h-auto shadow-xl rounded-xl 
                grid grid-cols-1">
            <!-- 背景图片部分 -->
            <div class="w-full h-80 overflow-hidden ">
                <img src=../assets/img/sunset-2739472.jpg class="w-full h-full object-cover" />
            </div>
            <!-- 个人信息 -->
            <div class="grid grid-cols-[25vw_1fr_20vw] gap-5 h-40">
                <div class="relative overflow-visible h-33 w-full mb-10 grid place-items-end">
                    <img src="../assets/img/DSCN1388.JPG" class="cs-title__img absolute rounded-full bg-white w-50 h-50 m-5
                      border-6 border-[#F4F3EE] bottom-0 shadow-lg
                      border-radius object-cover" />
                </div>
                <div class="grid items-center grid-rows-[70px_1fr] gap-3">
                    <div class="grid text-gray-900 text-3xl h-full items-end">{{ userInfo?.nickname }}</div>
                    <div class="grid text-gray-600 h-full items-start">@{{ userInfo?.username }}</div>
                    <!-- <div>{{ userInfo?.lastLoginAt }}</div> -->
                </div>
                <div class="grid items-center grid-rows-[2vh_2vh_3vh] gap-4 h-20 mt-13">
                    <div class="h-10 items-end  cursor-pointer text-[17px] hover:text-blue-900 transition duration-300 ease-in-out"
                        @click="selectedLabel = '关注'">
                        关注：{{ targetUserFollowInfo?.followingNumber }}
                    </div>
                    <div class="h-10 items-end  cursor-pointer text-[17px] hover:text-blue-900 transition duration-500 ease-in-out"
                        @click="selectedLabel = '粉丝'">
                        粉丝：{{ targetUserFollowInfo?.followersNumber }}
                    </div>
                    <button type="submit" class="w-20 h-9 rounded-xl bg-gray-900 text-white cursor-pointer text-[17px]
                                hover:bg-gray-800 active:scale-95 hover:scale-105 transform duration-250 ease-in-out
                                focus:bg-gray-900 focus:ring-2 focus:ring-offset-2 focus:ring-gray-900 transition
                                hover:shadow-lg focus:shadow:md
                                disabled:bg-gray-300 disabled:hover:shadow-none disabled:hover:scale-100"
                        @click="followingTargetUser(targetUsername)" v-if="!isMyProfile"
                        :disabled="targetUserFollowInfo?.followingStatus">
                        {{ targetFollowDesc }}
                    </button>
                </div>
            </div>
        </div>

        <!-- 详细内容面板 -->
        <div class="h-[calc(100vh-40px)] w-full rounded-[100px] grid grid-cols-[18vw_1fr] gap-10 mt-5">
            <!-- 左手部分 -->
            <div class="h-full grid grid-rows-[auto_auto_1fr] grid-cols-1 ml-15 mt-10 w-full gap-10">
                <div class="grid grid-cols-1 text-lg  rounded-xl h-full w-full bg-gray-50 shadow-xl p-[13px]">
                    <div v-for="item in menuItems" :key="item.label">
                        <div v-if="item.condition" class="h-13 w-full flex items-center justify-start text-gray-500
                            rounded-r-xl rounded-l-lg group cursor-pointer
                            hover:text-blue-900 active:text-lg transition duration-500 ease-in-out
                            hover:text-xl hover:border-l-white gap-7 " :class="[
                                'h-[48px] w-[5px]',
                                item.label == selectedLabel ? 'shadow-lg  border-l-white text-gray-900 font-medium bg-white' : ''
                            ]" @click="selectedLabel = item.label">
                            <span :class="[
                                'h-[47px] w-[5px]', item.label == selectedLabel ? ' bg-blue-800 transition rounded-l-2xl shadow-3xl' : ''
                            ]"></span>
                            {{ item.label }}
                        </div>
                    </div>
                </div>
                <div class="grid grid-cols-1 text-lg  rounded-xl h-full w-full bg-gray-50 shadow-xl p-[25px] 
                            transition-opacity duration-300 ease-out" :style="{ opacity: opacity }">
                    <img src="../assets/img/DSCN1388.JPG" class="rounded-full bg-white w-25 h-25 mb-1
                      border-radius object-cover" />
                    <div class="grid items-center grid-rows-2 gap-1">
                        <div class="grid text-gray-900 h-full text-xl items-end">{{ userInfo?.nickname }}</div>
                        <div class="grid text-gray-600 text-sm h-full items-start">@{{ userInfo?.username }}</div>
                        <!-- <div>{{ userInfo?.lastLoginAt }}</div> -->
                    </div>
                    <div class="grid items-center grid-rows-auto gap-1 h-auto mt-2">
                        <div class="h-7 items-end  cursor-pointer text-[17px] hover:text-blue-900 transition duration-300 ease-in-out"
                            @click="selectedLabel = '关注'">
                            关注：{{ targetUserFollowInfo?.followingNumber }}
                        </div>
                        <div class="h-7 items-end  cursor-pointer text-[17px] hover:text-blue-900 transition duration-500 ease-in-out"
                            @click="selectedLabel = '粉丝'">
                            粉丝：{{ targetUserFollowInfo?.followersNumber }}
                        </div>
                        <button type="submit"
                            class="w-18 h-8 mt-2 rounded-xl bg-[#276FBF] text-white cursor-pointer text-[15px]
                                    hover:bg-[#1e5390] active:scale-95 hover:scale-105 transform duration-250 ease-in-out
                                    focus:bg-[#153a64] transition
                                    hover:shadow-lg focus:shadow:md 
                                    disabled:bg-gray-300 disabled:hover:shadow-none disabled:hover:scale-100 disabled:text-gray-800"
                            @click="followingTargetUser(userInfo?.username)" v-if="!isMyProfile"
                            :disabled="targetUserFollowInfo?.followingStatus">
                            {{ targetFollowDesc }}
                        </button>
                    </div>
                </div>
            </div>

            <!-- 显示内容 -->
             <div class = "h-[85vh] py-10 px-3 m-10 rounded-3xl  shadow-xl bg-gray-50">
                <div class="w-auto h-full detail_box"
                :class="childScroll">
                        <component :is="selectedOption" v-bind="componentProps" @updateFollow="updateFollow" />            
                </div>
             </div>
            
        </div>
    </div>
</template>

<script setup lang="ts">
import { useRoute, useRouter } from 'vue-router';
import { computed, onMounted, onUnmounted, ref, watch } from 'vue';
import { getUserDetails } from '../api/User';
import { useStores } from '../pinia/Stores';
import PostList from '../components/profile/PostList.vue';
import FollowList from '../components/profile/FollowList.vue';
import { type Follow, type DataFormat } from '../service/UserFollowHandler'
const { MBox, GUInfo } = useStores();

const route = useRoute()
const router = useRouter()
const targetUsername = ref<string>(Array.isArray(route.params.username) ? route.params.username[0] : route.params.username) // 从地址中获取用户名
const isMyProfile = ref(false)
const isAdmin = ref(false)
const userInfo = ref()
const targetUserFollowInfo = ref<DataFormat>()
const selfFollowInfo = ref<DataFormat>()
const targetFollowDesc = ref("+ 关注")
const selectedLabel = ref("帖子")
const scrollRate = ref(0)
const atTheTop = ref(false)
const atTheBottom = ref(false)
const scrollElement = ref()
const opacity = computed(() => {
    if (scrollRate.value < 0.5) {
        return 0;
    }
    else{
        return (scrollRate.value-0.5)*2
    }
})
const childScroll = ref(computed(()=>{
    if(atTheBottom.value){
        return 'overflow-y-scroll'
    }
    else
    {
        return 'overflow-y-hidden'
    }
}))
const menuItems = ref([
    { label: '帖子', condition: true },
    { label: '关注', condition: true },
    { label: '粉丝', condition: true },
    { label: '个人信息', condition: isMyProfile },
    { label: '用户管理', condition: isAdmin },
]);
const selectedOption = computed(() => {
    switch (selectedLabel.value) {
        case '帖子': return PostList
        case '关注': return FollowList
        case '粉丝': return FollowList
        case '个人信息': return PostList
        case '用户管理': return PostList
    }
})
const componentProps = computed(() => {
    switch (selectedLabel.value) {
        case '帖子':
            return {}
        case '关注':
            return { targetUserFollowInfo: targetUserFollowInfo, selfFollowInfo: selfFollowInfo, type: 'following' }
        case '粉丝':
            return { targetUserFollowInfo: targetUserFollowInfo, selfFollowInfo: selfFollowInfo, type: "followers" }
        case '个人信息':
            return {}
        case '用户管理':
            return {}
        default:
            return {}
    }
})

async function getDetails() {
    targetUsername.value = Array.isArray(route.params.username) ? route.params.username[0] : route.params.username
    isMyProfile.value = false;
    isAdmin.value = false;
    targetFollowDesc.value = "+ 关注";
    // -----------------------------------------------------
    console.log('当前用户信息:', GUInfo.username);
    console.log('目标用户名:', targetUsername.value);
    // ------------------------------------------------------
    if (targetUsername.value == GUInfo.username) {
        isMyProfile.value = true;
    }
    if (GUInfo.role == 'Admin' || GUInfo.role == 'Root') {
        isAdmin.value = true;
    }
    await getUserDetails(targetUsername.value)
        .then(response => {
            userInfo.value = response.data.data;
        })
        .catch(error => {
            console.log(error)
            if (error.response.data.code == 100106) {

                MBox.useMsgBox('Error', '该用户不存在', '请检查用户名')
            }
            else
                MBox.useMsgBox('Error', '获取参数未知错误', '检查后端')
        })

    //查询目标用户关系信息
    targetUserFollowInfo.value = await GUInfo.get_follow(targetUsername.value)
    selfFollowInfo.value = await GUInfo.get_follow(GUInfo.username)
    if (!targetUserFollowInfo.value) {
        router.replace('/Home')
    }
    if (targetUserFollowInfo.value.followingStatus) {
        targetFollowDesc.value = "已关注"
    }

}
async function followingTargetUser(aimUsername: string) {
    const res = await GUInfo.followingUser(aimUsername)
    if (res) {
        targetFollowDesc.value = "已关注"
        targetUserFollowInfo.value!.followingStatus = true
        getDetails()
    }
}
watch(() => GUInfo.isLogin, (newVal) => {
    if (!newVal) {
        router.replace('/Home')
    }
})
watch(() => route.params, () => {
    getDetails(); // 路由变化时刷新
});
function updateScroll(event: any) {
    let clientHeight = scrollElement.value.clientHeight; //浏览器高度
    let scrollHeight = scrollElement.value.scrollHeight;
    let scrollTop = scrollElement.value.scrollTop;

    scrollRate.value = scrollTop / (scrollHeight - clientHeight);
    atTheTop.value = scrollTop === 0;
    atTheBottom.value = scrollTop + clientHeight >= scrollHeight;
}
onMounted(() => {
    getDetails();
})
onUnmounted(() => {
})
function updateFollow(user: Follow) {
    if (targetUserFollowInfo.value) {
        targetUserFollowInfo.value.followingList.unshift(user)
        targetUserFollowInfo.value.followingNumber++;
    }
    else {
        router.replace('/Home')
    }
}
</script>

<style scoped lang='scss'>
@include b(title) {
    @include e(img) {
        box-shadow: 0 -80px 50px 0px rgba(0, 0, 0, 0.156);
        color: #153a64;
    }
}
.detail_box{
    scrollbar-gutter: stable;
}
</style>
