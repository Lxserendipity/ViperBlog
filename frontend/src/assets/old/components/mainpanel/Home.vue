<template>
  <div class="ad-popup" v-if="visible">
    <div class="popup-content">
      <h3>限时优惠！</h3>
      <p>现在注册即可获得 50 元优惠券！</p>
      <button @click="closePopup">关闭</button>
    </div>
  </div>
</template>

<script>
export default {
  props: ['visible'],
  methods: {
    closePopup() {
      this.$emit('close');
    }
  }
}
</script>

<style scoped>
.ad-popup {
  position: fixed;
  bottom: 20px;
  right: 20px;
  background: #fff;
  border: 1px solid #ccc;
  box-shadow: 0 0 10px rgba(0,0,0,0.3);
  padding: 20px;
  z-index: 1000;
  animation: fadeIn 0.5s ease;
}
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>