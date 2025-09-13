<template> 
  <HomeLayout>
    <Login></Login>
  </HomeLayout> 
</template>

<script setup lang="ts">
// import { RouterLink, RouterView } from 'vue-router';
import HomeLayout from './layouts/HomeLayout.vue';
import Login from './views/Login.vue';
</script>

<style lang = 'scss'>
  #app{
    @include clear_default;
  }
</style>
