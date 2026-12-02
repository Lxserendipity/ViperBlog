<template>
	<span
		v-if="title || titleType === 'official'"
		:title="title ?? undefined"
		class="inline-block w-fit max-w-full justify-self-start truncate rounded px-2 py-0.5 align-middle text-sm leading-tight"
		:class="titleType === 'official' ? 'bg-amber-100 text-amber-900' : 'bg-gray-200 text-gray-800'"
	>
		{{ titleType === "official" ? (title ? `官方 · ${title}` : "官方") : title }}
	</span>
</template>

<script setup lang="ts">
import type { UserTitle } from "../../api/Admin";

defineProps<Partial<UserTitle>>();
</script>
