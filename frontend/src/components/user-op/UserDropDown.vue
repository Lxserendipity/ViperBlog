<template>
    <div class="w-40 grid place-items-center">
        <transition name="login_register_button">
            <div v-if="loginRegisterBox" class="cs-opButton grid grid-rows-1 grid-cols-2 gap-0 w-31 h-9.5
                    rounded-[18px] text-gray-800 border-2 border-[#1D1E2C]" :style="opButtonStyle">
                <div class="
                        cursor-pointer text-[16px] rounded-l-[18px]
                        transition grid place-items-center transition duration-300" @click="toPage('Login')"
                    :style="loginButtonStyle" @mouseenter="switchOpButtonStyle(false, false)">
                    登录
                </div>
                <div class="cs-register_button cursor-pointer text-[16px]
                        transition grid place-items-center transition duration-300" @click="toPage('Register')"
                    @mouseenter="switchOpButtonStyle(true, false)" @mouseleave="switchOpButtonStyle(false, true)"
                    :style="registerButtonStyle">
                    注册
                </div>
            </div>
        </transition>
        <div @mouseenter="dropDownShow = true" @mouseleave="dropDownShow = false"
            class="relative flex justify-center top-0 w-auto">
            <transition name="Account_box">
                <div v-if="accountBox" class="cs-account flex items-center text-black bg-[#E5E5E599] w-auto h-11 cursor-pointer rounded-4xl p-2 pr-4 pl-4  gap-2 
                            hover:bg-[#E5e5e5] transition duration-500 opacity-90 hover:opacity-100">
                    <img src="..\..\..\src\assets\img\sunset-2739472.jpg" class="w-7 h-7 rounded-2xl " />
                    <div class=" overflow-hidden truncate rounded-r-2xl pr-0.5 pl-0.5 ">
                        {{ GUInfo.username }}
                    </div>

                </div>
            </transition>

            <!-- dropdown外透明边框 -->
            <transition name="dropDown" appear>
                <div class="fixed w-55 h-auto z-9 top-13 " v-show="dropDownShow">
                    <div class="cs-account__dropDown  p-4 mt-4 
                                bg-white rounded-xl shadow-xl grid grid-cols-1fr place-items-center
                                ">
                        <img src="..\..\..\src\assets\img\sunset-2739472.jpg"
                            class="w-18 h-18 rounded-[100px] border-2 border-[#FCA311]" />
                        <div class="text-lg">{{ GUInfo.username }}</div>
                        <hr class="border-1 border-gray-200 w-46 mt-2 mb-2" />
                        <div class="cursor-pointer" @click="toRoute(`/Profile/${GUInfo.username}`)">
                            个人中心
                        </div>
                        <hr class="border-1 border-gray-200 w-46 mt-2 mb-2" />
                        <div v-if="GUInfo.character == 'Admin' || GUInfo.character == 'Root'" class="cursor-pointer"
                            @click="toRoute(`/Profile/${GUInfo.username}`)">
                            管理员面板
                        </div>
                        <hr v-if="GUInfo.character == 'Admin' || GUInfo.character == 'Root'"
                            class="border-1 border-gray-200 w-46 mt-2 mb-2" />
                        <div @click="GUInfo.Logout()" class="text-red-600 cursor-pointer">
                            登出
                        </div>
                    </div>

                </div>
            </transition>
        </div>

    </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue';
import { useStores } from '../../pinia/Stores.ts';
import { useRoute, useRouter } from 'vue-router';

const dropDownShow = ref(false);
const { GUInfo, MBox, AppFlow } = useStores();
const route = useRoute();
const router = useRouter();

function toPage(Page: string) {
    AppFlow.$patch((state) => {
        state.whichUserOp = Page;
        MBox.closeMsgBox()
    })

}

function toRoute(aimRoute: string) {
    router.push(aimRoute);
}

const loginRegisterBox = ref(false);
const accountBox = ref(false);
let Timer: number | undefined;
function authTransitioning(){
    if (GUInfo.isLogin) {
        loginRegisterBox.value = false;
        accountBox.value = false;
        clearTimeout(Timer);
        Timer = setTimeout(() => {
            accountBox.value = true;
        }, 300)
    }
    else {
        dropDownShow.value = false;
        accountBox.value = false;
        clearTimeout(Timer);
        Timer = setTimeout(() => {
            loginRegisterBox.value = true;
        }, 300)
    }
}
//如果路由守卫判断完登陆状态，会将AppFlow.isReady=true,这时候第一次更新
watch(()=>AppFlow.isReady,() => {
    if(AppFlow.isReady)
        authTransitioning();
});
//只有登陆状态变了才更新
watch(() => GUInfo.isLogin, () => {
    authTransitioning();
})

watch(() => route.fullPath, () => {
    dropDownShow.value = false;
});
const opButtonStyle = ref('')
const loginButtonStyle = ref('color:white')
const registerButtonStyle = ref('color:black')

let switchTimer: number | undefined;
function switchOpButtonStyle(is_switch: boolean, delay: boolean) {
    if (is_switch) {
        clearTimeout(switchTimer);
        opButtonStyle.value = 'background-position: left'
        loginButtonStyle.value = 'color:black'
        registerButtonStyle.value = 'color:white'
    }

    else {
        if (delay) {
            switchTimer = setTimeout(() => {
                opButtonStyle.value = ''
                loginButtonStyle.value = 'color:white'
                registerButtonStyle.value = 'color:black'
            }, 800)
        }
        else {
            clearTimeout(switchTimer);
            opButtonStyle.value = ''
            loginButtonStyle.value = 'color:white'
            registerButtonStyle.value = 'color:black'
        }

    }

}
</script>

<style scoped lang='scss'>
@include b(account) {
    box-shadow: 0 0 10px #eae9e99f;

    @include e(dropDown) {
        box-shadow: 0 0 10px #8b8b8b73;
        // background-color: aqua;
    }
}

@include b(opButton) {
    box-shadow: 0px 0px 15px #a7a7a750;
    background: linear-gradient(to right,
            #ffffff 0%,
            #ffffff 12.5%,
            #1D1E2C 12.5%,
            #1D1E2C 87.5%,
            #ffffff 87.5%,
            #ffffff 100%);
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
