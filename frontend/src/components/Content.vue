<template>
    <div>

        <button @click="Swc.whichUserOp = 'Login'">登陆界面</button>
        <button @click="Swc.whichUserOp = 'Register'">注册界面</button>
        <button @click="Swc.whichUserOp = 'Retrieve'">找回密码界面</button>
        
        <button @click="BoxTest">消息弹窗测试</button>
        <RouterView />
        <ErrorBox />
    </div>
</template>

<script setup lang="ts">
import { RouterView } from "vue-router";
import ErrorBox from "./PopUp/ErrorBox.vue";
import { useSwcStore } from '../../store'

const Swc = useSwcStore()

let n = 0
function BoxTest(){
    if(n%4==0)
        Swc.useMsgBox('Accept','我是标题','我是提示信息！');
    else if(n%4==1)
        Swc.useMsgBox('Error','我是标题','我是提示信息！');
    else if(n%4==2)
        Swc.useMsgBox('Warning','我是标题','我是提示信息！');
    else if(n%4==3)
        Swc.useMsgBox('Info','我是标题','我是提示信息！');
    n++;
}
</script>

<style scoped lang='scss'>
@include b(content) {
    width: 100%;
    height: 100%;
}
</style>
