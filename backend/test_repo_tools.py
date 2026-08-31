from pathlib import Path

from tools.repo_tools import list_files, read_file, search_code


def test_list_files_returns_repo_files(tmp_path):
    (tmp_path / "alpha.txt").write_text("hello", encoding="utf-8")
    (tmp_path / "nested").mkdir()
    (tmp_path / "nested" / "beta.txt").write_text("world", encoding="utf-8")

    files = list_files(tmp_path)

    assert "alpha.txt" in files
    assert "nested/beta.txt" in files


def test_read_file_reads_utf8_content(tmp_path):
    file_path = tmp_path / "notes.txt"
    file_path.write_text("hello from file", encoding="utf-8")

    content = read_file(tmp_path, "notes.txt")

    assert content == "hello from file"


def test_search_code_finds_keyword(tmp_path):
    (tmp_path / "a.py").write_text("print('Flask is here')\n", encoding="utf-8")
    (tmp_path / "b.txt").write_text("hello world\n", encoding="utf-8")

    matches = search_code(tmp_path, "Flask")

    assert "a.py" in matches
    assert "b.txt" not in matches