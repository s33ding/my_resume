#!/usr/bin/env python3
"""
import_history_csv.py
=====================

Sobrescreve (overwrite) o CSV de learning records:

    my_certificates/learning_records/accomplishments.csv

a partir de um CSV de entrada "formatado". O script normaliza as colunas para
o schema oficial, ordena por data (mais recente primeiro) e grava o resultado.

Schema oficial (ordem das colunas):
    name, hours, link, plataform, date, expires, type, hashtag,
    id_certificate, original_link

Uso:
    # usa stdin
    cat novo.csv | python scripts/import_history_csv.py -

    # a partir de um arquivo
    python scripts/import_history_csv.py caminho/para/novo.csv

    # destino customizado
    python scripts/import_history_csv.py novo.csv --output outro/accomplishments.csv

    # apenas valida/pré-visualiza sem gravar
    python scripts/import_history_csv.py novo.csv --dry-run
"""

import argparse
import os
import sys

import pandas as pd

# Caminho padrão do CSV de learning records (relativo à raiz do repo).
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_OUTPUT = os.path.join(
    _REPO_ROOT, "my_certificates", "learning_records", "accomplishments.csv"
)

# Schema oficial, na ordem exata em que as colunas devem ser gravadas.
SCHEMA = [
    "name",
    "hours",
    "link",
    "plataform",
    "date",
    "expires",
    "type",
    "hashtag",
    "id_certificate",
    "original_link",
]

# Erros comuns de digitação / nomes alternativos mapeados para o schema oficial.
_ALIASES = {
    "platform": "plataform",
    "course": "name",
    "title": "name",
    "url": "link",
    "certificate": "link",
    "hashtags": "hashtag",
    "tag": "hashtag",
    "tags": "hashtag",
    "category": "type",
    "id": "id_certificate",
    "certificate_id": "id_certificate",
    "source_link": "original_link",
    "origin_link": "original_link",
}


def _clean(value):
    """Normaliza valores do pandas/NaN em strings amigáveis para CSV."""
    if value is None:
        return ""
    if isinstance(value, float) and pd.isna(value):
        return ""
    s = str(value).strip()
    return "" if s.lower() == "nan" else s


def load_input(csv_source):
    """Lê o CSV de entrada (arquivo ou stdin quando `-`)."""
    if csv_source == "-":
        df = pd.read_csv(sys.stdin, dtype=str)
    else:
        if not os.path.isfile(csv_source):
            raise FileNotFoundError(f"Input CSV not found: {csv_source}")
        df = pd.read_csv(csv_source, dtype=str)
    return df


def normalize(df):
    """Renomeia aliases, garante o schema completo e ordena por data desc."""
    # Normaliza nomes de coluna (strip + lower) e aplica aliases conhecidos.
    renamed = {}
    for col in df.columns:
        key = str(col).strip()
        lower = key.lower()
        if lower in SCHEMA:
            renamed[col] = lower
        elif lower in _ALIASES:
            renamed[col] = _ALIASES[lower]
        else:
            renamed[col] = key
    df = df.rename(columns=renamed)

    # Garante todas as colunas do schema (cria as ausentes vazias).
    for col in SCHEMA:
        if col not in df.columns:
            df[col] = ""

    # Mantém apenas as colunas do schema, na ordem correta.
    df = df[SCHEMA]

    # Limpa cada célula.
    for col in SCHEMA:
        df[col] = df[col].map(_clean)

    # Descarta linhas sem 'name' (chave mínima de um registro).
    df = df[df["name"].str.len() > 0]

    # Ordena por data (desc); datas vazias/invalidas vão para o fim.
    sort_key = pd.to_datetime(df["date"], errors="coerce")
    df = (
        df.assign(_sort=sort_key)
        .sort_values(by="_sort", ascending=False, na_position="last")
        .drop(columns="_sort")
    )

    return df.reset_index(drop=True)


def write_csv(df, output_path):
    """Sobrescreve o CSV de destino criando diretórios se necessário."""
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    df.to_csv(output_path, index=False)
    return output_path


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Overwrite the learning_records accomplishments.csv "
        "from a formatted input CSV."
    )
    parser.add_argument(
        "input",
        help="Input CSV path, or '-' to read from stdin.",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=DEFAULT_OUTPUT,
        help=f"Destination CSV (default: {DEFAULT_OUTPUT})",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and preview the normalized output without writing.",
    )
    args = parser.parse_args(argv)

    df_in = load_input(args.input)
    df = normalize(df_in)

    if args.dry_run:
        print(f"[dry-run] {len(df)} rows normalized (not written)")
        print(df.head(10).to_string(index=False))
        return 0

    path = write_csv(df, args.output)
    print(f"Overwrote {path} with {len(df)} rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
