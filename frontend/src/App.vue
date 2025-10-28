<template>
    <MainLayout/>
</template>

<script setup lang="ts">
import MainLayout from './components/layouts/MainLayout.vue';

</script>


<style lang='scss'>
#app {
    @include clear_default;
}

@include b(app) {
    display: flex;
    flex: 1;
}

</style>
