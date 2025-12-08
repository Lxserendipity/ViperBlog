<template>
	<ScrollWrapper :displayScrollbar="displayScrollbar" class="h-full w-full">
		<div class="grid w-full grid-cols-1 gap-5 px-10 pb-15">
			<div
				class="flex w-full content-center justify-center text-xl text-gray-600"
				v-show="articles.length === 0"
			>
				还没有发表任何文章哟~
			</div>
			<div v-for="(article, index) in articles" :key="index" class="w-full">
				<div
					class="flex h-full w-full cursor-pointer flex-col rounded-2xl border-2 border-gray-200/30 bg-white p-8 shadow-md transition-all duration-300 hover:scale-101 hover:shadow-2xl"
					@click="router.push(`/article/${article.articleId}`)"
				>
					<div class="grid h-full grid-cols-1 grid-rows-[auto_1fr_20px] gap-4">
						<div class="flex">
							<span class="line-clamp-2 text-xl text-gray-800">
								<span class="mr-3">
									{{ article.title }}
								</span>
								<div class="my-auto inline-block">
									<div
										class="grid grid-cols-[auto_auto_auto_auto_auto] grid-rows-1 place-items-center gap-2"
									>
										<span
											v-for="tag in useTagControl(article.tags, 4)"
											class="grid"
											:key="tag"
										>
											<span
												class="font-ellipsis max-w-30 overflow-hidden rounded-md bg-blue-100 px-1 text-sm text-ellipsis whitespace-nowrap text-blue-800"
											>
												{{ tag }}
											</span>
										</span>
										<span
											v-if="article.tags.length - 4 > 0"
											class="rounded-md bg-gray-300 px-1 text-sm text-gray-900"
										>
											+{{ article.tags.length - 4 }}
										</span>
									</div>
								</div>
							</span>
						</div>

						<div class="mb-3 line-clamp-3 text-gray-500">
							{{ article.summary }}
						</div>
						<div class="flex items-end text-gray-700">
							<div class="w-full">
								<span>{{ article.publishedDate }}</span>
								<span class="ml-5">{{ article.readingTime }} min</span>
							</div>
							<div
								v-if="isAdmin || isMyProfile"
								class="inline-flex h-full w-full items-center justify-end"
							>
								<button
									@click.stop="
										router.push(`/article/editor/${article.articleId}`)
									"
									class="focus:shadow:lg h-8 w-20 transform cursor-pointer rounded-lg bg-gray-900 text-white transition duration-250 ease-in-out hover:scale-105 hover:bg-gray-800 hover:shadow-xl focus:bg-gray-900 focus:ring-2 focus:ring-gray-900 focus:ring-offset-2 active:scale-95"
								>
									修改文章
								</button>
							</div>
						</div>
					</div>
				</div>
			</div>
		</div>
	</ScrollWrapper>
</template>

<script setup lang="ts">
import { getUserArticles } from "../../api/Article.ts";
// import { useStores } from "../../pinia/Stores";
import { onMounted, ref, type Ref } from "vue";
import ScrollWrapper from "../wrappers/ScrollWrapper.vue";
import { useRouter } from "vue-router";
const router = useRouter();
const articles = ref([
	{
		articleId: "",
		title: "",
		publishedDate: "",
		category: "",
		tags: [],
		summary: "",
		coverLink: "",
		readingTime: "",
	},
]);
function useTagControl(tags: Array<string>, limit = 4) {
	const arr = tags || [];
	return arr.slice(0, Math.min(limit, arr.length));
}
const props = defineProps<{
	targetUsername: string;
	displayScrollbar: Ref<boolean>;
	isAdmin: boolean;
	isMyProfile: boolean;
}>();
async function getTargetArticles() {
	try {
		const response = await getUserArticles(props.targetUsername);
		console.log("Fetched articles:", response);
		articles.value = response.data.data;
	} catch (error) {
		console.error("Error fetching articles:", error);
	}
}
onMounted(() => {
	getTargetArticles();
});
</script>

<style scoped lang="scss"></style>
