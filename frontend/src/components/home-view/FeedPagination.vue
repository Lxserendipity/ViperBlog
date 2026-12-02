<template>
	<nav v-if="pages > 1" aria-label="文章分页" class="flex flex-wrap items-center justify-center gap-3 py-6 text-sm text-gray-700">
		<button :disabled="page <= 1" @click="emit('select', page - 1)">上一页</button>
		<span aria-live="polite">第 {{ page }} / {{ pages }} 页</span>
		<button :disabled="page >= pages" @click="emit('select', page + 1)">下一页</button>
	</nav>
</template>

<script setup lang="ts">
defineProps<{ page: number; pages: number }>();
const emit = defineEmits<{ select: [page: number] }>();
</script>

<style scoped>
button { min-height: 2.5rem; padding: 0 0.85rem; border: 1px solid #9ca3af; border-radius: 0.6rem; }
button:disabled { opacity: 0.45; }
button:enabled:hover { background: #e5e7eb; }
</style>
