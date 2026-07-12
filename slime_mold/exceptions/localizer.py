import locale
from pathlib import Path


class Localizer:
    """多语言报错文本加载器。检测系统语言，加载 .lang 文件。缺失时降级英语 + 道歉。"""

    _fallback = "en_US"
    _lang_dir = Path(__file__).parent / "lang"

    _locale_map = {
        "chinese (simplified)_china": "zh_CN",
        "chinese (traditional)_taiwan": "zh_TW",
        "chinese (simplified)_singapore": "zh_CN",
        "chinese (traditional)_hong kong sar": "zh_TW",
        "german_germany": "de_DE",
        "french_france": "fr_FR",
        "japanese_japan": "ja_JP",
        "korean_korea": "ko_KR",
    }

    def __init__(self) -> None:
        self._texts = {}
        self._load()

    def _detect_language(self) -> str:
        try:
            lang, _ = locale.getlocale()
            if lang:
                normalized = lang.lower()
                if normalized in self._locale_map:
                    return self._locale_map[normalized]
                return normalized.replace("-", "_")
        except (ValueError, AttributeError):
            pass

        import os
        for var in ("LANG", "LANGUAGE", "LC_ALL"):
            val = os.environ.get(var)
            if val:
                return val.split(".")[0].replace("-", "_")

        return self._fallback

    def _load(self) -> None:
        detected = self._detect_language()

        # 大小写不敏感匹配 .lang 文件
        lang_dir = self._lang_dir
        if lang_dir.exists():
            available = {}
            for f in lang_dir.glob("*.lang"):
                available[f.stem.lower()] = f

            matched = available.get(detected.lower())
            if matched:
                self._texts = self._parse(matched)
                return

        # 未匹配：加载英语兜底
        fallback_file = lang_dir / f"{self._fallback}.lang"
        if fallback_file.exists():
            self._texts = self._parse(fallback_file)

        # 附加道歉
        self._texts["_apology"] = (
            f"It has been detected that your language is {detected}. "
            f"However, SlimeMold v0.3.0 does not yet support your language. "
            f"We sincerely apologize for this."
        )

    def _parse(self, filepath: Path) -> dict:
        texts = {}
        if not filepath.exists():
            return texts
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    key, val = line.split("=", 1)
                    texts[key.strip()] = val.strip()
        return texts

    def get(self, key: str, **kwargs) -> str:
        text = self._texts.get(key, key)
        if kwargs:
            text = text.format(**kwargs)
        apology = self._texts.get("_apology", "")
        if apology and key != "_apology":
            return f"{text}\n[SlimeMold Notice] {apology}"
        return text


localizer = Localizer()