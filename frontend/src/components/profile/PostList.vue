<template>
    <div @click="AppFlow.toPage('TwoFactorAuth', 'ResetPassword')" class="cursor-pointer">修改密码</div>
</template>

<script setup lang="ts">
import { useStores } from '../../pinia/Stores';

const {AppFlow} = useStores();


</script>

<style scoped lang = 'scss'>
  
</style>

