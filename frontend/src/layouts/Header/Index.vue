<template>
    <div class = "cs-header">
        <div :class="['cs-hamburger', { active: is_click },'cs-header__hbg']" @click="click_humburger">
            <div></div>
            <div></div>
            <div></div>
        </div>
        <div class = "cs-header__title">Header</div>
        
    </div>
</template>
<script setup lang="ts">
import {ref} from 'vue'

const emit = defineEmits(['click_hbg']);
const is_click = ref(false);

function click_humburger(){
    is_click.value = !is_click.value;
    emit('click_hbg',is_click)
}
</script>

<style scoped lang = 'scss'>
    @include b(header)
    {
        display: flex;
        flex-direction: row;
        align-items: center;
        // position:relative;
        background-color: rgb(255, 255, 255);
        border-bottom: solid 1px;
        width: 100%;
        height: 100%;
        @include e(hbg){
            margin: 15px;
        }
        @include e(title)
        {
            z-index: 13;
        }
    }
</style>
