<template>
	<div
		class="cs-header grid grid-cols-2 grid-rows-1 items-center justify-between border-gray-300 pr-2 shadow-2xl sm:pr-10"
	>
		<!-- 左半边 -->
		<div class="flex place-items-center gap-2 justify-self-start">
			<button type="button" aria-label="打开侧边栏" :aria-expanded="is_click"
				:class="['cs-hamburger', { active: is_click }, 'cs-header__hbg']"
				@click="$emit('click_hbg')"
			>
				<div></div>
				<div></div>
				<div></div>
			</button>
			<span
				class="cs-header__title cursor-pointer text-xl text-[#252422] transition-all duration-500 hover:text-blue-600"
				@click="router.push('/Home')"
			>
				LxsBBS
			</span>
		</div>
		<!-- 右半边 -->
		<div class="flex min-w-0 place-items-center gap-2 justify-self-end sm:gap-6">
			<div
				class="hidden cursor-pointer items-center transition-all duration-200 hover:scale-103 sm:flex"
				@click="router.push('/article/editor/new')"
			>
				<span class="mr-2 text-xl font-light text-blue-600" aria-hidden="true">+</span>
				<span class="flex items-center font-semibold"> 发布文章 </span>
			</div>
			<div class="w-max-50">
				<UserDropDown></UserDropDown>
			</div>

			<!-- <div class ="flex place-items-center justify-self-end gap-6 w-50"></div> -->
		</div>
	</div>
</template>

<script setup lang="ts">
import { useRouter } from "vue-router";
import UserDropDown from "../user-op/UserDropDown.vue";
const router = useRouter();
defineProps<{ is_click: boolean }>();
defineEmits(["click_hbg"]);
</script>

<style scoped lang="scss">
@include b(header) {
	display: flex;
	flex-direction: row;
	align-items: center;
	box-sizing: border-box;
	// background-color: #F7F9F9;
	width: 100%;
	height: 100%;

	@include e(hbg) {
		margin: 15px;
		z-index: 30;
	}

	@include e(title) {
		z-index: 30;
	}
}
</style>
