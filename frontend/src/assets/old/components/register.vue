<script setup>
import {ref} from 'vue'
import {useRouter} from 'vue-router'
import axios from 'axios'

const error = ref('')
const form = ref(null)
const password = ref('')
const username = ref('')
const route = useRouter()
// username.value = route.params.username
// password.value = route.params.password
function submit(){
    const Data ={
        username : username.value,
        password : password.value
    }
    axios.post('http://localhost:5000/login/register',Data)
        .then(response => {
            error.value = "注册成功"
        //跳转
        })
        .catch(err => {
            if(err.response.data.message == "Missing required parameters")
                err.response.data.message = "用户名和密码不能为空"
            else if(err.response.data.message == "User already exists")
                error.value = "用户名已使用"
            else if(err.response.data.message == "Invalid parameter format")
                error.value = "用户名或密码格式错误，只能使用大写字母、小写字母、下划线及数字的组合,长度为5-15位"
            else
                error.value = "网络异常"
        })
}

// function dump(address){
//     route.replace({
//         name:address,
//         params:{
//             username:username.value,
//             password:password.value
//         }
//     })
// }

</script>
<template>
    
    <div class = "topStyle">
        <div>注册</div>
        <div class = "error-message">{{ error }}</div>
        <form ref = "form" @submit.prevent="submit" class = "content">
            <label for="username">username</label>
            <input class = "text" type = "text" name = "username" id = "username" v-model="username">
            <br>
            <br></br>
            <label for="password">password</label>
            <input class = "text" type = "password" name = "password" id = "password" v-model = "password">
            <br>
            <div class = "btnn">
                <input class="btn btn-light" type = "submit" name = "注册"></input>
                <span class = "lesss">已有帐号？</span>
                <!-- <button @click="dump('UserOp')" type="button" class="btn btn-light">登录</button> -->
            </div>
        </form>
        
    </div>
</template>
<style scoped>
    .error-message{
        position:relative;
        display: flex;
        flex-direction: column; /* 改为垂直布局 */
        justify-content: center;
        /* justify-content: center; */
        width: 80%;
        text-align: center;
        height: 50px;
        color: red;
    }
    label{
        font-size: 120%;
        margin-right: 20px;
    }
    input.text{
        width: 250px;
        height : 35px;
        border-radius: 7px;
        border-width: 2px;
        border-style: solid;
    }
    .content{
        width:400px;
        margin-top: 0px;
    }
    .btnn{
        margin-left: 165px;
        margin-top: 20px;
    }
    .lesss{
        height: 20px;
        padding-left: 30px;
        padding-top: 50px;
        font-size: 90%;
    }
    .topStyle{
         font-family: 'SIMSUN';
        position: relative; /* 为绝对定位的子元素提供参照 */
        display: flex;
        flex-direction: column; /* 改为垂直布局 */
        justify-content: center; /* 垂直居中 */
        align-items: center;
        /* flex-direction:row; */
        height: 300px;
        width :500px;
        margin: auto;
        border-style: solid;
        border-width: 2px;
        border-radius: 15px;
        padding :0;
    }
</style>
