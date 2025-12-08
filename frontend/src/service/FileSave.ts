
export function blobToUniquePng(blob: Blob): File {
  // 生成唯一时间戳文件名
  const timestamp = Date.now();
  const fileName = `${timestamp}.png`;

  // 强制转换为 PNG 类型
  return new File([blob], fileName, { type: "image/png" });
}
