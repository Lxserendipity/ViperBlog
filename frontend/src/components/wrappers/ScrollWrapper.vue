<template>
  <div
    class="detail_box h-full w-full pl-2"
    :class="scrollStyle"
    @mouseenter="isHoverScrollElement = true"
    @mouseleave="isHoverScrollElement = false"
  >
    <slot></slot>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, type Ref } from "vue";

const isHoverScrollElement = ref(false);

const Props = defineProps<{
  displayScrollbar?: Ref<boolean>;
  openStyle?: Ref<string>;
  closeStyle?: Ref<string>;
}>();
const scrollStyle = computed(() => {
  if (
    isHoverScrollElement.value &&
    (Props.displayScrollbar?.value == null ||
      Props.displayScrollbar.value == true)
  ) {
    if (Props.openStyle) {
      return Props.openStyle;
    }
    return "overflow-y-auto";
  } else {
    if (Props.closeStyle) {
      return Props.closeStyle;
    }
    return "overflow-y-hidden";
  }
});
</script>

<style scoped lang="scss">
.detail_box {
  scrollbar-gutter: stable;
}
@media (pointer: coarse) {
  .detail_box { overflow-y: auto; }
}
</style>
