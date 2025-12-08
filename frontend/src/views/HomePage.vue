<template>
	<div class="h-full w-full bg-gray-900">
		<div class="grid h-[25vh] items-end justify-start px-65 pt-20">
			<div
				class="grid h-auto w-83 grid-cols-[80px_80px_80px_80px] grid-rows-1 place-items-center rounded-2xl border-2 border-gray-500 p-1 text-xl text-white"
			>
				<div
					@click="childView = 'RecommendationsArticlesView'"
					class="h-full w-full cursor-pointer rounded-xl px-1 py-2 text-center hover:bg-gray-600"
				>
					推荐
				</div>
				<div
					@click="childView = 'FollowerArticlesView'"
					class="h-full w-full cursor-pointer rounded-xl px-1 py-2 text-center hover:bg-gray-600"
				>
					关注
				</div>
				<div
					@click="childView = 'SearchView'"
					class="h-full w-full cursor-pointer rounded-xl px-1 py-2 text-center hover:bg-gray-600"
				>
					搜索
				</div>
				<div
					@click="childView = 'OfficialArticlesView'"
					class="h-full w-full cursor-pointer rounded-xl px-1 py-2 text-center hover:bg-gray-600"
				>
					官方
				</div>
			</div>
		</div>
		<div class="h-full w-full">
			<component :is="childViewHandler"></component>
		</div>
	</div>
</template>

<script setup lang="ts">
import { computed, ref } from "vue";
import RecommendationsArticlesView from "../components/home-view/RecommendationsArticlesView.vue";
const childView = ref("RecommendationsArticlesView");
const childViewHandler = computed(() => {
	switch (childView.value) {
		case "RecommendationsArticlesView":
			return RecommendationsArticlesView;
		case "FollowerArticlesView":
			return "";
		case "SearchView":
			return "";
		case "OfficialArticlesView":
			return "";
	}
	return RecommendationsArticlesView;
});
</script>
