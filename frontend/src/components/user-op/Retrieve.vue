<template>
    <div class="grid p-8 gap-5">
        <div>
            <div class="text-xl font-medium leading-relaxed">忘记密码</div>
            <div class="text-gray-500 text-sm w-80 mb-5">失之东隅，收之桑榆。完成验证以重置密码。</div>
        </div>
        <button @click="AppFlow.toPage('')"
            class="absolute top-8 right-8 cursor-pointer hover:scale-110 active:scale-95 transition">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="w-7 h-7">
                <line x1="18" y1="6" x2="6" y2="18" />
                <line x1="6" y1="6" x2="18" y2="18" />
            </svg>
        </button>
        <form novalidate @submit.prevent="userInfoCheck()" class="cs-form grid grid-cols-1 auto-cols-fr gap-y-5">
            <!-- 邮箱 -->
            <div>
                <label for="email" class="h-7 block text-sm font-medium text-gray-700">邮箱</label>
                <div class="relative w-full flex items-center">
                    <input v-model="userInfo.email" placeholder="you@example.com" type="email" id="email" required
                        class="cs-form__email border-1 border-gray-400 rounded-xl bg-white/80 w-100 px-3.5 py-2.5 text-gray-900 pr-35S
                                focus:border-gray-900 focus:outline-none focus:ring-2 focus:ring-gray-900/10 transition" />
                    <button type="button" class="h-[75%] flex items-center justify-center absolute p-1.5 pt-[7px] right-1.5
                      rounded-lg text-white text-sm bg-gray-900 cursor-pointer
                      hover:bg-gray-800 transition hover:shadow-lg hover:scale-102 active:scale-98 duration-150
                      disabled:bg-gray-300 disabled:hover:shadow-none disabled:hover:scale-100" @click="sendCode"
                        :disabled="isSendCode">
                        {{ sendCodeButtonText }}{{ time }}
                    </button>
                </div>
                <!-- 验证码 -->
                <div>
                    <input v-if="isSendCode" v-model="emailVerifyCode" placeholder="验证码" type="text"
                        id="emailVerifyCode" required
                        class="cs-form__email border-1 border-gray-400 rounded-xl bg-white/80 w-100 px-3.5 py-2.5 text-gray-900 pr-35S
                                focus:border-gray-900 focus:outline-none focus:ring-2 focus:ring-gray-900/10 transition mt-5" />
                </div>
            </div>
            <!-- 登录按钮 -->
            <div>
                <button type="submit" class="w-full h-10 rounded-xl bg-gray-900 text-white cursor-pointer
                                                hover:bg-gray-800 active:scale-95 hover:scale-105 transform duration-250 ease-in-out
                                                focus:bg-gray-900 focus:ring-2 focus:ring-offset-2 focus:ring-gray-900 transition
                                                hover:shadow-xl focus:shadow:lg mt-5 ">
                    继续
                </button>
            </div>

            <!-- 登陆注册跳转 -->
        </form>
        <div class="relative pt-1.5 grid grid-cols-[1fr_auto_1fr] grid-rows-1 justify-center items-center h-4">
            <hr class="border-t border-gray-300 " />
            <span class=" px-3 text-xs text-gray-500 flex justify-center w-auto">或使用</span>
            <hr class="border-t border-gray-300  " />
        </div>

        <div class="grid grid-cols-2 gap-3">
            <button @click="AppFlow.toPage('Login')" type="button"
                class="h-10 rounded-lg border border-gray-200 cursor-pointer hover:bg-gray-50 transition">登录</button>
            <button @click="AppFlow.toPage('Register')" type="button"
                class="h-10 rounded-lg border border-gray-200 cursor-pointer hover:bg-gray-50 transition">注册</button>
        </div>
    </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { validateInput } from '../../service/UserAuthorization';
import { sendAuthCode, verifyAuthCode } from '../../api/User.ts';
import { useStores } from '../../pinia/Stores.ts';

const { GUInfo, MBox, AppFlow } = useStores();
const sendCodeButtonText = ref('获取验证码')
const isSendCode = ref(false)
const time = ref();

const userInfo = ref({
    email: '',
})

const emailVerifyCode = ref('')
async function userInfoCheck() {
    //验证码没写，搭了个框架
    const checkInfo = validateInput(userInfo.value);
    if (!checkInfo) {
        console.log(emailVerifyCode.value);
        await verifyAuthCode({ email: userInfo.value.email, verify_code: emailVerifyCode.value })
            .then(response => {
                GUInfo.isUserRecoveringPassword = true;
                GUInfo.nickname = response.data.data.nickname
                AppFlow.toPage('ResetPassword');
            })
            .catch(error => {
                if (error.response.data.code == 600101) {
                    MBox.useMsgBox('Error', '验证码错误或已过期', '请您重新检查邮箱中的验证码');
                }
            })
    }
    else {
        MBox.useMsgBox(checkInfo.msgType, checkInfo.Title, checkInfo.Text);
    }


}


async function sendCode() {
    const checkInfo = validateInput(userInfo.value);
    if (!checkInfo) {
        await sendAuthCode({ email: userInfo.value.email })
            .then(() => {
                isSendCode.value = true;
                sendCodeButtonText.value = ('重新发送')
                let clock = 60;
                time.value = '（' + clock + '）';
                const Timer = setInterval(() => {
                    clock--;
                    time.value = '（' + clock + '）';
                    if (clock === 0) {
                        clearInterval(Timer);
                        time.value = null;
                        sendCodeButtonText.value = ('获取验证码')
                    }
                }, 1000);
                MBox.useMsgBox('Accept', '验证码已发送', '请查看您的邮箱');
            })
            .catch(error => {
                if (error.response.data.code == 100106) {
                    MBox.useMsgBox('Error', '邮箱未注册', '请检查邮箱输入是否正确');
                }
                else {
                    MBox.useMsgBox('Error', '发送验证码错误', '查看后端send_code_handler');
                    console.log(error.response)
                }

            })
    }
    else {
        MBox.useMsgBox(checkInfo.msgType, checkInfo.Title, checkInfo.Text);
    }



}

// function Login
</script>

<style scoped lang='scss'></style>