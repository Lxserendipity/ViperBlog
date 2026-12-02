<template>
  <transition name="login" appear>
    <div
      v-if="UserOpBox"
      class="fixed inset-0 z-40 grid place-items-center bg-gray-900/20 backdrop-blur-sm"
    >
      <div class="fixed inset-0 z-40" @click="!busy && exitUserOp()"></div>
      <transition name="login-menu" appear>
        <div v-if="UserOpInnerBox" class="w-max max-w-[calc(100vw-1rem)] min-w-0">
          <transition name="login-panel" mode="out-in">
            <div
              :key="AppFlow.whichUserOp"
              class="relative z-50 max-h-[calc(100dvh-1rem)] max-w-full overflow-y-auto rounded-2xl bg-white shadow-2xl"
            >
              <component :is="whichUserOpComponent" @busy="busy = $event" />
            </div>
          </transition>
        </div>
      </transition>
    </div>
  </transition>
</template>

<script setup lang="ts">
import { computed, ref, watch } from "vue";
import CloseAccount from "./CloseAccount.vue";
import Login from "./Login.vue";
import Register from "./Register.vue";
import EmailAccountForm from "./EmailAccountForm.vue";
import ResetPassword from "./ResetPassword.vue";
import { storeToRefs } from "pinia";
import TwoFactorAuth from "./TwoFactorAuth.vue";
import { useStores } from "../../pinia/Stores.ts";

const { AppFlow } = useStores();
const busy = ref(false);
const UserOpBox = ref(false);
const UserOpInnerBox = ref(false);
const { whichUserOp } = storeToRefs(AppFlow);

watch(whichUserOp, switch_store);

const PageList = [
  "Login",
  "EmailLogin",
  "Register",
  "CloseAccount",
  "Retrieve",
  "ResetPassword",
  "TwoFactorAuth",
];
function switch_store() {
  if (!AppFlow.whichUserOp) {
    exitUserOp();
  } else {
    if (PageList.includes(AppFlow.whichUserOp))
      UserOpInnerBox.value = UserOpBox.value = true;
  }
}

function exitUserOp() {
  AppFlow.whichUserOp = "";
  setTimeout(() => {
    UserOpBox.value = false;
  }, 50);
  UserOpInnerBox.value = false;
}

const whichUserOpComponent = computed(() => {
  switch (AppFlow.whichUserOp) {
    case "Login":
      return Login;
    case "CloseAccount":
      return CloseAccount;
    case "Register":
      return Register;
    case "EmailLogin":
    case "Retrieve":
      return EmailAccountForm;
    case "ResetPassword":
      return ResetPassword;
    case "TwoFactorAuth":
      return TwoFactorAuth;
    default:
      return null;
  }
});
</script>

<style scoped lang="scss">
@media (max-width: 640px) {
  :deep(.cs-form), :deep(.cs-form input), :deep(.cs-form textarea) { min-width: 0; max-width: 100%; }
  :deep(.cs-form__email), :deep(.cs-form__password), :deep(.cs-form__username) { width: 100%; }
  :deep(.p-8) { padding: 1rem; }
  :deep(.w-80) { max-width: 100%; }
}

.login-enter-from,
.login-leave-to {
  opacity: 0;
}

.login-enter-active,
.login-leave-active {
  transition: opacity 0.5s ease-in-out;
}

.login-enter-to,
.login-leave-from {
  opacity: 1;
}

//进入退出时的动画
.login-menu-enter-from,
.login-menu-leave-to {
  transform: scale(0.5);
}

.login-menu-enter-active,
.login-menu-leave-active {
  transition: transform 0.5s ease-in-out;
}

.login-menu-enter-to,
.login-menu-leave-from {
  transform: scale(1);
}

//组件切换的动画
.login-panel-enter-from,
.login-panel-leave-to {
  opacity: 0;
}

.login-panel-enter-active,
.login-panel-leave-active {
  transition: opacity 0.3s ease-out;
}

.login-panel-enter-to,
.login-panel-leave-from {
  opacity: 1;
}
</style>
