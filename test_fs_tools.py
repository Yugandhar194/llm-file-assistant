"""Quick checks for the four tools. Run: python test_fs_tools.py"""

import tempfile
from pathlib import Path

import fs_tools


def test_read_all_formats():
    for name in ("resume_john_doe.pdf", "resume_emily_chen.txt", "resume_aisha_khan.docx"):
        result = fs_tools.read_file(f"resumes/{name}")
        assert result["success"], result
        assert "Python" in result["content"]
        assert result["metadata"]["word_count"] > 20


def test_read_missing_and_unsupported():
    assert not fs_tools.read_file("resumes/nope.pdf")["success"]
    with tempfile.TemporaryDirectory() as d:
        bad = Path(d) / "x.xyz"
        bad.write_text("hi")
        assert "Unsupported" in fs_tools.read_file(str(bad))["error"]


def test_list_files_filter():
    all_files = fs_tools.list_files("resumes")
    pdfs = fs_tools.list_files("resumes", "pdf")  # dot is optional
    assert len(all_files) == 10 and len(pdfs) == 4
    assert {"name", "size_bytes", "modified"} <= set(all_files[0])
    assert "error" in fs_tools.list_files("no_such_dir")[0]


def test_write_creates_directories():
    with tempfile.TemporaryDirectory() as d:
        target = Path(d) / "a" / "b" / "out.txt"
        result = fs_tools.write_file(str(target), "hello")
        assert result["success"] and target.read_text() == "hello"


def test_search_case_insensitive_with_context():
    result = fs_tools.search_in_file("resumes/resume_john_doe.pdf", "python")
    assert result["success"] and result["total_matches"] >= 2
    assert "context" in result["matches"][0]
    assert fs_tools.search_in_file("resumes/resume_carlos_mendez.pdf", "python")["total_matches"] == 0
    assert not fs_tools.search_in_file("resumes/resume_john_doe.pdf", "  ")["success"]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok  ", name)
