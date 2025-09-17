<template>
    <div class = "cs-header border-b-2 border-gray-300 shadow-2xl">
        <div :class="['cs-hamburger', { active: is_click },'cs-header__hbg']" @click="$emit('click_hbg')">
            <div></div>
            <div></div>
            <div></div>
        </div>
        <div class = "cs-header__title">Header</div>
        <div class = "cs-header__user">

        </div>
    </div>
</template>
<script setup lang="ts">

defineProps<{is_click : Boolean}>()
defineEmits(['click_hbg']);
</script>

<style scoped lang = 'scss'>
    @include b(header)
    {
        display: flex;
        flex-direction: row;
        align-items: center;
        box-sizing: border-box;
        // background-color: #F7F9F9;
        width: 100%;
        height: 100%;
        @include e(hbg){
            margin: 15px;
            z-index: 30;
        }
        @include e(title)
        {
            z-index: 30;
        }
    }
</style>

