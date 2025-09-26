<template> 
  <HomeLayout>
    <Content class = "cs-content"></Content>
  </HomeLayout> 
  <UserOp></UserOp>
  <RouterView name = ""></RouterView>
</template>

<script setup lang="ts">
import { RouterView } from 'vue-router';
import Content from './components/Content.vue';
import HomeLayout from './layouts/HomeLayout.vue';
import UserOp from './components/UserOP/UserOp.vue';
import { onMounted } from 'vue';
import { useGlobalUserInfo } from '../store';
import { checkLoginStore } from './api/User';

const GUInfo = useGlobalUserInfo();
// 登录态验证
onMounted(()=>{
    checkLoginStore('')//没被拦截说明已登录
        .then(response=>{
            GUInfo.isLogin=true;
            console.log(response.data)
        })
        .catch(error=>{
            if(error.status == 409){
              console.log(error.response);
              GUInfo.Logout();
            }
        })
});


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
