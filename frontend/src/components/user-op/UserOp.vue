<template>
    <transition name="login" appear>
        <div v-if="UserOpBox" class="fixed z-40 inset-0 grid place-items-center bg-gray-900/20 backdrop-blur-sm">
            <div class="fixed z-40 inset-0" @click="exitUserOp"></div>
            <transition name="login-menu" appear>
                <div v-if="UserOpInnerBox">
                    <transition name="login-panel" mode="out-in">
                        <div :key="AppFlow.whichUserOp"
                            class="relative z-50 bg-white shadow-2xl max-w-mg max-h-md rounded-2xl">
                            <component :is="whichUserOpComponent" />
                        </div>
                    </transition>
                </div>
            </transition>
        </div>
    </transition>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import Login from './Login.vue';
import Register from './Register.vue';
import Retrieve from './Retrieve.vue';
import ResetPassword from './ResetPassword.vue';
import { storeToRefs } from 'pinia';
import TwoFactorAuth from './TwoFactorAuth.vue';
import { useStores } from '../../pinia/Stores.ts';

const { AppFlow } = useStores();
const UserOpBox = ref(false);
const UserOpInnerBox = ref(false);
const { whichUserOp } = storeToRefs(AppFlow)


watch(whichUserOp, switch_store);

const PageList = ['Login', 'Register', 'Retrieve', 'ResetPassword', 'TwoFactorAuth']
function switch_store() {
    if (!AppFlow.whichUserOp) {
        exitUserOp();
    }
    else {
        if (PageList.includes(AppFlow.whichUserOp))
            UserOpInnerBox.value = UserOpBox.value = true;
    }
}

function exitUserOp() {
    AppFlow.whichUserOp = '';
    setTimeout(() => {
        UserOpBox.value = false;
    }, 50);
    UserOpInnerBox.value = false;
}

const whichUserOpComponent = computed(() => {
    switch (AppFlow.whichUserOp) {
        case 'Login': return Login
        case 'Register': return Register
        case 'Retrieve': return Retrieve
        case 'ResetPassword': return ResetPassword
        case 'TwoFactorAuth': return TwoFactorAuth
        default: return null
    }
});
</script>

<style scoped lang='scss'>
.login-enter-from,
.login-leave-to {
    opacity: 0;
}

.login-enter-active,
.login-leave-active {
    transition: opacity 0.5s ease-in-out;
}

.login-enter-to,
.login-leave-from {
    opacity: 1;
}

//进入退出时的动画
.login-menu-enter-from,
.login-menu-leave-to {
    transform: scale(0.5);
}

.login-menu-enter-active,
.login-menu-leave-active {
    transition: transform 0.5s ease-in-out;
}

.login-menu-enter-to,
.login-menu-leave-from {
    transform: scale(1);
}

//组件切换的动画
.login-panel-enter-from,
.login-panel-leave-to {
    opacity: 0;
}

.login-panel-enter-active,
.login-panel-leave-active {
    transition: opacity 0.3s ease-out;
}

.login-panel-enter-to,
.login-panel-leave-from {
    opacity: 1;
}
</style>
