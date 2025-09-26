<template>
    <button @click="Swc.whichUserOp = 'Login'">登陆界面</button>
    <button @click="Swc.whichUserOp = 'Register'">注册界面</button>
    <button @click="Swc.whichUserOp = 'Retrieve'">找回密码界面</button>
    
    <button @click="BoxTest">消息弹窗测试</button>
    <button @click="PageStore.nowContentPage = '/main'">路由测试</button>
</template>

<script setup lang="ts">
    import { useSwcStore,usePageStore } from '../../../store'
    const Swc = useSwcStore();
    const PageStore = usePageStore();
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

<style scoped lang = 'scss'>
  
</style>
