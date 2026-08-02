from __future__ import annotations

from django.core.management.base import BaseCommand, CommandError
from django.utils.text import slugify

from apps.mosques.models import Mosque


class Command(BaseCommand):
    """Add a mosque, or correct one that already exists.

    Keyed on slug, so re-running with new coordinates updates in place rather
    than creating a duplicate. Getting coordinates right matters more here than
    it looks: check-in is rejected beyond CHECKIN_MAX_DISTANCE_METERS (200 m by
    default), so a mosque placed even a street away cannot be checked into.
    """

    help = "Create or update a single mosque by slug."

    def add_arguments(self, parser):
        parser.add_argument("--name", required=True)
        parser.add_argument("--city", required=True)
        parser.add_argument("--district", default="")
        parser.add_argument("--latitude", type=float, required=True)
        parser.add_argument("--longitude", type=float, required=True)
        parser.add_argument("--address", default="")
        parser.add_argument("--description", default="")
        parser.add_argument("--country-code", default="TR")
        parser.add_argument("--timezone", default="Europe/Istanbul")
        parser.add_argument("--historic", action="store_true", help="Mark as a historic mosque.")
        parser.add_argument(
            "--slug",
            default="",
            help="Override the generated slug. Use this to update an existing record.",
        )

    def handle(self, *args, **options):
        latitude = options["latitude"]
        longitude = options["longitude"]

        if not -90 <= latitude <= 90:
            raise CommandError(f"latitude out of range: {latitude}")
        if not -180 <= longitude <= 180:
            raise CommandError(f"longitude out of range: {longitude}")

        slug = options["slug"] or slugify(options["name"], allow_unicode=False)

        defaults = {
            "name": options["name"],
            "city": options["city"],
            "district": options["district"],
            "latitude": latitude,
            "longitude": longitude,
            "address": options["address"],
            "description": options["description"],
            "country_code": options["country_code"],
            "timezone": options["timezone"],
            "is_historic": options["historic"],
            "is_active": True,
            "is_verified": True,
        }

        mosque, created = Mosque.objects.update_or_create(slug=slug, defaults=defaults)
        # The PointField is derived from lat/lon in Mosque.save(); clear it so a
        # coordinate correction is not silently ignored on an existing row.
        if not created:
            mosque.location = None
            mosque.save()

        verb = "Created" if created else "Updated"
        self.stdout.write(
            self.style.SUCCESS(
                f"{verb} {mosque.name} ({mosque.city}) at {latitude}, {longitude} [{slug}]"
            )
        )
