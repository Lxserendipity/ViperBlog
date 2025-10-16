<template>
    <button @click="AppFlow.whichUserOp = 'Login'">登陆界面</button>
    <button @click="AppFlow.whichUserOp = 'Register'">注册界面</button>
    <button @click="AppFlow.whichUserOp = 'Retrieve'">找回密码界面</button>

    <button @click="BoxTest">消息弹窗测试</button>
    <button @click="router.push('/main')">路由测试</button>
</template>

<script setup lang="ts">
import { useStores } from '../../pinia/Stores';
import { useRouter } from "vue-router";
const router = useRouter();
const { MBox, AppFlow } = useStores();
let n = 0
function BoxTest() {
    if (n % 4 == 0)
        MBox.useMsgBox('Accept', '我是标题', '我是提示信息！');
    else if (n % 4 == 1)
        MBox.useMsgBox('Error', '我是标题', '我是提示信息！');
    else if (n % 4 == 2)
        MBox.useMsgBox('Warning', '我是标题', '我是提示信息！');
    else if (n % 4 == 3)
        MBox.useMsgBox('Info', '我是标题', '我是提示信息！');
    n++;
}

</script>

<style scoped lang='scss'></style>
