<template>
    <div class="w-full h-full">
        <div class="fixed text-blue-900">
            {{ route.fullPath }}
        </div>
        <RouterView />

    </div>
</template>

<script setup lang="ts">
import { RouterView, useRoute } from "vue-router";
const route = useRoute();

</script>

<style scoped lang='scss'>
@include b(content) {
    width: 100%;
    height: 100%;
}
</style>
