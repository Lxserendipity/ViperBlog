<template>
    <div class = "cs-box">
        <div class = "cs-lay">
            <transition name = "menu">
                <div v-if = "is_click" class = "cs-lay__menu" >
                    <Menu></Menu>
                </div>
            </transition>
            <transition name="overlay">
                <div v-if="is_click" class="cs-lay__overlay" @click="click_hbg"></div>
            </transition>
            <div class = "cs-lay__header">
                <Header :is_click="is_click" @click_hbg = "click_hbg"></Header>
            </div>
        </div>
        <div class = "cs-lay__content"><slot /></div>
    </div>
</template>

<script setup lang="ts">
import Menu from './Menu/Index.vue'
import Header from './Header/Index.vue'
import {ref, reactive, Transition} from 'vue'
const is_click = ref(false);

function click_hbg(){
    is_click.value = !is_click.value;
} 
</script>

<style scoped lang = 'scss'>
    @include b(box){
        @include clear_default;
        display: flex;
        flex-direction: column;
    }
    @include b(lay){
        @include e(header)
        {
            height: $header-height;
        }
        @include e(menu)
        {
            position: absolute;
            height: 100vh;
            width: $menu-width;
            z-index: 20;
            
        }
        @include e(overlay){
            position: fixed;
            top: 0;
            left: 0;
            width: 100vw;
            height: 100vh;
            background-color: rgba(74, 74, 74, 0.392); // 半透明黑色阴影
            z-index: 10;
        }
        @include e(content)
        {
            position: relative;
            display: flex;
            flex:1;
        }
    }
    .menu-enter-from {
        transform: translateX(-100%);
        opacity: 0;
    }
    .menu-enter-active {
        transition: transform 0.7s ease-out 0s,opacity 0.7s ease-in-out 0s;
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
