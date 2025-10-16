<template>
    <div class="cs-header  border-gray-300 shadow-2xl grid grid-rows-1 grid-cols-2 justify-between items-center pr-10 ">
        <!-- 左半边 -->
        <div class="flex place-items-center justify-self-start">
            <div :class="['cs-hamburger', { active: is_click }, 'cs-header__hbg']" @click="$emit('click_hbg')">
                <div></div>
                <div></div>
                <div></div>
            </div>
            <span class="cs-header__title text-[#252422]" @click=>
                Header
            </span>
        </div>
        <!-- 右半边 -->
        <div class="flex place-items-center justify-self-end gap-6">
            <div>title2</div>
            <div>title3</div>
            <UserDropDown></UserDropDown>
            <div>title1</div>

            <!-- <div class ="flex place-items-center justify-self-end gap-6 w-50"></div> -->

        </div>


    </div>
</template>

<script setup lang="ts">
import UserDropDown from '../user-op/UserDropDown.vue';

defineProps<{ is_click: Boolean }>()
defineEmits(['click_hbg']);



</script>

<style scoped lang='scss'>
@include b(header) {
    display: flex;
    flex-direction: row;
    align-items: center;
    box-sizing: border-box;
    // background-color: #F7F9F9;
    width: 100%;
    height: 100%;

    @include e(hbg) {
        margin: 15px;
        z-index: 30;
    }

    @include e(title) {
        z-index: 30;
    }
}
</style>
