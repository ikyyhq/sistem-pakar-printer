import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Membuat akun admin demo dari environment variables jika belum tersedia."

    def handle(self, *args, **options):
        username = os.environ.get("DEMO_ADMIN_USERNAME", "").strip()
        password = os.environ.get("DEMO_ADMIN_PASSWORD", "")
        email = os.environ.get("DEMO_ADMIN_EMAIL", "").strip()

        if not username or not password:
            self.stdout.write("Akun demo dilewati; username/password belum diatur.")
            return

        User = get_user_model()
        user, dibuat = User.objects.get_or_create(
            username=username,
            defaults={"email": email, "is_staff": True, "is_superuser": True},
        )
        if dibuat:
            user.set_password(password)
            user.save(update_fields=["password"])
            self.stdout.write(self.style.SUCCESS("Akun admin demo berhasil dibuat."))
        elif not user.is_staff:
            self.stderr.write("Username admin demo sudah dipakai akun non-staf; akun tidak diubah.")
        else:
            self.stdout.write("Akun admin demo sudah ada; tidak diubah.")
