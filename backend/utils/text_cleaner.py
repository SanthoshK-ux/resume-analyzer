import re, unicodedata
class TextCleaner:
    def clean(self, text: str) -> str:
        text = unicodedata.normalize("NFKD", text)
        lines = [re.sub(r"[ \t]+", " ", l).strip() for l in text.split("\n")]
        text = re.sub(r"\n{3,}", "\n\n", "\n".join(lines))
        text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
        for b in ["•","●","◦","▸","▪","◼","✓","✔","➤","–","—"]:
            text = text.replace(b, "-")
        return text.strip()
    def tokenize(self, text: str) -> list:
        return re.findall(r"\b[a-zA-Z0-9+#./-]{2,}\b", text.lower())
