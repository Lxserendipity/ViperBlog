<template>
  <div class="grid gap-5 p-8">
    <div>
      <div class="text-xl leading-relaxed font-medium">二次验证</div>
      <div class="mb-5 w-80 text-sm text-gray-500">请再次验证密码。</div>
      <hr class="w-full border-gray-200" />
    </div>
    <button
      @click="AppFlow.toPage('')"
      class="absolute top-8 right-8 cursor-pointer transition hover:scale-110 active:scale-95"
    >
      <svg
        xmlns="http://www.w3.org/2000/svg"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
        stroke-linecap="round"
        stroke-linejoin="round"
        class="h-7 w-7"
      >
        <line x1="18" y1="6" x2="6" y2="18" />
        <line x1="6" y1="6" x2="18" y2="18" />
      </svg>
    </button>
    <form
      novalidate
      @submit.prevent="userInfoCheck()"
      class="cs-form grid auto-cols-fr grid-cols-1 gap-y-5"
    >
      <div>
        <div class="block h-7 text-sm font-medium text-gray-700">当前用户</div>
        <div class="text-2xl">
          {{ GUInfo.username }}
        </div>
      </div>
      <div>
        <!--密码-->
        <div class="mb-2">
          <label for="psw" class="block h-7 text-sm font-medium text-gray-700"
            >密码</label
          >
          <input
            v-model="password"
            placeholder="••••••••"
            id="psw"
            type="password"
            required
            class="cs-form__psw w-full rounded-xl border-1 border-gray-400 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
          />
        </div>
      </div>
      <hr class="w-full border-gray-200" />
      <!-- 登录按钮 -->
      <div>
        <button
          type="submit"
          class="focus:shadow:lg mt-2 h-10 w-full transform cursor-pointer rounded-xl bg-gray-900 text-white transition duration-250 ease-in-out hover:scale-105 hover:bg-gray-800 hover:shadow-xl focus:bg-gray-900 focus:ring-2 focus:ring-gray-900 focus:ring-offset-2 active:scale-95"
        >
          继续
        </button>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { validateInput } from "../../service/UserAuthorization";
import { twoFactorAuth } from "../../api/User.ts";
import { useStores } from "../../pinia/Stores.ts";

const { AppFlow, GUInfo, MBox } = useStores();
const password = ref("");

async function userInfoCheck() {
  //验证码没写，搭了个框架
  const checkInfo = validateInput({ password: password.value });
  if (!checkInfo) {
    await twoFactorAuth({ password: password.value })
      .then(() => {
        MBox.useMsgBox("Accept", "验证通过", "请进行下一步操作");
        GUInfo.isUserRecoveringPassword = true;
        AppFlow.toPage(AppFlow.afterAuthPage);
        AppFlow.afterAuthPage = "";
      })
      .catch((error) => {
        if (error.response.data.code == 100105) {
          console.log(error.response);
          MBox.useMsgBox("Error", "操作过期", "请重新验证");
          AppFlow.toPage("");
        }
        if (error.response.data.code == 100107) {
          MBox.useMsgBox("Error", "密码错误", "请重新输入");
        } else {
          MBox.useMsgBox("Error", "未知错误", "查看后端");
        }
      });
  } else {
    MBox.useMsgBox(checkInfo.msgType, checkInfo.Title, checkInfo.Text);
  }
}
</script>

<style scoped lang="scss"></style>
