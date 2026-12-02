<template>
	<RouterLink
		class="article-card group grid min-w-0 rounded-2xl border border-gray-300 p-1 transition-colors hover:border-gray-500 hover:bg-black/3"
		:class="{ 'article-row': horizontal }"
		:to="`/article/${item.articleId}`"
	>
		<div class="cover overflow-hidden rounded-xl">
			<img
				:src="item.coverLink ? `${resourcesURL ?? ''}${item.coverLink}` : defaultCover"
				alt=""
				loading="lazy"
				@error="useDefaultCover"
				class="h-full w-full object-cover transition-transform duration-500 group-hover:scale-105"
			/>
		</div>
		<div class="card-copy flex min-w-0 flex-col items-start gap-2 p-4">
			<h2 class="line-clamp-2 text-lg leading-snug font-semibold break-words text-gray-800">{{ item.title }}</h2>
			<p class="line-clamp-2 text-sm break-words text-gray-600">{{ item.summary }}</p>
			<div v-if="item.tags.length" class="tags flex max-w-full flex-wrap gap-1.5">
				<span v-for="tag in item.tags.slice(0, 3)" :key="tag" class="max-w-26 truncate rounded-md bg-blue-100 px-1.5 text-xs text-blue-800">
					{{ tag }}
				</span>
			</div>
			<div class="mt-auto flex max-w-full flex-wrap items-baseline gap-x-3 gap-y-0.5 pt-1 text-xs text-gray-600">
				<span v-if="!grouped" class="max-w-full truncate">{{ item.authorNickname }}</span>
				<time :datetime="item.publishedAt">{{ item.publishedAt.slice(0, 16).replace("T", " ") }}</time>
				<span>{{ item.readingTime }} 分钟</span>
			</div>
		</div>
	</RouterLink>
</template>

<script setup lang="ts">
import type { ArticleListItem } from "../../api/Article";

type CardArticle = Pick<ArticleListItem, "articleId" | "title" | "summary" | "tags" | "coverLink" | "authorNickname" | "publishedAt" | "readingTime">;
defineProps<{ item: CardArticle; horizontal?: boolean; grouped?: boolean }>();
const resourcesURL = import.meta.env.VITE_RESOURCES_URL;
const defaultCover = "/article-placeholder.svg";

function useDefaultCover(event: Event) {
	const image = event.target as HTMLImageElement;
	if (!image.src.endsWith(defaultCover)) image.src = defaultCover;
}
</script>

<style scoped>
.article-card { grid-template-rows: auto 1fr; }
.cover { aspect-ratio: 16 / 9; }
.article-row { grid-template: auto / clamp(8rem, 22%, 12rem) minmax(0, 1fr); }
.article-row .cover { aspect-ratio: auto; min-height: 8rem; position: relative; }
.article-row .cover img { position: absolute; inset: 0; }
@media (max-width: 560px) {
	.article-row { grid-template-columns: clamp(5rem, 25%, 8rem) minmax(0, 1fr); }
	.article-row .card-copy { padding: 0.5rem 0.65rem; }
	.article-row .tags { display: none; }
	.article-row h2 { font-size: 1rem; }
}
</style>
