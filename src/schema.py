from pydantic import BaseModel, Field


class CVData(BaseModel):
    """Fields extracted from an Arabic or English CV."""

    full_name: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    education: list[str] = Field(default_factory=list)
    experience: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    languages: list[str] = Field(default_factory=list)
