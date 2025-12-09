<template>
	<div class="cs-header gap-5 border-gray-300 px-5 pr-7">
		<div class="grid grid-cols-2 grid-rows-1 place-items-center">
			<div
				:class="['cs-hamburger', { active: is_click }, 'cs-header__hbg', 'scale-80']"
				@click="$emit('click_hbg')"
			>
				<div></div>
				<div></div>
				<div></div>
			</div>
			<svg
				xmlns="http://www.w3.org/2000/svg"
				width="48"
				height="48"
				viewBox="0 0 24 24"
				fill="none"
				stroke="currentColor"
				stroke-width="2"
				stroke-linecap="round"
				stroke-linejoin="round"
				class="scale-85 cursor-pointer"
				@click="scrollToTop"
			>
				<!-- 上箭头 -->
				<path d="M12 20V5M5 12l7-7 7 7" />
			</svg>
		</div>

		<div
			class="flex cursor-pointer items-center transition-all duration-200 hover:scale-103"
			@click="router.push('/article/editor/new')"
		>
			<span class="mr-2 text-xl font-light text-[#fcc911dc]">+</span>
			<span class="flex items-center font-semibold"> 发布文章 </span>
		</div>
		<div>title3</div>
		<div class="w-max-50">
			<UserDropDown :dropDownPrevent="true"></UserDropDown>
		</div>

		<div>title1</div>
	</div>
</template>

<script setup lang="ts">
import UserDropDown from "../user-op/UserDropDown.vue";
import { useStores } from "../../pinia/Stores";
import { useRouter } from "vue-router";
const { AppFlow } = useStores();
defineProps<{ is_click: boolean }>();
defineEmits(["click_hbg"]);
const router = useRouter();
function scrollToTop() {
	AppFlow.backTop = true;
}
</script>

<style scoped lang="scss">
@include b(header) {
	display: flex;
	flex-direction: row;
	align-items: center;
	width: auto;
	height: 100%;
	border-radius: 20px;
	background-color: white;
	box-shadow: 2px 2px 20px rgba(173, 173, 173, 0.181);
}
</style>
