<template>
    <div class="grid p-8 gap-5">
        <div>
            <div class="text-xl font-medium leading-relaxed">重置密码</div>
            <div class="text-gray-500 text-sm">来一记大记忆恢复术。</div>
            <hr class="w-60 border-gray-200 mt-4">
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
            <div class="flex place-items-center gap-5">
                <div class="mx-5">
                    <div class="text-xl">您好，{{ GUInfo.nickname }}</div>
                    <div class='mt-3 text-md text-gray-700'>
                        请输入新密码
                    </div>
                </div>
                <div>
                    <!-- 密码 -->
                    <div class="mb-5">
                        <label for="psw" class="h-7 block text-sm font-medium text-gray-700">新密码</label>
                        <input v-model="userInfo.password" placeholder="••••••••" id="psw" type="password" required
                            class="cs-form__psw border-1 border-gray-400 rounded-xl bg-white/80 w-70
                                                        px-3.5 py-2.5 text-gray-900  
                                                        focus:border-gray-900 focus:outline-none focus:ring-2 focus:ring-gray-900/10 transition" />
                    </div>
                    <!-- 确认密码 -->
                    <div>
                        <label for="pswA" class="h-7 block text-sm font-medium text-gray-700">确认密码</label>
                        <input v-model="userInfo.passwordAuth" placeholder="••••••••" id="pswA" type="password" required
                            class="cs-form__psw border-1 border-gray-400 rounded-xl bg-white/80 w-70
                                                        px-3.5 py-2.5 text-gray-900  
                                                        focus:border-gray-900 focus:outline-none focus:ring-2 focus:ring-gray-900/10 transition" />
                    </div>
                </div>


            </div>

            <!-- 按钮 -->
            <div class="inline-flex items-center justify-between w-full">
                <label for="agreement" class="text-sm inline-flex place-items-center gap-2 text-red-500">
                    <input v-model="userInfo.confirmation" id="agreement" type="checkbox"
                        class="w-4 h-4 cursor-pointer rounded border-gray-300 text-gray-900 focus:text-gray-900/20">
                    *密码重置之后，您的原密码将不可用
                </label>
            </div>
            <div>
                <button type="submit" class="w-full h-10 rounded-xl bg-gray-900 text-white cursor-pointer
                                                hover:bg-gray-800 active:scale-95 hover:scale-105 transform duration-250 ease-in-out
                                                focus:bg-gray-900 focus:ring-2 focus:ring-offset-2 focus:ring-gray-900 transition
                                                hover:shadow-xl focus:shadow:lg">
                    重置
                </button>
            </div>
        </form>
    </div>

</template>

<script setup lang="ts">
import { ref } from 'vue';
import { validateInput } from '../../service/UserAuthorization';
import { modifyPassword } from '../../api/User.ts';
import { useStores } from '../../pinia/Stores.ts';
const { GUInfo, MBox, AppFlow } = useStores();

const userInfo = ref({
    password: '',
    passwordAuth: '',
    confirmation: false
})



async function userInfoCheck() {
    const checkInfo = validateInput(userInfo.value);
    if (!checkInfo) {
        await modifyPassword({ password: userInfo.value.password })
            .then(() => {
                MBox.useMsgBox('Accept', '修改成功', '请重新登录');
                GUInfo.Logout();
                AppFlow.toPage('Login');
            })
            .catch(error => {
                if (error.response.data.code == 100105) {
                    console.log(error.response)
                    MBox.useMsgBox('Error', '操作过期', '请重新验证');
                    AppFlow.toPage('');
                }
                else if (error.response.data.code == 400101) {
                    MBox.useMsgBox('Error', '权限不足', '请联系管理员（伟大的李奇运）');
                }
                else {
                    MBox.useMsgBox('Error', '未知错误', '查看后端');
                }
            })

    }
    else {
        MBox.useMsgBox(checkInfo.msgType, checkInfo.Title, checkInfo.Text);
    }
}


</script>

<style scoped lang='scss'></style>
