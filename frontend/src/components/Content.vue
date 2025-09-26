<template>
    <div>
        {{ PageStore.nowContentPage }}
        <RouterView />
        <ErrorBox />

    </div>
</template>

<script setup lang="ts">
import { RouterView, useRoute, useRouter } from "vue-router";
import ErrorBox from "./PopUp/MsgBox.vue";
import { usePageStore } from '../../store'
import { storeToRefs } from 'pinia';
import { onMounted, watch } from "vue";

const PageStore = usePageStore();
const router = useRouter();
const route = useRoute();

const { nowContentPage } = storeToRefs(PageStore);
onMounted(() => {
  PageStore.nowContentPage = route.path;
  
});

//监控路由变化
watch(nowContentPage, (newPage) => {
  if (route.path !== newPage) {
    router.push(newPage).catch(() => {});
  }
});
watch(() => route.path, (newPath) => {
  if (nowContentPage.value !== newPath) {
    PageStore.nowContentPage = newPath;
  }
});


</script>

<style scoped lang='scss'>
@include b(content) {
    width: 100%;
    height: 100%;
}
</style>
