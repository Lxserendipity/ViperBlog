<template>
    <div class="grid p-8 gap-5">
        <div>
            <div class="text-xl font-medium leading-relaxed">欢迎加入！</div>
            <div class="text-gray-500 text-sm">你的故事，从这里启程。</div>
        </div>
        <button @click="AppFlow.toPage('')"
            class="absolute top-8 right-8 cursor-pointer hover:scale-110 active:scale-95 transition">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="w-7 h-7">
                <line x1="18" y1="6" x2="6" y2="18" />
                <line x1="6" y1="6" x2="18" y2="18" />
            </svg>
        </button>
        <form novalidate @submit.prevent="userInfoCheck" class="cs-form grid grid-cols-1 auto-cols-fr gap-y-5">
            <!-- 邮箱 -->
            <div>
                <label for="email" class="h-7 block text-sm font-medium text-gray-700">邮箱</label>
                <input v-model="userInfo.email" placeholder="you@example.com" type="email" id="email" required
                    class="cs-form__email border-1 border-gray-400 rounded-xl bg-white/80 w-100
                                                px-3.5 py-2.5 text-gray-900 
                                                focus:border-gray-900 focus:outline-none focus:ring-2 focus:ring-gray-900/10 transition" />
            </div>
            <!-- 用户名 -->
            <div>
                <label for="username" class="h-7 block text-sm font-medium text-gray-700">用户名</label>
                <input v-model="userInfo.username" placeholder="Username" type="username" id="username" required
                    class="cs-form__email border-1 border-gray-400 rounded-xl bg-white/80 w-100
                                                px-3.5 py-2.5 text-gray-900 
                                                focus:border-gray-900 focus:outline-none focus:ring-2 focus:ring-gray-900/10 transition" />
            </div>
            <!-- 密码 -->
            <div>
                <label for="psw" class="h-7 block text-sm font-medium text-gray-700">密码</label>
                <input v-model="userInfo.password" placeholder="••••••••" id="psw" type="password" required
                    class="cs-form__psw border-1 border-gray-400 rounded-xl bg-white/80 w-100
                                                px-3.5 py-2.5 text-gray-900  
                                                focus:border-gray-900 focus:outline-none focus:ring-2 focus:ring-gray-900/10 transition" />
            </div>
            <!-- 确认密码 -->
            <div>
                <label for="pswA" class="h-7 block text-sm font-medium text-gray-700">确认密码</label>
                <input v-model="userInfo.passwordAuth" placeholder="••••••••" id="pswA" type="password" required
                    class="cs-form__psw border-1 border-gray-400 rounded-xl bg-white/80 w-100
                                                px-3.5 py-2.5 text-gray-900  
                                                focus:border-gray-900 focus:outline-none focus:ring-2 focus:ring-gray-900/10 transition" />
            </div>
            <!-- 用户协议 -->
            <div class="inline-flex items-center justify-between w-full">
                <label for="agreement" class="text-sm inline-flex place-items-center gap-2 text-gray-800">
                    <input v-model="userInfo.agreement" id="agreement" type="checkbox"
                        class="w-4 h-4 cursor-pointer rounded border-gray-300 text-gray-900 focus:text-gray-900/20 ">
                    已阅读并同意
                    <span class="hover:underline hover:text-gray-900 
                            hover:font-medium transition cursor-pointer">
                        《无中生有的用户协议》
                    </span>
                </label>
            </div>
            <!-- 注册按钮 -->
            <div>
                <button type="submit" class="w-full h-10 rounded-xl bg-gray-900 text-white cursor-pointer
                                                hover:bg-gray-800 active:scale-95 hover:scale-105 transform duration-250 ease-in-out
                                                focus:bg-gray-900 focus:ring-2 focus:ring-offset-2 focus:ring-gray-900 transition
                                                hover:shadow-xl focus:shadow:lg">
                    注册
                </button>
            </div>

            <!-- 第三方 -->
        </form>
        <div class="relative py-2">
            <div class="absolute inset-0 flex items-center">
                <div class="w-full border-t border-gray-200"></div>
            </div>
            <div class="relative flex justify-center">
                <span class="bg-white px-3 text-xs text-gray-500">或使用</span>
            </div>
        </div>

        <div class="grid grid-cols-3 gap-3">
            <button type="button" class="h-10 rounded-lg border border-gray-200 
                    hover:bg-gray-50 transition cursor-pointer">
                接口1(不会)</button>
            <button type="button" class="h-10 rounded-lg border border-gray-200 
                    hover:bg-gray-50 transition cursor-pointer">
                接口2(不会)
            </button>
            <button type="button" class="h-10 rounded-lg border border-gray-200 
                    hover:bg-gray-50 transition cursor-pointer">
                接口3(不会)
            </button>
        </div>

        <div class="text-gray-400 text-sm font-light flex items-center justify-center">
            <span>已有账号？</span>
            <span @click="AppFlow.toPage('Login')"
                class="cursor-pointer hover:underline hover:text-gray-900 hover:font-medium transition">
                去登录
            </span>
        </div>
    </div>

</template>

<script setup lang="ts">
import { ref, watch } from 'vue';
import { validateInput } from '../../service/UserAuthorization';
import { registerUser } from '../../api/User';
import { useStores } from '../../pinia/Stores';

const { GUInfo, MBox, AppFlow } = useStores();
const userInfo = ref({
    email: '',
    username: '',
    password: '',
    passwordAuth: '',
    agreement: false
})




async function userInfoCheck() {

    const checkInfo = validateInput(userInfo.value);
    if (!checkInfo) {
        await registerUser({ email: userInfo.value.email, password: userInfo.value.password, username: userInfo.value.username })
            .then(response => {
                console.log('then', response.data)
                MBox.useMsgBox('Accept', '注册成功', '您好' + response.data.data.username);
                GUInfo.Login(response.data.data);
                AppFlow.toPage("");
            })
            .catch(error => {
                console.log(error.response.data)

                const errorCode = error.response.data.code
                console.log('error', errorCode)
                if (errorCode == 100102) {
                    MBox.useMsgBox('Error', '输入格式错误', '后端检查了前端没检查,或传参出错');
                }
                else if (errorCode == 100103) {
                    MBox.useMsgBox('Warning', '用户已注册', '去登录？', '是', '否')
                    watch(() => MBox.isMsgBoxButton1Click, () => {
                        AppFlow.toPage('Login');
                    })
                    watch(() => MBox.isMsgBoxButton2Click, () => {
                        MBox.closeMsgBox();
                    })
                }
                else if (errorCode == 100109) {
                    MBox.useMsgBox('Error', '用户名已被使用', '请检查您的用户名');
                }
                else if (errorCode == 100110) {
                    MBox.useMsgBox('Error', '邮箱已被使用', '请检查您的邮箱');
                }
                else if (errorCode == 500103) {
                    MBox.useMsgBox('Error', '未知错误', '请联系管理员（伟大的李奇运大人）');
                }
                else if (errorCode == 100108) {
                    MBox.useMsgBox('Error', '用户已登录', '请不要重复登录');
                }
            })
    }
    else {
        MBox.useMsgBox(checkInfo.msgType, checkInfo.Title, checkInfo.Text);
    }
}

</script>

<style scoped lang='scss'></style>
