<script setup>
import {ref} from 'vue'
import axios from 'axios'
import {useRouter} from 'vue-router'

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
    axios.post('http://localhost:5000/login/loginCheck',Data)
        .then(response => {
            error.value = "登录成功"
        //跳转
        })
        .catch(err => {
            if(err.response.data.message == "Missing required parameters")
                err.response.data.message = "用户名和密码不能为空"
            else if(err.response.data.message == "User Not Found")
                error.value = "未检索到正确的用户信息，请核对用户名或注册新用户"
            else if(err.response.data.message == "password error")
                error.value = "用户名或密码错误"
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
        <div>登录</div>
        <div class = "error-message">{{ error }}</div>
        <form ref = "form" @submit.prevent="submit" class = "content">
            <label for="username">username</label>
            <input class = "text" type = "text" name = "username" id = "username" v-model="username">
            <br>
            <br></br>
            <label for="password">password</label>
            <input class = "text" type = "password" name = "password" id = "password" v-model = "password">
            <br>
            <div>
                <input class="btn btn-light btnn" type = "submit" value = "登录"></input>
                <!-- <button @click="dump('register')" class="btn btn-light btnn">注册</button> -->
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
        margin-top: 0px;
        width:400px;
    }
    .btnn{
        margin-left: 15px;
        margin-right: 15px;
        margin-top: 15px;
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
        padding : 0;
    }
</style>
