from django.core.management.base import BaseCommand, CommandError
from django.db import DatabaseError

from news.services.parser import update_all_sources


class Command(BaseCommand):
    help = "Однократно загрузить новости из активных RSS-лент."

    def handle(self, *args, **options):
        self.stdout.write("Проверяю RSS-ленты…")
        try:
            result = update_all_sources()
        except DatabaseError as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(
            f"Добавлено {result['created']}. Ошибок источников {result['errors']}."
        )
