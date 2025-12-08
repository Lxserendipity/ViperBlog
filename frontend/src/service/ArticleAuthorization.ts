export interface ArticleInput {
  title?: string;
  summary?: string;
  URL?: string;
  coverLink?: string;
  readingTime?: number;
  category?: string;
  tags?: string[];
}

export interface ValidationError {
  msgType: string;
  Title: string;
  Text: string;
}

// 标题验证
export function validateTitle(title: string) {
  if (!title || title.trim() === "") {
    return "标题不能为空";
  }
  if (title.length < 1 || title.length > 30) {
    return "标题长度须在1-30字之间";
  }
  return null;
}

// 摘要验证
export function validateSummary(summary: string) {
  if (!summary || summary.trim() === "") {
    return "摘要不能为空";
  }
  if (summary.length < 1 || summary.length > 200) {
    return "摘要长度须在1-200字之间";
  }
  return null;
}

// URL 验证
export function validateURL(url: string) {
  if (!url || url.trim() === "") {
    return "文章链接为空，请联系管理员";
  }
  if (url.length > 255) {
    return "文章链接过长，请联系管理员";
  }
  return null;
}

// 封面链接验证
export function validateCoverLink(coverLink: string) {
  if (!coverLink || coverLink.trim() === "") {
    return "封面不能为空，请重新上传封面";
  }
  if (coverLink.length > 255) {
    return "封面链接过长，请联系管理员";
  }
  return null;
}

// 阅读时长验证
export function validateReadingTime(readingTime: number) {
  if (!readingTime || isNaN(readingTime)) {
    return "阅读时长不能为空";
  }
  if (readingTime <= 1 || readingTime > 750) {
    return "阅读时长必须在 1-750 分钟之间";
  }
  return null;
}

// 分类验证
export function validateCategory(category: string) {
  if (category && category.length > 255) {
    return "分类名称过长，不能超过255字符";
  }
  return null;
}

// 标签验证
export function validateTags(tags: string[]) {
  if (!tags) return null;
  if (tags.length > 10) {
    return "标签数量不能超过10个";
  }
  for (const tag of tags) {
    if (tag.trim().length > 10) {
      return `标签 '${tag}' 超过10字限制`;
    }
  }
  return null;
}

// 总体验证入口
export function validateArticleInput(input: ArticleInput): ValidationError | undefined {
  if (input.title != undefined) {
    const titleError = validateTitle(input.title);
    if (titleError) {
      return { msgType: "Warning", Title: "标题格式错误", Text: titleError };
    }
  }

  if (input.summary != undefined) {
    const summaryError = validateSummary(input.summary);
    if (summaryError) {
      return { msgType: "Warning", Title: "摘要格式错误", Text: summaryError };
    }
  }

  if (input.coverLink != undefined) {
    const coverError = validateCoverLink(input.coverLink);
    if (coverError) {
      return { msgType: "Warning", Title: "封面为空", Text: coverError };
    }
  }

  if (input.readingTime != undefined) {
    const readingError = validateReadingTime(input.readingTime);
    if (readingError) {
      return { msgType: "Warning", Title: "阅读时长错误", Text: readingError };
    }
  }

  if (input.category != undefined) {
    const categoryError = validateCategory(input.category);
    if (categoryError) {
      return { msgType: "Warning", Title: "分类错误", Text: categoryError };
    }
  }

  if (input.tags != undefined) {
    const tagsError = validateTags(input.tags);
    if (tagsError) {
      return { msgType: "Warning", Title: "标签错误", Text: tagsError };
    }
  }

  // 如果没有错误，返回 undefined
  return undefined;
}
