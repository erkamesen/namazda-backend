from __future__ import annotations

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.checkins.models import CheckIn
from apps.groups.models import Group, GroupMembership
from apps.groups.services import GroupService
from apps.invitations.services import PrayerInvitationService
from apps.mosques.models import Mosque
from apps.notifications.models import Notification

User = get_user_model()


class Command(BaseCommand):
    help = "Seed development data for Namazda."

    def handle(self, *args, **options):
        base_time = timezone.now().replace(minute=0, second=0, microsecond=0)
        admin, _ = User.objects.get_or_create(
            email="admin@namazda.local",
            defaults={"display_name": "Namazda Admin", "is_staff": True, "is_superuser": True},
        )
        admin.set_password("admin12345")
        admin.save()

        users = [admin]
        for index in range(1, 11):
            user, _ = User.objects.get_or_create(
                email=f"user{index}@namazda.local",
                defaults={
                    "display_name": f"Kullanici {index}",
                    "city": "Istanbul" if index <= 4 else "Ankara",
                    "country_code": "TR",
                },
            )
            user.set_password("password123")
            user.save()
            users.append(user)

        mosque_payloads = [
            ("Suleymaniye Camii", "suleymaniye-camii", 41.0162, 28.9636, "Istanbul"),
            ("Eyup Sultan Camii", "eyup-sultan-camii", 41.0483, 28.9337, "Istanbul"),
            ("Camlica Camii", "camlica-camii", 41.0273, 29.0715, "Istanbul"),
            ("Kocatepe Camii", "kocatepe-camii", 39.9208, 32.8541, "Ankara"),
            ("Haci Bayram Camii", "haci-bayram-camii", 39.9434, 32.8579, "Ankara"),
            ("Aziziye Camii", "aziziye-camii", 37.8715, 32.5046, "Konya"),
            ("Kapu Camii", "kapu-camii", 37.8711, 32.4950, "Konya"),
            ("Ulucami Bursa", "ulucami-bursa", 40.1826, 29.0610, "Bursa"),
            ("Yesil Camii", "yesil-camii", 40.1829, 29.0723, "Bursa"),
            ("Delikli Cin Camii", "delikli-cin-camii", 37.7765, 29.0872, "Denizli"),
        ]
        mosques = []
        for name, slug, latitude, longitude, city in mosque_payloads:
            mosque, _ = Mosque.objects.get_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "latitude": latitude,
                    "longitude": longitude,
                    "country_code": "TR",
                    "city": city,
                    "district": city,
                    "timezone": "Europe/Istanbul",
                    "is_verified": True,
                },
            )
            mosques.append(mosque)

        group_names = ["Fatih Ekibi", "Sabah Namazi Dostlari", "Hafta Sonu Cemaati"]
        groups = []
        for position, group_name in enumerate(group_names):
            existing = Group.objects.filter(name=group_name, owner=users[position]).first()
            groups.append(existing or GroupService.create_group(owner=users[position], name=group_name))

        for group in groups:
            for user in users[1:4]:
                if not GroupMembership.objects.filter(group=group, user=user, status=GroupMembership.Status.ACTIVE).exists():
                    GroupMembership.objects.create(
                        group=group,
                        user=user,
                        role=GroupMembership.Role.MEMBER,
                        status=GroupMembership.Status.ACTIVE,
                        joined_at=timezone.now(),
                    )

        for index, user in enumerate(users[:5]):
            mosque = mosques[index]
            if not CheckIn.objects.filter(user=user, mosque=mosque, prayer_type=CheckIn.PrayerType.ASR).exists():
                CheckIn.objects.create(
                    user=user,
                    mosque=mosque,
                    checked_in_at=base_time - timedelta(minutes=index * 15),
                    prayer_type=CheckIn.PrayerType.ASR,
                    verification_status=CheckIn.VerificationStatus.VERIFIED,
                    distance_to_mosque_meters=25,
                    visibility=CheckIn.Visibility.GROUPS,
                    source=CheckIn.Source.GPS,
                    latitude=mosque.latitude,
                    longitude=mosque.longitude,
                )

        invitation_exists = groups[0].prayer_invitations.exists()
        if not invitation_exists:
            PrayerInvitationService.create_invitation(
                sender=users[0],
                group=groups[0],
                mosque=mosques[0],
                recipient_ids=[users[1].id, users[2].id],
                prayer_type="asr",
                scheduled_for=timezone.now() + timedelta(hours=1),
                message="Ikindi namazinda bulusalim.",
            )

        for user in users[:3]:
            Notification.objects.get_or_create(
                user=user,
                title="Hos geldiniz",
                defaults={
                    "type": Notification.Type.SYSTEM,
                    "body": "Namazda development ortamina hos geldiniz.",
                    "data": {},
                },
            )

        self.stdout.write(self.style.SUCCESS("Development data seeded."))
