import codecs
from pathlib import Path


def _detect_encoding(file_path):
    """Return the file's text encoding, preserving BOM-based encodings."""
    raw = file_path.read_bytes()

    if raw.startswith(codecs.BOM_UTF8):
        return "utf-8-sig"
    if raw.startswith(codecs.BOM_UTF16_LE) or raw.startswith(codecs.BOM_UTF16_BE):
        return "utf-16"
    if raw.startswith(codecs.BOM_UTF32_LE) or raw.startswith(codecs.BOM_UTF32_BE):
        return "utf-32"

    for encoding in ("utf-8", "utf-16", "utf-32"):
        try:
            raw.decode(encoding)
            return encoding
        except UnicodeDecodeError:
            continue

    return "utf-8"


def apply_fix(repo_path, fix):
    """
    Apply a structured fix to a repository file.
    """

    repo = Path(repo_path)
    file_path = repo / fix["file"]
    action = fix.get("action", "replace")

    if action == "append":
        file_path.parent.mkdir(parents=True, exist_ok=True)
        if file_path.exists():
            encoding = _detect_encoding(file_path)
            content = file_path.read_text(encoding=encoding)
            if fix["new_text"].strip() and fix["new_text"].strip() not in content:
                file_path.write_text(content + ("\n" if content and not content.endswith("\n") else "") + fix["new_text"], encoding=encoding)
        else:
            file_path.write_text(fix["new_text"], encoding="utf-8")
        return {
            "success": True,
            "file": fix["file"],
            "message": "Dependency appended successfully"
        }

    if not file_path.exists():
        raise FileNotFoundError(
            f"File not found: {fix['file']}"
        )

    old_text = fix["old_text"]
    new_text = fix["new_text"]
    encoding = _detect_encoding(file_path)
    content = file_path.read_text(encoding=encoding)

    if old_text not in content:
        if new_text in content:
            return {
                "success": True,
                "file": fix["file"],
                "message": "Fix already applied"
            }
        raise ValueError(
            f"Expected text not found in {fix['file']}"
        )

    updated_content = content.replace(
        old_text,
        new_text,
        1
    )

    file_path.write_text(
        updated_content,
        encoding=encoding
    )

    return {
        "success": True,
        "file": fix["file"],
        "message": "Fix applied successfully"
    }