import argparse
import subprocess
import sys
from pathlib import Path

from . import dicttool, model, sms, wiki


def warn(message: str) -> None:
    print(f"attention : {message}", file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser(description="Génère un dictionnaire personnel pour HeliBoard.")
    parser.add_argument("--sms-dir", type=Path, default=Path.home() / "Nextcloud/Backups/SMS")
    parser.add_argument("--output", type=Path, default=Path("dist/personal_fr.dict"))
    parser.add_argument("--cache", type=Path, default=Path(".cache"))
    parser.add_argument("--sms-weight", type=float, default=2, help="poids des SMS face au wiki (défaut : 2)")
    parser.add_argument("--min-count", type=int, default=2, help="occurrences minimales (défaut : 2)")
    args = parser.parse_args()
    if args.sms_weight <= 0 or args.min_count < 1:
        parser.error("--sms-weight doit être positif et --min-count au moins égal à 1")
    if not args.sms_dir.is_dir():
        sys.exit(f"erreur : dossier SMS introuvable : {args.sms_dir}")

    try:
        wiki.update(args.cache / "wiki-articles", warn)
        messages = list(sms.sent_messages(args.sms_dir, warn))
        if not messages:
            warn("aucun SMS envoyé trouvé, le dictionnaire ne reflétera que le wiki")
        articles = list(wiki.articles(args.cache / "wiki-articles"))
        from_sms, from_wiki = model.count_sources(messages, articles)
        entries = model.build(from_sms, from_wiki, args.sms_weight, args.min_count)
        if not entries:
            sys.exit("erreur : aucun mot à écrire")
        dicttool.compile_dict(entries, args.output, args.cache)
    except (RuntimeError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"erreur : {error}")

    print(f"SMS  : {len(messages)} messages envoyés, {from_sms.words.total()} mots")
    print(f"Wiki : {len(articles)} articles, {from_wiki.words.total()} mots")
    print(f"{args.output} : {len(entries)} mots, {sum(len(e.next) for e in entries.values())} paires")
