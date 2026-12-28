from portfolio import publish_site
from portfolio import s3 as s3_module


class FakeS3:
    def __init__(self, existing=()):
        self.existing = list(existing)
        self.uploads = []

    def upload_file(self, path, bucket, key, ExtraArgs):
        self.uploads.append((key, ExtraArgs))

    def get_paginator(self, name):
        keys = self.existing
        return type(
            "P",
            (),
            {"paginate": lambda self, **kw: [{"Contents": [{"Key": k} for k in keys]}]},
        )()


def _patch_s3(monkeypatch, client):
    class Session:
        def __init__(self, profile_name):
            assert profile_name == "s33ding"

        def client(self, service, region_name):
            return client

    monkeypatch.setattr(s3_module.boto3, "Session", Session)


def test_upload_sets_public_read_and_content_type(tmp_path, monkeypatch):
    s3 = FakeS3()
    _patch_s3(monkeypatch, s3)
    f = tmp_path / "dash.html"
    f.write_text("x")
    url = s3_module.upload_file_to_s3(str(f), "robertomdiniz", "dash.html")
    assert s3.uploads == [
        ("dash.html", {"ACL": "public-read", "ContentType": "text/html"})
    ]
    assert url == "https://robertomdiniz.s3.us-east-1.amazonaws.com/dash.html"


def test_upload_returns_none_on_failure(tmp_path, monkeypatch):
    s3 = FakeS3()
    s3.upload_file = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("denied"))
    _patch_s3(monkeypatch, s3)
    assert s3_module.upload_file_to_s3(str(tmp_path / "x.pdf"), "b", "x.pdf") is None


def test_sync_uploads_only_missing_files_with_the_prefix(tmp_path, monkeypatch):
    (tmp_path / "sub").mkdir()
    (tmp_path / "a.pdf").write_text("a")
    (tmp_path / "sub" / "b.png").write_text("b")
    s3 = FakeS3(existing=["accomplishments/a.pdf"])
    _patch_s3(monkeypatch, s3)
    assert (
        s3_module.sync_folder_to_s3(str(tmp_path), "s33ding", "accomplishments") is True
    )
    assert [k for k, _ in s3.uploads] == ["accomplishments/sub/b.png"]
    assert s3.uploads[0][1]["ContentType"] == "image/png"


def test_publish_invalidates_both_distributions(monkeypatch):
    calls = []

    class CF:
        def create_invalidation(self, DistributionId, InvalidationBatch):
            calls.append((DistributionId, InvalidationBatch["Paths"]["Items"]))
            return {"Invalidation": {"Id": "I1"}}

    class Session:
        def __init__(self, profile_name):
            assert profile_name == "s33ding"

        def client(self, service, region_name):
            assert service == "cloudfront"
            return CF()

    monkeypatch.setattr(publish_site.boto3, "Session", Session)
    publish_site.invalidate(["/dash.html"])
    assert sorted(c[0] for c in calls) == ["E1NVC0NOL5UQX4", "E1XVPIK51EHMAD"]
    assert all(c[1] == ["/dash.html"] for c in calls)


def test_svg_and_font_uploads_get_the_right_content_type(tmp_path, monkeypatch):
    s3 = FakeS3()
    _patch_s3(monkeypatch, s3)
    for name in ("icon.svg", "font.woff2"):
        path = tmp_path / name
        path.write_text("x")
        s3_module.upload_file_to_s3(str(path), "b", name)
    types = {key: extra["ContentType"] for key, extra in s3.uploads}
    assert types == {"icon.svg": "image/svg+xml", "font.woff2": "font/woff2"}


def test_site_assets_are_the_stylesheet_fonts_and_aws_icons():
    from portfolio import config

    keys = [key for _, key in s3_module.site_asset_files(str(config.ROOT / "site"))]
    assert keys[0] == "styles.css"
    assert "media/fonts/orbitron-700.woff2" in keys
    assert "media/aws/lambda.svg" in keys
    assert all(not key.endswith(".md") for key in keys)


def test_publish_uploads_assets_and_invalidates_the_stylesheet(monkeypatch):
    calls = []
    monkeypatch.setattr(publish_site, "accomplishments_html", lambda **kw: None)
    monkeypatch.setattr(publish_site, "dash_html", lambda **kw: None)
    monkeypatch.setattr(publish_site, "load_transcript_from_dynamodb", lambda: [])
    monkeypatch.setattr(publish_site, "load_pdi_monthly", lambda: {})
    monkeypatch.setattr(publish_site, "load_private_monthly", lambda: {})
    monkeypatch.setattr(publish_site, "upload_file_to_s3", lambda *a: a[2])
    monkeypatch.setattr(
        publish_site,
        "upload_site_assets",
        lambda *a: calls.append(("assets", a[1])) or True,
    )
    monkeypatch.setattr(
        publish_site, "invalidate", lambda paths: calls.append(("invalidate", paths))
    )
    publish_site.main()
    assert calls[0] == ("assets", "robertomdiniz")
    assert "/styles.css" in calls[1][1] and "/dash.html" in calls[1][1]
