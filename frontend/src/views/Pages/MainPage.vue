<template>
    <div class="border-2 rounded-lg p-2 m-4">
        我是主页
        <br>
        目前用户名：{{ GUInfo.username }}
        <br>
        目前邮箱：{{ GUInfo.email }}
        <br>
        目前角色:{{ GUInfo.character }}
    </div>

</template>

<script setup lang="ts">
import { useGlobalUserInfoStore } from '../../pinia/StateRepository.ts';

const GUInfo = useGlobalUserInfoStore();
</script>

<style scoped lang='scss'></style>
