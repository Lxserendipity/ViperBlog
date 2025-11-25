<template>
	<div
		class="cs-header grid grid-cols-2 grid-rows-1 items-center justify-between border-gray-300 pr-10 shadow-2xl"
	>
		<!-- 左半边 -->
		<div class="flex place-items-center justify-self-start">
			<div
				:class="['cs-hamburger', { active: is_click }, 'cs-header__hbg']"
				@click="$emit('click_hbg')"
			>
				<div></div>
				<div></div>
				<div></div>
			</div>
			<span
				class="cs-header__title cursor-pointer text-[#252422] hover:text-blue-800"
				@click="router.push('/Home')"
			>
				Header
			</span>
		</div>
		<!-- 右半边 -->
		<div class="flex place-items-center gap-6 justify-self-end">
			<div>title2</div>
			<div>title3</div>
			<UserDropDown></UserDropDown>
			<div>title1</div>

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
