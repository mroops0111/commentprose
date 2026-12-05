import dataclasses
import functools
import pathlib
import urllib.parse
import urllib.request

from .baseline import Baseline
from .position import PositionMap


@dataclasses.dataclass(frozen=True)
class Document:
    """A file in memory, whose version counts the edits applied to it.

    A document with a baseline is under review as a change, so a check reads only the prose the change touched.
    """

    uri: str
    text: str
    language_id: str
    version: int = 0
    baseline: Baseline | None = None

    @property
    def path(self) -> pathlib.Path:
        """The file the document stands for, read back from its URI, which escapes a character such as a space."""
        return pathlib.Path(urllib.request.url2pathname(urllib.parse.urlparse(self.uri).path))

    @functools.cached_property
    def positions(self) -> PositionMap:
        return PositionMap(self.text)

    def with_text(self, text: str, version: int | None = None) -> 'Document':
        return dataclasses.replace(
            self,
            text=text,
            version=self.version + 1 if version is None else version,
        )
