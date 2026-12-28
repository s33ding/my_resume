from portfolio import build, config, paths


def test_paths_are_absolute_and_inside_the_repository():
    assert paths.ROOT.is_dir() and (paths.ROOT / "portfolio").is_dir()
    assert paths.CSV_PATH.is_file()
    for value in (config.path_index_html, config.dash_html, config.path_resume_pdf):
        assert value.startswith(str(paths.ROOT))


def test_s3_keys_are_plain_file_names():
    assert config.file_name_resume == "roberto-resume.pdf"
    assert config.file_name_index_pt == "index-pt-br.html"
    assert "/" not in config.path_dash_html


def test_pdfs_are_copied_to_downloads_and_missing_ones_are_skipped(
    tmp_path, monkeypatch, capsys
):
    src = tmp_path / "a.pdf"
    src.write_bytes(b"%PDF")
    monkeypatch.setattr(build.Path, "home", lambda: tmp_path / "home")
    (tmp_path / "home").mkdir()
    monkeypatch.setattr(config, "path_resume_pdf", str(src))
    monkeypatch.setattr(config, "path_resume_pdf_pt", str(tmp_path / "missing.pdf"))
    build.copy_pdfs_to_downloads()
    assert (
        tmp_path / "home" / "Downloads" / "roberto-resume.pdf"
    ).read_bytes() == b"%PDF"
    assert "WARNING" in capsys.readouterr().out


def test_portuguese_build_uploads_three_files_only_when_enabled(monkeypatch, tmp_path):
    uploads = []
    monkeypatch.setattr(build, "generate_resume_tex_pt", lambda data, path: None)
    monkeypatch.setattr(build, "create_html_resume_pt", lambda data, path: None)
    monkeypatch.setattr(
        build.qrcode,
        "make",
        lambda text: type("Q", (), {"save": lambda self, p: None})(),
    )
    monkeypatch.setattr(
        build, "upload_file_to_s3", lambda *args: uploads.append(args[2])
    )
    monkeypatch.setattr(config, "upload", 0)
    build.build_resume_pt(config.resume_data_pt)
    assert uploads == []
    monkeypatch.setattr(config, "upload", 1)
    build.build_resume_pt(config.resume_data_pt)
    assert uploads == [
        "index-pt-br.html",
        "roberto-resume-pt-br.pdf",
        "qr_code-pt-br.png",
    ]


def test_full_build_invalidates_every_published_page(monkeypatch):
    calls = []
    monkeypatch.setattr(build, "build_resume_en", lambda data: calls.append("en"))
    monkeypatch.setattr(build, "build_resume_pt", lambda data: calls.append("pt"))
    monkeypatch.setattr(build, "copy_pdfs_to_downloads", lambda: calls.append("copy"))
    monkeypatch.setattr(build, "sync_certificates", lambda: calls.append("sync"))
    monkeypatch.setattr(build, "invalidate", lambda paths: calls.append(paths))
    monkeypatch.setattr(config, "upload", 1)
    build.main()
    paths = next(c for c in calls if isinstance(c, list))
    assert "/index.html" in paths and "/index-pt-br.html" in paths
    assert "/styles.css" in paths and "/roberto-resume.pdf" in paths
    assert calls.index(paths) < calls.index("copy")


def test_the_presentation_is_published_and_invalidated():
    assert config.file_name_presentation == "presentation.pdf"
    assert "/presentation.pdf" in build.published_paths()
    assert config.path_presentation_pdf.endswith("docs/presentation/portfolio.pdf")
