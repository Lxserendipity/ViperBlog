import {defineStore} from 'pinia'
import { Names } from './store-name'
import { userLogout } from '../src/api/User';
export const useSwcStore = defineStore(Names.swc,{
    state:()=>{
        return{
            whichUserOp:'',
            isHbg:true,
            isErrorBox:false,
            isAcceptBox:false,
            isWarningBox : false,
            isInfoBox : false,
            msgBoxButton1Content:"",
            isMsgBoxButton1Click:false,
            msgBoxButton2Content:"",
            isMsgBoxButton2Click:false,
            msgBoxTitle:"",
            msgBoxText:"",
        }
    },
    //computed 修饰一些值
    getters:{
        
    },
    //methods 同步异步操作 提交state
    actions:{
        useMsgBox(msgType:string,Title:string,Text:string,msgBoxButton1Content:string = "",msgBoxButton2Content:string = ""){
            this.closeMsgBox();
            this.msgBoxTitle = Title;
            this.msgBoxText = Text;
            this.msgBoxButton1Content = msgBoxButton1Content;
            this.msgBoxButton2Content = msgBoxButton2Content;
            setTimeout(()=>{
                if(msgType == 'Accept')
                    this.isAcceptBox = true;
                else if(msgType == 'Error')
                    this.isErrorBox = true;
                else if(msgType == 'Warning')
                    this.isWarningBox = true;
                else if(msgType == 'Info')
                    this.isInfoBox = true;
            },100)
        },
        closeMsgBox(){
            this.isErrorBox = false;
            this.isAcceptBox = false;
            this.isWarningBox = false;
            this.isInfoBox = false;
            this.isMsgBoxButton1Click=false;
            this.isMsgBoxButton2Click=false;
            this.msgBoxButton2Content="";
            this.msgBoxButton1Content="";
        }
    },
})
export const useGlobalUserInfo = defineStore(Names.user_info,{
    state:()=>{
        return{
            username:"",
            email:"",
            character:"",   
            UUID:"",
            isLogin:false       
        }

    },
    actions:{
        Login(userData:any){
            this.username = userData.username
            this.email = userData.email
            this.character = userData.character
            this.UUID = userData.UUID
            this.isLogin = true
        },
        Logout(){
            this.username = ''
            this.email = ''
            this.character = ''
            this.UUID = ''
            this.isLogin = false
            userLogout('');
        }
    },
    persist: true,
   
})
export const usePageStore = defineStore(Names.page_control,{
    state:()=>{
        return{
            nowContentPage : ""        
        }

    },
    persist: true,
})