<template>
	<div class="h-full w-full">
		<div class="fixed z-100 mt-[60px] ml-100 text-red-900">
			{{ AppFlow.scrollRate }}
		</div>
		<div class="fixed z-100 mt-[60px] ml-200 text-red-900">
			{{ AppFlow.scrollTop }}
		</div>
		<div class="fixed text-blue-900">
			{{ route.fullPath }}
		</div>
		<div
			class="h-full w-full [scroll-snap-type:y_proximity] overflow-x-hidden overflow-y-auto bg-[#EEF0F2]"
			ref="scrollElement"
			@scroll="updateScroll"
		>
			<RouterView />
		</div>
	</div>
</template>

<script setup lang="ts">
import { ref, watch } from "vue";
import { RouterView, useRoute } from "vue-router";
import { useStores } from "../pinia/Stores";
const route = useRoute();
const scrollElement = ref<HTMLElement | null>();
const { AppFlow } = useStores();
const lastTime = ref(Date.now());
function pre(e: WheelEvent) {
	e.preventDefault();
}
function updateScroll() {
	if (scrollElement.value) {
		let clientHeight = scrollElement.value.clientHeight; //浏览器高度
		let scrollHeight = scrollElement.value.scrollHeight;
		AppFlow.scrollTop = scrollElement.value.scrollTop;
		AppFlow.scrollRate = AppFlow.scrollTop / (scrollHeight - clientHeight);
	}
}
watch(
	() => AppFlow.backTop,
	(newVal) => {
		if (newVal) {
			scrollElement.value?.scrollTo({ top: 0, behavior: "smooth" });
			AppFlow.backTop = false;
		}
	}
);
</script>

<style scoped lang="scss"></style>
