import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from cafe.models import Cafe

FIELDS = ('image', 'route', 'address', 'opening_hours', 'about', 'menu', 'services', 'social_media')


class Command(BaseCommand):
    help = "Create or update cafés from a JSON file (default: cafes.json in the project root)."

    def add_arguments(self, parser):
        parser.add_argument('path', nargs='?', default=str(Path(settings.BASE_DIR) / 'cafes.json'))

    def handle(self, *args, path, **options):
        with open(path, encoding='utf-8') as f:
            cafes = json.load(f)
        created = 0
        for item in cafes:
            defaults = {k: item[k] for k in FIELDS if k in item}
            _, was_created = Cafe.objects.update_or_create(name=item['name'], defaults=defaults)
            created += was_created
        self.stdout.write(self.style.SUCCESS(f"{len(cafes)} cafés loaded ({created} new)."))
