# heliboard-dict-builder

Generates a personal `.dict` dictionary for [HeliBoard](https://github.com/Helium314/HeliBoard) from:

- the French prose of [wiki-articles](https://github.com/flavien-perier/wiki-articles);
- the SMS messages you **sent**, as backed up by "SMS Backup & Restore".

It complements the French dictionary instead of replacing it. In the Markov chain, SMS messages weigh twice as much as the wiki, regardless of the size of either source.

## Usage

```sh
mise trust && mise install
mise run build    # creates dist/personal_fr.dict
mise run test
```

Options: `mise run build -- --help` (`--sms-dir`, `--output`, `--sms-weight`, `--min-count`…).

Then copy `dist/personal_fr.dict` to your phone and import it from HeliBoard's dictionary screen, for French. A new import replaces the previous one.

## Backups

The default folder is `~/Nextcloud/Backups/SMS`. Full and incremental backups are merged without duplicates. Nothing is kept from one run to the next, so keep at least one full backup in the folder.

## Privacy

SMS messages are processed locally and their text is never displayed. Phone numbers, email addresses and links are removed, as are words seen only once. The `.dict` file still contains words from your messages, including proper nouns: **do not share it**.
