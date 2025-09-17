<template> 
  <HomeLayout>
    <Content class = "cs-content"></Content>
  </HomeLayout> 
  <UserOp></UserOp>
  <RouterView name = ""></RouterView>
</template>

<script setup lang="ts">
import { RouterLink, RouterView } from 'vue-router';
import Content from './components/Content.vue';
import HomeLayout from './layouts/HomeLayout.vue';
import UserOp from './components/UserOP/UserOp.vue';




</script>

<style lang = 'scss'>
  #app{
    @include clear_default;
  }
  @include b(content){
    display: flex;
    flex:1;
  }
</style>
