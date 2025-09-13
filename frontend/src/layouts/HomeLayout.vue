<template>
    <div class = "cs-box">
        <div class = "cs-lay">
            <transition name = "menu">
                <div v-if = "is_displayMenu" class = "cs-lay__menu" >
                    <Menu></Menu>
                </div>
            </transition>
            <div class = "cs-lay__header">
                <Header @click_hbg = "displayMenu"></Header>
                <!-- <div>hahah</div> -->
            </div>
        </div>
        <div class = "cs-lay__content"><slot /></div>
    </div>
</template>

<script setup lang="ts">
import Menu from './Menu/Index.vue'
import Header from './Header/Index.vue'
import {ref, reactive, Transition} from 'vue'
const is_displayMenu = ref(false);

function displayMenu(){
    is_displayMenu.value = !is_displayMenu.value;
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
            height: 8vh;
            
        }
        @include e(menu)
        {
            position: absolute;
            width: 30vh;
        }
        @include e(content)
        {
            position: relative;
            display: flex;
        }
    }
    .menu-enter-from {
        transform: translateX(-100%);
    }
    .menu-enter-active {
        transition: transform 1s ease-out 0s;
    }
    .menu-enter-to {
        transform: translateX(0);
    }

    .menu-leave-from {
        transform: translateX(0);
    }
    .menu-leave-active {
        transition: transform 1s ease-in;
    }
    .menu-leave-to {
        transform: translateX(-100%);
    }
</style>
