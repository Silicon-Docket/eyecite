from typing import Any, TypeVar

from eyecite.helpers import get_year
from eyecite.models import (
    CaseCitation,
    CaseReferenceToken,
    CitationToken,
    FullCaseCitation,
    FullJournalCitation,
    FullLawCitation,
    IdCitation,
    IdToken,
    ReferenceCitation,
    ResourceCitation,
    SectionToken,
    ShortCaseCitation,
    SupraCitation,
    SupraToken,
    UnknownCitation,
)
from eyecite.tokenizers import EDITIONS_LOOKUP

# So that each factory below returns the concrete citation class it was asked
# for, rather than the ResourceCitation base class.
ResourceCitationT = TypeVar("ResourceCitationT", bound=ResourceCitation)


def resource_citation(
    cls: type[ResourceCitationT],
    source_text: str,
    reporter: str,
    short: bool = False,
    year: int | None = None,
    index: int = 0,
    **kwargs: Any,
) -> ResourceCitationT:
    """Create a mock ResourceCitation."""
    metadata = kwargs.pop("metadata", {})
    groups = kwargs.pop("groups", {})
    groups.setdefault("reporter", kwargs.pop("reporter_found", reporter))
    edition = EDITIONS_LOOKUP[reporter][0]
    kwargs.setdefault("exact_editions", [edition])
    kwargs.setdefault("edition_guess", edition)
    if year:
        metadata["year"] = str(year)
    elif "year" in metadata:
        year = get_year(metadata["year"])
    # Avoid https://github.com/PyCQA/pylint/issues/3201
    # pylint: disable=unexpected-keyword-arg
    token = CitationToken(
        source_text,
        0,  # fake start offset
        99,  # fake end offset
        groups=groups,
        exact_editions=[edition],
        variation_editions=[],
        short=short,
    )
    return cls(token, index, metadata=metadata, year=year, **kwargs)


def case_citation(
    source_text: str | None = None,
    # `page`/`volume` accept None so that tests can build citations that are
    # missing them, the way real-world cites sometimes are.
    page: str | None = "1",
    reporter: str = "U.S.",
    volume: str | None = "1",
    short: bool = False,
    **kwargs: Any,
) -> CaseCitation:
    """Convenience function for creating mock CaseCitation objects."""
    metadata = kwargs.setdefault("metadata", {})
    groups = kwargs.setdefault("groups", {})
    if reporter == "U.S.":
        metadata.setdefault("court", "scotus")
    if not source_text:
        source_text = f"{volume} {reporter} {page}"
    if short:
        metadata.setdefault("pin_cite", page)
    groups.setdefault("volume", volume)
    groups.setdefault("page", page)
    cls = ShortCaseCitation if short else FullCaseCitation
    return resource_citation(cls, source_text, reporter, short, **kwargs)


def law_citation(
    source_text: str | None = None,
    reporter: str = "Mass. Gen. Laws",
    **kwargs: Any,
) -> FullLawCitation:
    """Convenience function for creating mock FullLawCitation objects."""
    return resource_citation(
        FullLawCitation, source_text or reporter, reporter, **kwargs
    )


def journal_citation(
    source_text: str | None = None,
    page: str | None = "1",
    reporter: str = "Minn. L. Rev.",
    volume: str | None = "1",
    **kwargs: Any,
) -> FullJournalCitation:
    """Convenience function for creating mock CaseCitation objects."""
    groups = kwargs.setdefault("groups", {})
    if not source_text:
        source_text = f"{volume} {reporter} {page}"
    groups.setdefault("volume", volume)
    groups.setdefault("page", page)
    return resource_citation(
        FullJournalCitation, source_text, reporter, **kwargs
    )


def id_citation(
    source_text: str | None = None, index: int = 0, **kwargs: Any
) -> IdCitation:
    """Convenience function for creating mock IdCitation objects."""
    return IdCitation(IdToken(source_text or "", 0, 99), index, **kwargs)


def reference_citation(
    source_text: str | None = None, index: int = 0, **kwargs: Any
) -> ReferenceCitation:
    """Convenience function for creating mock ReferenceCitation objects."""
    return ReferenceCitation(
        CaseReferenceToken(source_text or "", 0, 99), index, **kwargs
    )


def unknown_citation(
    source_text: str | None = None, index: int = 0, **kwargs: Any
) -> UnknownCitation:
    """Convenience function for creating mock UnknownCitation objects."""
    return UnknownCitation(
        SectionToken(source_text or "", 0, 99), index, **kwargs
    )


def supra_citation(
    source_text: str | None = None, index: int = 0, **kwargs: Any
) -> SupraCitation:
    """Convenience function for creating mock SupraCitation objects."""
    return SupraCitation(SupraToken(source_text or "", 0, 99), index, **kwargs)
