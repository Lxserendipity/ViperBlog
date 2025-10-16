<template>
    <div class="grid grid-cols-1 items-start w-full h-full">
        <!-- 标题 -->
        <div class="bg-[#F4F3EE] w-full h-auto shadow-xl rounded-xl 
                grid grid-cols-1">
            <!-- 背景图片部分 -->
            <div class="w-full h-80 overflow-hidden ">
                <img src=../assets/img/sunset-2739472.jpg class="w-full h-full object-cover" />
            </div>
            <div class="grid grid-cols-[30vw_1fr]">
                <div class="relative overflow-visible h-33 w-full mb-10 grid place-items-center">
                    <img src="../assets/img/DSCN1388.JPG" class="cs-title__img absolute rounded-full bg-white w-50 h-50 m-5
                      border-6 border-[#F4F3EE] bottom-0 shadow-lg
                      border-radius object-cover" />
                </div>
                <div class="grid items-center grid-rows-2 gap-3">
                    <div class="grid text-gray-900 text-2xl h-full items-end">{{ userInfo?.nickname }}</div>
                    <div class="grid text-gray-600 h-full items-start">@{{ userInfo?.username }}</div>
                    <!-- <div>{{ userInfo?.lastLoginAt }}</div> -->
                </div>
            </div>
        </div>
        <div @click="AppFlow.toPage('TwoFactorAuth')" class="cursor-pointer" v-if="isMyProfile">修改密码</div>

        <div class="cursor-pointer" v-if="isAdmin">用户管理</div>


        <!-- 右半边 -->
        <div class="bg-blue-200 h-auto w-auto rounded-[100px] mr-10 grid">
            y
        </div>
    </div>
</template>

<script setup lang="ts">
import { useRoute, useRouter } from 'vue-router';
import { onMounted, ref, watch } from 'vue';
import { getUserDetails } from '../api/User';
import { useStores } from '../pinia/Stores';
const { MBox, GUInfo, AppFlow } = useStores();

const route = useRoute()
const router = useRouter()
const targetUsername = Array.isArray(route.params.username) ? route.params.username[0] : route.params.username // 从地址中获取用户名
const isMyProfile = ref(false)
const isAdmin = ref(false)
const userInfo = ref()



async function getDetails() {
    console.log('当前用户信息:', GUInfo.username);
    console.log('目标用户名:', targetUsername);
    if (targetUsername == GUInfo.username) {
        isMyProfile.value = true;
    }
    if (GUInfo.character == 'Admin' || GUInfo.character == 'Root') {
        isAdmin.value = true;
    }
    console.log(isAdmin.value, isMyProfile.value)
    await getUserDetails(targetUsername)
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
}
watch(() => GUInfo.isLogin, (newVal) => {
    if (!newVal) {
        router.replace('/Home')
    }
})
onMounted(() => {
    getDetails();
})

</script>

<style scoped lang='scss'>
@include b(title) {
    @include e(img) {
        box-shadow: 0 -80px 50px 0px rgba(0, 0, 0, 0.156);
    }
}
</style>
