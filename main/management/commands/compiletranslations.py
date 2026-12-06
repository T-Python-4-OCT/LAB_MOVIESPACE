"""
Compile locale/*/LC_MESSAGES/django.po into django.mo using only Python.

Django's own `compilemessages` needs the GNU gettext tools, which are not
installed on Windows by default. This command does the same job for our
simple .po files (msgid / msgid_plural / msgstr[n], no msgctxt).

Usage:  python manage.py compiletranslations
"""
import ast
import struct

from django.conf import settings
from django.core.management.base import BaseCommand


def parse_po(text):
    entries, current, key = [], {}, None
    for raw in text.splitlines() + [""]:
        line = raw.strip()
        if not line or line.startswith("#"):
            if current.get("msgid") is not None:
                entries.append(current)
            current, key = {}, None
            continue
        if line.startswith('"'):
            current[key] += ast.literal_eval(line)
            continue
        key, _, value = line.partition(" ")
        current[key] = ast.literal_eval(value)
    return entries


def build_mo(entries):
    catalog = {}
    for entry in entries:
        if "msgid_plural" in entry:
            forms = [entry[k] for k in sorted(k for k in entry if k.startswith("msgstr["))]
            if all(forms):
                catalog[entry["msgid"] + "\0" + entry["msgid_plural"]] = "\0".join(forms)
        elif entry.get("msgstr") or entry["msgid"] == "":
            catalog[entry["msgid"]] = entry["msgstr"]

    keys = sorted(catalog)
    ids = [k.encode("utf-8") for k in keys]
    strs = [catalog[k].encode("utf-8") for k in keys]
    header_size = 7 * 4
    ids_table, strs_table = header_size, header_size + len(keys) * 8
    data_start = strs_table + len(keys) * 8

    offsets, data = [], b""
    for blob in ids:
        offsets.append((len(blob), data_start + len(data)))
        data += blob + b"\0"
    str_offsets = []
    for blob in strs:
        str_offsets.append((len(blob), data_start + len(data)))
        data += blob + b"\0"

    output = struct.pack("Iiiiiii", 0x950412DE, 0, len(keys), ids_table, strs_table, 0, 0)
    for length, offset in offsets + str_offsets:
        output += struct.pack("ii", length, offset)
    return output + data


class Command(BaseCommand):
    help = "Compile .po translation files to .mo without needing GNU gettext."

    def handle(self, *args, **options):
        for locale_dir in settings.LOCALE_PATHS:
            for po_file in locale_dir.glob("*/LC_MESSAGES/*.po"):
                entries = parse_po(po_file.read_text(encoding="utf-8"))
                po_file.with_suffix(".mo").write_bytes(build_mo(entries))
                self.stdout.write(self.style.SUCCESS(f"Compiled {po_file.relative_to(settings.BASE_DIR)}"))
