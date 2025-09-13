<template>
    <div class = "cs-menu">menu</div>
</template>

<script setup lang="ts">
</script>

<style scoped lang = 'scss'>
    @include b(menu){
        color :red;
        // position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100vh;
        z-index: 12;
        background-color: rgba(255, 0, 0, 0.5);
    }
</style>
