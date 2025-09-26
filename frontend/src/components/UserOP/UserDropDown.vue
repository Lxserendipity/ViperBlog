<template>
    <div>
        <transition name="login_register_button">
            <div v-if="accountBox" 
                class="flex place-items-center justify-self-end gap-0 w-35 h-10
                    rounded-[18px] border-2 border-gray-200  text-gray-800">
                <div class="justify-self-end cursor-pointer p-2 pl-5 pr-3 w-full h-full rounded-l-[16px] text-[16px]
                        hover:bg-gray-50 transition flex place-items-center transition duration-300"
                    @click="toPage('Login')">
                    登录
                </div>
                <div class="w-1.5 h-5 bg-gray-200 rounded-2xl"/>
                <div class="justify-self-end cursor-pointer p-2 pl-4 pr-4 w-full h-full rounded-r-[16px] text-[16px]
                        hover:bg-gray-50 transition flex place-items-center transition duration-300" 
                    @click="toPage('Register')">
                    注册
                </div>
            </div>
        </transition>
        <div
            @mouseenter="dropDownShow=true"
            @mouseleave="dropDownShow=false"
            class ="relative flex justify-center top-0 w-auto"
        >
            <transition name="Account_box">
                <div 
                    v-if="loginRegisterButton"
                    class = "cs-account flex place-items-center text-black bg-[#E5E5E599]  w-auto h-11 cursor-pointer rounded-4xl p-2 pr-4 pl-4  gap-3 
                            hover:bg-[#E5e5e5] transition duration-500 opacity-90 hover:opacity-100"
                >
                    <img src="..\..\..\src\assets\img\sunset-2739472.jpg" 
                        class = "w-7 h-7 rounded-2xl"/>
                    {{ GUInfo.username }}
                </div>
            </transition>
                
            <!-- dropdown外透明边框 -->
             <transition name="dropDown" appear>
                <div class = "fixed w-55 h-auto z-9 top-13 "
                    v-if = "dropDownShow">
                    <div class = "cs-account__dropDown  p-4 mt-4 
                                bg-white rounded-xl shadow-xl grid grid-cols-1fr place-items-center
                                "
                    >
                        <img src="..\..\..\src\assets\img\sunset-2739472.jpg" 
                            class = "w-18 h-18 rounded-[100px] border-2 border-[#FCA311]"/>
                        <div class = "text-lg">{{  GUInfo.username  }}</div>
                        <hr class="border-1 border-gray-200 w-46 mt-2 mb-2" />
                        <div
                            class = "cursor-pointer">
                            个人中心
                        </div>
                        <hr class="border-1 border-gray-200 w-46 mt-2 mb-2" />
                        <div v-if="GUInfo.character == 'Admin'|| GUInfo.character == 'Root'"
                            class = "cursor-pointer"
                        >
                            管理员面板
                        </div>
                        <hr v-if="GUInfo.character == 'Admin'|| GUInfo.character == 'Root'"
                            class="border-1 border-gray-200 w-46 mt-2 mb-2" />
                        <div @click="GUInfo.Logout()"
                            class = "text-red-600 cursor-pointer">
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
import { useGlobalUserInfo, useSwcStore } from '../../../store';

const dropDownShow = ref(false)
const Swc = useSwcStore();
const GUInfo = useGlobalUserInfo();

function toPage(Page: string) {
    Swc.$patch((state) => {
        state.whichUserOp = Page;
        Swc.closeMsgBox()
    })

}

const accountBox = ref(true);
const loginRegisterButton = ref(false);
watch(()=>GUInfo.isLogin,(nowStore)=>{
    if(nowStore){
        accountBox.value=false;
        setTimeout(()=>{
            loginRegisterButton.value=true;
        },400)
    }
    else
    {
        dropDownShow.value=false;
        loginRegisterButton.value=false;
        setTimeout(()=>{
            accountBox.value=true;
        },400)
    }
},{ immediate: true })
</script>

<style scoped lang='scss'>

    @include b(account){
        box-shadow: 0 0 10px #eae9e99f;
        @include e(dropDown){
            box-shadow: 0 0 10px #8b8b8b73;
            // background-color: aqua;
        }
    }
    .dropDown-enter-from,
    .dropDown-leave-to {
        opacity: 0;
    }

    .dropDown-enter-active,
    .dropDown-leave-active {
        transition: opacity 0.2s ease-in;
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
        transition: opacity 0.2s ease-in;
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
        transition: opacity 0.2s ease-in;
    }

    .Account_box-enter-to,
    .Account_box-leave-from {
        opacity: 1;
    }
</style>
