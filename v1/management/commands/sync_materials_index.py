from django.core.management.base import BaseCommand, CommandError

from v1.rag.ingest import sync_materials_index
from v1.models.rag_models import DocChunk


class Command(BaseCommand):
    help = "Update the vector search index from the Materials table (new/changed rows only)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--rebuild", action="store_true",
            help="Delete the whole index and re-embed everything (use after changing the embedding model).",
        )

    def handle(self, *args, **opts):
        if opts["rebuild"]:
            DocChunk.objects.all().delete()
        try:
            r = sync_materials_index(log=self.stdout.write)
        except Exception as e:
            raise CommandError(str(e))
        self.stdout.write(self.style.SUCCESS(
            f"Done: {r['embedded']} embedded, {r['unchanged']} unchanged."
        ))