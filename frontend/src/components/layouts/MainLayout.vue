<template>
    <div class="cs-box">
        <div class="cs-lay">
            <transition name="menu">
                <div v-if="is_click" class="cs-lay__menu">
                    <Menu></Menu>
                </div>
            </transition>
            <transition name="overlay">
                <div v-if="is_click" class="cs-lay__overlay" @click="click_hbg"></div>
            </transition>
            <div class="cs-lay__header">
                <Header :is_click="is_click" @click_hbg="click_hbg"></Header>
                <!-- 用汉堡包召唤菜单 -->
            </div>
        </div>
        <div class="cs-lay__contentbox">
            <Content class="cs-lay__content" />
        </div>
    </div>

    <MsgBox />

    <UserOp></UserOp>

</template>

<script setup lang="ts">
import Menu from './Menu.vue'
import Header from './Header.vue'
import { ref, watch } from 'vue'
import Content from '../Content.vue';
import UserOp from '../user-op/UserOp.vue';
import { getLoginStatus } from '../../api/User';
const is_click = ref(false);
import { useStores } from '../../pinia/Stores';
import MsgBox from '../pop-up/MsgBox.vue';

const { GUInfo, AppFlow } = useStores();
function click_hbg() {
    is_click.value = !is_click.value;
}

//这是找回密码时，有一个临时TOken, 如果退出重置密码界面直接登出
watch(() => AppFlow.whichUserOp, () => {
    if (GUInfo.isUserRecoveringPassword && AppFlow.whichUserOp != 'ResetPassword') {
        getLoginStatus();
    }
})
</script>

<style scoped lang='scss'>
@include b(box) {
    @include clear_default;
    display: flex;
    flex-direction: column;
}

@include b(lay) {
    @include e(header) {
        height: $header-height;
    }

    @include e(menu) {
        position: absolute;
        height: 100vh;
        width: $menu-width;
        z-index: 20;

    }

    @include e(overlay) {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-color: rgba(74, 74, 74, 0.392); // 半透明黑色阴影
        z-index: 10;
    }

    @include e(content) {
        position: relative;
        display: flex;
        flex: 1;
        height: 100%;
        width: 100%;
    }

    @include e(contentbox) {
        height: 100%;
        width: 100%;
    }
}

.menu-enter-from {
    transform: translateX(-100%);
    opacity: 0;
}

.menu-enter-active {
    transition: transform 0.7s ease-out 0s, opacity 0.7s ease-in-out 0s;
}

.menu-enter-to {
    transform: translateX(0);
    opacity: 1;
}

.menu-leave-from {
    transform: translateX(0);
    opacity: 1;
}

.menu-leave-active {
    transition: transform 0.7s ease-in, opacity 0.7s ease-in-out;
}

.menu-leave-to {
    transform: translateX(-100%);
    opacity: 0;
}

.overlay-enter-from,
.overlay-leave-to {
    opacity: 0;
}

.overlay-enter-to,
.overlay-leave-from {
    opacity: 1;
}

.overlay-enter-active,
.overlay-leave-active {
    transition: opacity 0.7s ease-in-out;
}
</style>
