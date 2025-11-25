<template>
	<div
		class="cs-header grid-cols-auto grid grid-rows-1 place-items-center gap-5 border-gray-300 px-5"
	>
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

		<div>title2</div>
		<div>title3</div>
		<UserDropDown :dropDownPrevent="true"></UserDropDown>
		<div>title1</div>
	</div>
</template>

<script setup lang="ts">
import UserDropDown from "../user-op/UserDropDown.vue";
import { useStores } from "../../pinia/Stores";
const { AppFlow } = useStores();
defineProps<{ is_click: boolean }>();
defineEmits(["click_hbg"]);
function scrollToTop() {
	AppFlow.backTop = true;
}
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
}
</style>
