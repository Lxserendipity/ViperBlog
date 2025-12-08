from pydantic import BaseModel, Field, validator, field_validator
from typing import Optional, List

class ArticleInfoCheck(BaseModel):
    title: str = Field(..., min_length=1, max_length=30)
    summary: str = Field(..., min_length=1, max_length=200)
    URL: str = Field(..., max_length=255)
    coverLink: str = Field(..., max_length=255)
    readingTime: int = Field(..., gt=1, le=750)
    category: Optional[str] = Field(default="未分类", max_length=255)
    tags: Optional[List[str]] = Field(default=[])

    @field_validator("tags")
    def validate_tags(cls, v):
        if not v:
            return v
        if len(v) > 10:
            raise ValueError("标签数量不能超过10个")
        for tag in v:
            if len(tag.strip()) > 10:
                raise ValueError(f"标签 '{tag}' 超过10字限制")
        # 存储时如果你还是想用逗号分隔，可以在这里 join
        return [tag.strip() for tag in v if tag.strip()]
