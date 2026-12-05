import abc
import dataclasses
import importlib.resources
import re


_LATIN_WORD = re.compile(r'[A-Za-z]{2,}')
# The unified ideographs, their first extension, and the compatibility ideographs.
_HAN_CHARACTER = re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]')
# Pairs of a Simplified character and its Traditional one, each used only in its own written form.
_SCRIPT_PAIRS = tuple(
    (line[0], line[1])
    for line in importlib.resources.files(__name__.rpartition('.')[0])
    .joinpath('chinese_script_pairs.txt')
    .read_text(encoding='utf-8')
    .splitlines()
    if line and not line.startswith('#')
)


class Script(abc.ABC):
    """A writing system, which counts the text written in it in its own unit, words or characters."""

    @property
    @abc.abstractmethod
    def unit(self) -> str:
        """What the script is counted in, in the plural, as a message names it."""

    @abc.abstractmethod
    def count(self, text: str) -> int:
        """How many units of the text are written in this script."""


class LatinScript(Script):
    """Latin letters, counted in words of two letters or more, since a lone letter is a symbol or a name."""

    @property
    def unit(self) -> str:
        return 'words'

    def count(self, text: str) -> int:
        return len(_LATIN_WORD.findall(text))


class HanScript(Script):
    """Chinese characters, counted one by one, since Chinese sets no space between its words."""

    @property
    def unit(self) -> str:
        return 'characters'

    def count(self, text: str) -> int:
        return len(_HAN_CHARACTER.findall(text))


@dataclasses.dataclass(frozen=True, slots=True)
class ProseLanguage:
    """A language a project writes its prose in, by its BCP 47 tag, with what text in it may carry from elsewhere."""

    tag: str
    name: str
    script: Script
    # The script a stray sentence from the other language is written in.
    foreign_script: Script
    # How many foreign units outweigh one unit of the language's own,
    # which is higher where the language borrows less, as English does from Chinese.
    foreign_weight: int
    # Characters only another written form of the language uses, such as Simplified ones in Traditional Chinese.
    foreign_characters: frozenset[str] = frozenset()


LATIN = LatinScript()
HAN = HanScript()

# The languages a project may declare, each set against the script a stray sentence in it comes in.
ENGLISH = ProseLanguage('en', 'English', LATIN, foreign_script=HAN, foreign_weight=2)
TRADITIONAL_CHINESE = ProseLanguage(
    'zh-Hant',
    'Traditional Chinese',
    HAN,
    foreign_script=LATIN,
    foreign_weight=1,
    foreign_characters=frozenset(simplified for simplified, _ in _SCRIPT_PAIRS),
)
SIMPLIFIED_CHINESE = ProseLanguage(
    'zh-Hans',
    'Simplified Chinese',
    HAN,
    foreign_script=LATIN,
    foreign_weight=1,
    foreign_characters=frozenset(traditional for _, traditional in _SCRIPT_PAIRS),
)
PROSE_LANGUAGES = {language.tag: language for language in (ENGLISH, TRADITIONAL_CHINESE, SIMPLIFIED_CHINESE)}
