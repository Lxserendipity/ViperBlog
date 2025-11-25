<template>
  <div class="grid gap-5 p-8">
    <div>
      <div class="text-xl leading-relaxed font-medium">欢迎回来</div>
      <div class="text-sm text-gray-500">使用凭证登录继续</div>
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
      <!-- 邮箱 -->
      <div>
        <label for="account" class="block h-7 text-sm font-medium text-gray-700"
          >登录凭证</label
        >
        <input
          v-model="account"
          placeholder="请输入用户名或邮箱地址"
          type="text"
          id="account"
          required
          class="Account w-100 rounded-xl border border-gray-400 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
        />
      </div>
      <!-- 密码 -->
      <div>
        <label for="psw" class="block h-7 text-sm font-medium text-gray-700"
          >密码</label
        >
        <input
          v-model="password"
          placeholder="••••••••"
          id="psw"
          type="password"
          required
          class="cs-form__psw w-100 rounded-xl border border-gray-400 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
        />
      </div>
      <!-- 记住我+忘记密码-->
      <div class="inline-flex w-full items-center justify-between">
        <label
          for="rememberme"
          class="inline-flex place-items-center gap-2 text-sm text-gray-800"
        >
          <input
            v-model="rememberMe"
            id="rememberme"
            type="checkbox"
            class="h-4 w-4 cursor-pointer rounded border-gray-300 text-gray-900 focus:text-gray-900/20"
          />
          记住我
        </label>
        <div
          @click="AppFlow.toPage('Retrieve')"
          class="cursor-pointer text-sm text-gray-700/80 hover:text-gray-900"
        >
          忘记密码？
        </div>
      </div>
      <!-- 登录按钮 -->
      <div>
        <button
          type="submit"
          class="focus:shadow:lg h-10 w-full transform cursor-pointer rounded-xl bg-gray-900 text-white transition duration-250 ease-in-out hover:scale-105 hover:bg-gray-800 hover:shadow-xl focus:bg-gray-900 focus:ring-2 focus:ring-gray-900 focus:ring-offset-2 active:scale-95"
        >
          登录
        </button>
      </div>
    </form>
    <!-- 第三方 -->
    <div
      class="relative grid h-4 grid-cols-[1fr_auto_1fr] grid-rows-1 items-center justify-center pt-1.5"
    >
      <hr class="border-t border-gray-300" />
      <span class="flex w-auto justify-center px-3 text-xs text-gray-500"
        >或使用</span
      >
      <hr class="border-t border-gray-300" />
    </div>

    <div class="grid grid-cols-3 gap-3">
      <button
        type="button"
        class="h-10 cursor-pointer rounded-lg border border-gray-200 transition hover:bg-gray-50"
      >
        接口1(不会)
      </button>
      <button
        type="button"
        class="h-10 cursor-pointer rounded-lg border border-gray-200 transition hover:bg-gray-50"
      >
        接口2(不会)
      </button>
      <button
        type="button"
        class="h-10 cursor-pointer rounded-lg border border-gray-200 transition hover:bg-gray-50"
      >
        接口3(不会)
      </button>
    </div>
    <!-- 注册跳转 -->
    <div
      class="flex items-center justify-center text-sm font-light text-gray-400"
    >
      <span>还没有账号？</span>
      <span
        @click="AppFlow.toPage('Register')"
        class="cursor-pointer transition hover:font-medium hover:text-gray-900 hover:underline"
        >创建一个</span
      >
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import {
  validateEmail,
  validateInput,
  validateUsername,
} from "../../service/UserAuthorization";
import { loginUser } from "../../api/User";
import { useStores } from "../../pinia/Stores";

const { GUInfo, MBox, AppFlow } = useStores();
const password = ref("");
const account = ref("");
const rememberMe = ref(false);

const userInfo = ref<{
  password: string;
  email?: string;
  username?: string;
}>({
  password: "",
});

async function userInfoCheck() {
  const checkInfo = validateInput({
    account: account.value,
    password: password.value,
  });
  if (!checkInfo) {
    userInfo.value.password = password.value;
    if (!validateEmail(account.value)) {
      userInfo.value.email = account.value;
    } else if (!validateUsername(account.value)) {
      userInfo.value.username = account.value;
    }

    await loginUser(userInfo.value)
      .then((response) => {
        console.log(response.data);
        MBox.useMsgBox(
          "Accept",
          "登录成功",
          "欢迎回来" + response.data.data.username,
        );
        GUInfo.Login(response.data.data);
        AppFlow.toPage("");
      })
      .catch((error) => {
        console.log(error.response.data);
        const errorCode = error.response.data.code;
        if (errorCode == 100102) {
          MBox.useMsgBox(
            "Error",
            "输入格式错误",
            "后端检查了前端没检查，或传参出错",
          );
        } else if (errorCode == 100106) {
          MBox.useMsgBox("Error", "用户不存在", "请核对您的登录凭证与密码");
        } else if (errorCode == 100107) {
          MBox.useMsgBox("Error", "密码错误", "请核对您的登录凭证与密码");
        } else if (errorCode == 100108) {
          MBox.useMsgBox("Error", "用户已登录", "请不要重复登录");
        }
      });
  } else {
    MBox.useMsgBox(checkInfo.msgType, checkInfo.Title, checkInfo.Text);
  }
}

// function Login
</script>

<style scoped lang="scss"></style>
