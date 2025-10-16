<template>

    <div v-if="boxVisable" class="z-60 fixed top-6 right-6 bg-white border-l-4 shadow-lg rounded-md p-4 w-80 
        " :class="Animate, msgStyle" @click="box_exit">
        <div class="flex items-start">
            <div class="text-red-500 text-xl mr-3">
                <div>
                    <!-- 错误图标 -->
                    <svg v-if="iconClass == 'Error'" :width="iconSize" :height="iconSize" viewBox="1 -1 60 60"
                        xmlns="http://www.w3.org/2000/svg">
                        <defs>
                            <filter id="errorShadow" x="-30%" y="-30%" width="200%" height="200%">
                                <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#F44336"
                                    flood-opacity="0.4" />
                            </filter>
                        </defs>
                        <g transform="translate(0, -4)">
                            <line x1="18" y1="18" x2="46" y2="46" stroke="#F44336" stroke-width="6"
                                stroke-linecap="round" filter="url(#errorShadow)" />
                            <line x1="46" y1="18" x2="18" y2="46" stroke="#F44336" stroke-width="6"
                                stroke-linecap="round" filter="url(#errorShadow)" />
                        </g>
                    </svg>
                    <!-- 通过图标 -->
                    <svg v-if="iconClass == 'Accept'" :width="iconSize" :height="iconSize" viewBox="1 -1 60 60"
                        xmlns="http://www.w3.org/2000/svg">
                        <defs>
                            <filter id="successShadow" x="-30%" y="-30%" width="200%" height="200%">
                                <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#4CAF50"
                                    flood-opacity="0.4" />
                            </filter>
                        </defs>
                        <polyline points="18,34 28,44 48,16" fill="none" stroke="#4CAF50" stroke-width="6"
                            stroke-linecap="round" stroke-linejoin="round" filter="url(#successShadow)" />
                    </svg>
                    <!-- 警告图标 -->
                    <svg v-if="iconClass == 'Warning'" :width="iconSize" :height="iconSize" viewBox="-4 0 70 70"
                        xmlns="http://www.w3.org/2000/svg">
                        <defs>
                            <filter id="warningShadow" x="-30%" y="-30%" width="200%" height="200%">
                                <feDropShadow dx="0" dy="3" stdDeviation="5" flood-color="#FFD54F"
                                    flood-opacity="0.5" />
                            </filter>
                        </defs>
                        <path
                            d="M32 10 C33 10, 34 11, 35 13 L58 54 C59 56, 58 58, 56 58 H8 C6 58, 5 56, 6 54 L29 13 C30 11, 31 10, 32 10 Z"
                            fill="#FFD54F" filter="url(#warningShadow)" />
                        <line x1="32" y1="24" x2="32" y2="41" stroke="#212121" stroke-width="5"
                            stroke-linecap="round" />
                        <circle cx="32" cy="50" r="2.5" fill="#212121" />
                    </svg>
                    <!-- 信息图标 -->
                    <svg v-if="iconClass == 'Info'" :width="iconSize" :height="iconSize" viewBox="-8 -8 80 80"
                        xmlns="http://www.w3.org/2000/svg">
                        <defs>
                            <filter id="infoShadow" x="-30%" y="-30%" width="200%" height="200%">
                                <feDropShadow dx="0" dy="2" stdDeviation="5" flood-color="#3B82F6"
                                    flood-opacity="0.5" />
                            </filter>
                        </defs>
                        <circle cx="32" cy="32" r="28" fill="#3B82F6" filter="url(#infoShadow)" />
                        <circle cx="32" cy="19" r="3.5" fill="white" />
                        <rect x="29" y="27" width="6" height="25" rx="3" fill="white" />
                    </svg>


                </div> <!-- icon -->
            </div>
            <div class="flex-1">
                <h3 class="text-sm font-semibold text-red-700">{{ msgTitle }}</h3>
                <p class="text-sm text-gray-600 mt-1">{{ msgText }}</p>
                <div v-if="msgButton1Content != '' || msgButton2Content != ''" class="flex place-items-center gap-4 mt-3">
                    <button type="button" v-if="msgButton1Content != ''" @click="MBox.isMsgBoxButton1Click = true"
                        class="h-7 cursor-pointer rounded-md border border-gray-200 hover:bg-gray-50 transition w-13">{{ msgButton1Content }}</button>
                    <button type="button" v-if="msgButton2Content != ''" @click="MBox.isMsgBoxButton2Click = true"
                        class="h-7 cursor-pointer rounded-md border border-gray-200 hover:bg-gray-50 transition w-13">{{ msgButton2Content }}</button>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue';
import { storeToRefs } from 'pinia';
import { useStores } from '../../pinia/Stores';

const { MBox } = useStores();
const Animate = ref('animate-fade-in');
// const msgClass = ref('');
const msgStyle = ref('');

const boxVisable = ref(false)
const iconSize = ref(45)
const iconClass = ref("")
//为了动画同步，消息不和全局状态使用一个变量
const msgTitle = ref("")
const msgText = ref("")
const msgButton1Content = ref("");
const msgButton2Content = ref("");
//setTimeout ID
let timer: number | undefined
let timerExit: number | undefined

function box_exit() {
    clearTimeout(timer);
    clearTimeout(timerExit);
    //关动画
    Animate.value = 'animate-slide-out-left';
    //延时关，以免v-if直接关掉
    timerExit = setTimeout(() => {
        boxVisable.value = false;
        MBox.closeMsgBox();//避免直接操作全局状态塞状态action里了
        msgStyle.value = '';
        msgTitle.value = '';
        msgText.value = '';
        iconClass.value = '';
        msgButton1Content.value = '';
        msgButton2Content.value = '';
    }, 500)

}
let Duration = 10000;
function box_enter() {
    // 消除延时关闭
    clearTimeout(timer);
    clearTimeout(timerExit);
    // 根据状态弹出对应颜色
    if (MBox.isErrorBox) {
        iconClass.value = 'Error';//由统一函数管理
        msgStyle.value = 'border-red-400';
    }
    else if (MBox.isAcceptBox) {
        iconClass.value = 'Accept';
        msgStyle.value = 'border-green-400';
        Duration = 2500;
    }
    else if (MBox.isWarningBox) {
        iconClass.value = 'Warning';
        msgStyle.value = 'border-yellow-400';
    }
    else if (MBox.isInfoBox) {
        iconClass.value = 'Info';
        msgStyle.value = 'border-blue-400';
    }
    msgText.value = MBox.msgBoxText;
    msgTitle.value = MBox.msgBoxTitle;
    msgButton1Content.value = MBox.msgBoxButton1Content;
    msgButton2Content.value = MBox.msgBoxButton2Content;
    //弹出盒体和动画
    boxVisable.value = true;
    Animate.value = 'animate-fade-in';
    //10秒自动关比比比
    timer = setTimeout(() => {
        box_exit();
    }, Duration)

}
function msgBoxUser(Op: boolean) {
    if (Op) {
        box_enter();
    }
    else {
        box_exit();
    }
}
const { isErrorBox, isAcceptBox, isWarningBox, isInfoBox } = storeToRefs(MBox)
watch([isErrorBox, isAcceptBox, isWarningBox, isInfoBox], ([error, accept, warning, info]) => {
    msgBoxUser(error || accept || warning || info)
})
</script>

<style scoped lang='scss'>
@keyframes fade-in {
    from {
        opacity: 0;
        transform: translateX(100px);
    }

    to {
        opacity: 1;
        transform: translateX(0);
    }
}

.animate-fade-in {
    animation: fade-in 0.7s ease-in-out;
}

@keyframes slide-out-left {
    from {
        transform: translateX(0);
        opacity: 1;
    }

    to {
        transform: translateX(100%);
        opacity: 0;
    }
}

.animate-slide-out-left {
    animation: slide-out-left 0.5s ease-in-out forwards;
}
</style>
