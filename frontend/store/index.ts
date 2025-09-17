import {defineStore} from 'pinia'
import { Names } from './store-name'
export const useSwcStore = defineStore(Names.swc,{
    state:()=>{
        return{
            whichUserOp:'',
            isHbg:true,
            isErrorBox:false,
            isAcceptBox:false,
            isWarningBox : false,
            isInfoBox : false,
            msgBoxTitle:"",
            msgBoxText:"",
        }
    },
    //computed 修饰一些值
    getters:{
        
    },
    //methods 同步异步操作 提交state
    actions:{
        async useMsgBox(msgType:string,Title:string,Text:string){
            this.msgBoxTitle = Title;
            this.msgBoxText = Text;
            this.isErrorBox = false;
            this.isAcceptBox = false;
            this.isWarningBox = false;
            this.isInfoBox = false;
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
        async closeMsgBox(){
            this.isErrorBox = false;
            this.isAcceptBox = false;
            this.isWarningBox = false;
            this.isInfoBox = false;
        }
    }
})