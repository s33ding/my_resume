"""Full build: resumes, course pages, QR codes, upload and certificate sync.

Run from the repository root with ``python3 -m portfolio.build`` (or
``python3 main.py``).
To republish only the course pages after a course change, use
``python3 -m portfolio.publish_site``.
"""

import shutil
from pathlib import Path

import qrcode

from portfolio import config
from portfolio.github_private import load_private_monthly
from portfolio.paths import CERTIFICATES_DIR
from portfolio.pdi import load_pdi_monthly
from portfolio.publish_site import invalidate
from portfolio.resume_html import create_html_resume, create_html_resume_pt
from portfolio.resume_latex import generate_resume_tex, generate_resume_tex_pt
from portfolio.s3 import sync_folder_to_s3, upload_file_to_s3, upload_site_assets
from portfolio.site_pages import accomplishments_html
from portfolio.site_pages import dash_html as generate_dash_page
from portfolio.transcript import load_transcript_from_dynamodb


def copy_pdfs_to_downloads():
    """Copy the generated resume PDFs into the user's Downloads folder."""
    downloads = Path.home() / "Downloads"
    downloads.mkdir(exist_ok=True)

    # (generated PDF, name in Downloads)
    pdf_map = [
        (config.path_resume_pdf, "roberto-resume.pdf"),
        (config.path_resume_pdf_pt, "roberto-resume-ptbr.pdf"),
    ]
    for src, name in pdf_map:
        if Path(src).exists():
            shutil.copyfile(src, downloads / name)
            print(f"Copied {src} -> {downloads / name}")
        else:
            print(f"WARNING: expected PDF not found, skipped copy: {src}")


def sync_certificates():
    """Upload the certificate files that are not in S3 yet."""
    return sync_folder_to_s3(
        str(CERTIFICATES_DIR), config.bucket_name, "accomplishments"
    )


def build_resume_en(data):
    """Generate and upload the English resume, course pages and dashboard."""
    qrcode.make(data.get("site_link")).save(config.path_qr_code)

    create_html_resume(data, config.path_index_html)
    accomplishments_html(
        data=config.accomplishments_csv, output_file=config.accomplishments_html
    )
    generate_dash_page(
        data=config.accomplishments_csv,
        output_file=config.dash_html,
        transcript=load_transcript_from_dynamodb(),
        pdi_monthly=load_pdi_monthly(),
        gh_private_monthly=load_private_monthly(),
        goals_api_url=config.goals_api_url,
        priority_goals=config.priority_goals,
    )
    generate_resume_tex(data, config.path_resume_latex)

    if config.upload:
        bucket = config.bucket_name
        upload_file_to_s3(config.path_index_html, bucket, config.file_name_index)
        upload_file_to_s3(
            config.accomplishments_html, bucket, config.path_accomplishments_html
        )
        upload_file_to_s3(config.dash_html, bucket, config.path_dash_html)
        upload_site_assets(str(config.ROOT / "site"), bucket)
        if Path(config.path_presentation_pdf).exists():
            upload_file_to_s3(
                config.path_presentation_pdf, bucket, config.file_name_presentation
            )
        upload_file_to_s3(config.path_resume_pdf, bucket, config.file_name_resume)
        upload_file_to_s3(config.path_qr_code, bucket, config.file_name_qr_code)


def build_resume_pt(data):
    """Generate and upload the Portuguese resume."""
    qrcode.make(data.get("site_link")).save(config.path_qr_code_pt)

    create_html_resume_pt(data, config.path_index_html_pt)
    generate_resume_tex_pt(data, config.path_resume_latex_pt)

    if config.upload:
        bucket = config.bucket_name
        upload_file_to_s3(config.path_index_html_pt, bucket, config.file_name_index_pt)
        upload_file_to_s3(config.path_resume_pdf_pt, bucket, config.file_name_resume_pt)
        upload_file_to_s3(config.path_qr_code_pt, bucket, config.file_name_qr_code_pt)


def published_paths():
    """CloudFront paths that change on every full build."""
    names = [
        config.file_name_index,
        config.file_name_index_pt,
        config.path_accomplishments_html,
        config.path_dash_html,
        config.file_name_styles,
        config.file_name_resume,
        config.file_name_resume_pt,
        config.file_name_qr_code,
        config.file_name_qr_code_pt,
        config.file_name_presentation,
    ]
    return ["/" + name for name in names]


def main():
    build_resume_en(config.resume_data)
    build_resume_pt(config.resume_data_pt)
    if config.upload:
        # Uploading without an invalidation leaves old pages in the cache for 24 h.
        invalidate(published_paths())
    copy_pdfs_to_downloads()
    sync_certificates()


if __name__ == "__main__":
    main()
