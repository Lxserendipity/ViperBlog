<template>
	<div class="h-full w-full bg-gray-900">
		<div
			class="grid h-[25vh] snap-start items-end justify-start px-65 pt-20"
		>
			<div
				class="grid h-auto w-83 grid-cols-[80px_80px_80px_80px] grid-rows-1 place-items-center rounded-2xl border-2 border-gray-500 p-1 text-xl text-white"
			>
				<div
					@click="childView = 'RecommendationsPostsView'"
					class="h-full w-full cursor-pointer rounded-xl px-1 py-2 text-center hover:bg-gray-600"
				>
					推荐
				</div>
				<div
					@click="childView = 'FollowerPostsView'"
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
					@click="childView = 'OfficialPostsView'"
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
import { computed, ref } from 'vue';
import RecommendationsPostsView from '../components/home-view/RecommendationsPostsView.vue';
const childView = ref('RecommendationsPostsView');
const childViewHandler = computed(() => {
	switch (childView.value) {
		case 'RecommendationsPostsView':
			return RecommendationsPostsView;
		case 'FollowerPostsView':
			return '';
		case 'SearchView':
			return '';
		case 'OfficialPostsView':
			return '';
	}
	return RecommendationsPostsView;
});
</script>
