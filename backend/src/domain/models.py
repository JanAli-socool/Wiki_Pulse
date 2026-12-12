from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class EditType(str, Enum):
    EDIT = "edit"
    NEW = "new"
    LOG = "log"
    CATEGORIZE = "categorize"
    EXTERNAL = "external"


WIKI_DOMAIN_MAP = {
    "en.wikipedia.org": "enwiki",
    "fr.wikipedia.org": "frwiki",
    "de.wikipedia.org": "dewiki",
    "es.wikipedia.org": "eswiki",
    "commons.wikimedia.org": "commonswiki",
    "www.wikidata.org": "wikidatawiki",
}


class Wiki(str, Enum):
    ENWIKI = "enwiki"
    FRWIKI = "frwiki"
    DEWIKI = "dewiki"
    ESWIKI = "eswiki"
    COMMONSWIKI = "commonswiki"
    WIKIDATAWIKI = "wikidatawiki"

    @classmethod
    def from_domain(cls, domain: str) -> "Wiki":
        domain_lower = domain.lower()
        wiki_value = WIKI_DOMAIN_MAP.get(domain_lower)
        if wiki_value:
            return cls(wiki_value)
        return cls.ENWIKI


class User(BaseModel):
    name: str
    is_bot: bool = False

    @property
    def is_anonymous(self) -> bool:
        return self.name.startswith("Anonymous") or self.name.isdigit()


class LengthChange(BaseModel):
    old: Optional[int] = None
    new: Optional[int] = None

    @property
    def delta(self) -> Optional[int]:
        if self.old is not None and self.new is not None:
            return self.new - self.old
        return None

    @property
    def deletion_ratio(self) -> float:
        if self.old and self.old > 0 and self.new is not None:
            return max(0.0, (self.old - self.new) / self.old)
        return 0.0


class RevisionInfo(BaseModel):
    old: Optional[int] = None
    new: Optional[int] = None


class EditEvent(BaseModel):
    id: int
    type: EditType
    title: str
    wiki: Wiki
    user: User
    comment: str = ""
    timestamp: datetime
    server_url: str
    length: Optional[LengthChange] = None
    revision: Optional[RevisionInfo] = None
    namespace: int = 0
    meta_request_id: Optional[str] = None

    @field_validator("timestamp", mode="before")
    @classmethod
    def parse_timestamp(cls, v):
        if isinstance(v, str):
            return datetime.fromisoformat(v.replace("Z", "+00:00"))
        if isinstance(v, (int, float)):
            if v > 10_000_000_000:
                v = v / 1000
            return datetime.fromtimestamp(v)
        return v

    @classmethod
    def from_raw_event(cls, raw: dict) -> "EditEvent":
        meta = raw.get("meta", {})
        domain = meta.get("domain", "en.wikipedia.org")
        wiki = Wiki.from_domain(domain)

        length_data = raw.get("length")
        revision_data = raw.get("revision")

        return cls(
            id=raw.get("id", 0),
            type=EditType(raw.get("type", "edit")),
            title=raw.get("title", ""),
            wiki=wiki,
            user=User(name=raw.get("user", ""), is_bot=raw.get("bot", False)),
            comment=raw.get("comment", ""),
            timestamp=raw.get("timestamp", 0),
            server_url=raw.get("server_url", ""),
            length=LengthChange(**(length_data or {})),
            revision=RevisionInfo(**(revision_data or {})),
            namespace=raw.get("namespace", 0),
            meta_request_id=meta.get("request_id"),
        )


class VerdictType(str, Enum):
    CLEAN = "clean"
    SUSPICIOUS = "suspicious"
    VANDALISM = "vandalism"


class VandalismVerdict(BaseModel):
    verdict: VerdictType
    confidence: float = Field(ge=0.0, le=1.0)
    reason: str
    heuristic_flags: list[str] = Field(default_factory=list)
    llm_reason: Optional[str] = None
    revision_id: Optional[int] = None

    @property
    def is_flagged(self) -> bool:
        return self.verdict in (VerdictType.SUSPICIOUS, VerdictType.VANDALISM)


class HeuristicResult(BaseModel):
    is_suspicious: bool
    confidence: float = Field(ge=0.0, le=1.0)
    flags: list[str] = Field(default_factory=list)


class PulseSummary(BaseModel):
    summary: str
    generated_at: datetime
    top_pages_count: int
    edits_in_window: int
    window_minutes: int = 5


class EditView(BaseModel):
    id: int
    type: EditType
    title: str
    wiki: Wiki
    user: str
    is_bot: bool
    comment: str
    timestamp: datetime
    vandalism: Optional[VandalismVerdict] = None
    length_delta: Optional[int] = None

    @classmethod
    def from_edit_event(cls, event: EditEvent, vandalism: Optional[VandalismVerdict] = None) -> "EditView":
        return cls(
            id=event.id,
            type=event.type,
            title=event.title,
            wiki=event.wiki,
            user=event.user.name,
            is_bot=event.user.is_bot,
            comment=event.comment,
            timestamp=event.timestamp,
            vandalism=vandalism,
            length_delta=event.length.delta if event.length else None,
        )


class StatsSnapshot(BaseModel):
    edits_per_minute: list[tuple[int, int]]
    top_pages: list[tuple[str, Wiki, int]]
    timestamp: datetime


class PageEditCount(BaseModel):
    title: str
    wiki: Wiki
    count: int


class EditsPerMinute(BaseModel):
    minute: int
    count: int