from pydantic import BaseModel, ConfigDict

from ._base import ToolResult


class SubmitUrlData(BaseModel):
    """Bing returns no payload (void); `data` stays None on success."""

    model_config = ConfigDict(extra="allow")


class SubmitUrlResult(ToolResult):
    data: SubmitUrlData | None = None


class SubmitUrlBatchData(BaseModel):
    """Bing returns no payload (void); `data` stays None on success."""

    model_config = ConfigDict(extra="allow")


class SubmitUrlBatchResult(ToolResult):
    data: SubmitUrlBatchData | None = None


class UrlSubmissionQuotaData(BaseModel):
    model_config = ConfigDict(extra="allow")

    DailyQuota: int | None = None
    MonthlyQuota: int | None = None


class UrlSubmissionQuotaResult(ToolResult):
    data: UrlSubmissionQuotaData | None = None


class ContentSubmissionQuotaData(BaseModel):
    model_config = ConfigDict(extra="allow")

    DailyQuota: int | None = None
    MonthlyQuota: int | None = None


class ContentSubmissionQuotaResult(ToolResult):
    data: ContentSubmissionQuotaData | None = None


class SubmitContentData(BaseModel):
    """Bing returns no payload (void); `data` stays None on success."""

    model_config = ConfigDict(extra="allow")


class SubmitContentResult(ToolResult):
    data: SubmitContentData | None = None
