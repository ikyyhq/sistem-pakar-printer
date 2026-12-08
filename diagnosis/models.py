from django.db import models

# Create your models here.

from decimal import Decimal
from django.core.validators import MinValueValidator, MaxValueValidator


class Gejala(models.Model):
    kode = models.CharField(max_length=5, unique=True)
    nama = models.CharField(max_length=150)
    deskripsi = models.TextField(blank=True)
    bantuan = models.TextField(blank=True)

    # Menentukan apakah gejala ditampilkan pada konsultasi umum
    tampil_di_konsultasi = models.BooleanField(default=True)

    aktif = models.BooleanField(default=True)
    urutan = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["urutan", "kode"]
        verbose_name = "Gejala"
        verbose_name_plural = "Data Gejala"

    def __str__(self):
        return f"{self.kode} - {self.nama}"


class Kerusakan(models.Model):
    kode = models.CharField(max_length=5, unique=True)
    nama = models.CharField(max_length=150)
    deskripsi = models.TextField(blank=True)

    # Solusi boleh kosong sampai divalidasi oleh teknisi
    solusi = models.TextField(blank=True)

    aktif = models.BooleanField(default=True)
    urutan = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["urutan", "kode"]
        verbose_name = "Diagnosis Kerusakan"
        verbose_name_plural = "Data Kerusakan"

    def __str__(self):
        return f"{self.kode} - {self.nama}"


class Aturan(models.Model):

    class StatusValidasi(models.TextChoices):
        BELUM_DIVERIFIKASI = "BELUM", "Belum diverifikasi"
        USULAN_AWAL = "USULAN", "Usulan awal"
        TERVALIDASI = "VALID", "Tervalidasi"

    kode = models.CharField(max_length=5, unique=True)

    gejala = models.ForeignKey(
        Gejala,
        on_delete=models.PROTECT,
        related_name="aturan"
    )

    kerusakan = models.ForeignKey(
        Kerusakan,
        on_delete=models.PROTECT,
        related_name="aturan"
    )

    cf_pakar = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.00")),
            MaxValueValidator(Decimal("1.00"))
        ]
    )

    status_validasi = models.CharField(
        max_length=20,
        choices=StatusValidasi.choices,
        default=StatusValidasi.BELUM_DIVERIFIKASI
    )

    sumber = models.CharField(max_length=255, blank=True)
    catatan = models.TextField(blank=True)
    aktif = models.BooleanField(default=True)

    class Meta:
        ordering = ["kode"]
        verbose_name = "Aturan"
        verbose_name_plural = "Basis Aturan"

    def __str__(self):
        return (
            f"{self.kode}: {self.gejala.kode} "
            f"-> {self.kerusakan.kode}"
        )

class SkalaKeyakinan(models.Model):
    label = models.CharField(max_length=50, unique=True)
    nilai_cf = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        null=True,
        blank=True
    )
    urutan = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["urutan"]

    def __str__(self):
        return self.label


class Konsultasi(models.Model):

    class Status(models.TextChoices):
        PROSES = "PROSES", "Sedang diproses"
        SELESAI = "SELESAI", "Selesai"

    waktu = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PROSES
    )

    class Meta:
        ordering = ["-waktu"]
        verbose_name = "Konsultasi"
        verbose_name_plural = "Riwayat Konsultasi"

    def __str__(self):
        return f"Konsultasi #{self.pk}"


class JawabanKonsultasi(models.Model):
    konsultasi = models.ForeignKey(
        Konsultasi,
        on_delete=models.CASCADE,
        related_name="jawaban"
    )

    gejala = models.ForeignKey(
        Gejala,
        on_delete=models.PROTECT,
        related_name="jawaban_konsultasi"
    )

    label_keyakinan = models.CharField(max_length=50)

    # Kosong untuk jawaban Tidak tahu
    cf_user = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        null=True,
        blank=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["konsultasi", "gejala"],
                name="unik_gejala_per_konsultasi"
            )
        ]
        verbose_name = "Jawaban Konsultasi"
        verbose_name_plural = "Jawaban Konsultasi"

    def __str__(self):
        return f"{self.konsultasi} - {self.gejala.kode}"


class HasilDiagnosis(models.Model):
    konsultasi = models.ForeignKey(
        Konsultasi,
        on_delete=models.CASCADE,
        related_name="hasil_diagnosis"
    )

    kerusakan = models.ForeignKey(
        Kerusakan,
        on_delete=models.PROTECT,
        related_name="hasil_diagnosis"
    )

    nilai_cf = models.DecimalField(
        max_digits=5,
        decimal_places=4
    )

    peringkat = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["peringkat"]
        constraints = [
            models.UniqueConstraint(
                fields=["konsultasi", "kerusakan"],
                name="unik_diagnosis_per_konsultasi"
            )
        ]
        verbose_name = "Hasil Diagnosis"
        verbose_name_plural = "Hasil Diagnosis"

    def __str__(self):
        return f"{self.kerusakan.kode} - {self.nilai_cf}"


class DetailPerhitungan(models.Model):
    hasil = models.ForeignKey(
        HasilDiagnosis,
        on_delete=models.CASCADE,
        related_name="detail_perhitungan"
    )

    aturan = models.ForeignKey(
        Aturan,
        on_delete=models.PROTECT,
        related_name="detail_perhitungan"
    )

    # Snapshot nilai ketika konsultasi dilakukan
    cf_pakar_snapshot = models.DecimalField(
        max_digits=3,
        decimal_places=2
    )

    cf_user = models.DecimalField(
        max_digits=3,
        decimal_places=2
    )

    cf_aturan = models.DecimalField(
        max_digits=5,
        decimal_places=4
    )

    cf_gabungan = models.DecimalField(
        max_digits=5,
        decimal_places=4
    )

    urutan = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ["urutan"]
        constraints = [
            models.UniqueConstraint(
                fields=["hasil", "aturan"],
                name="unik_aturan_per_hasil"
            )
        ]
        verbose_name = "Detail Perhitungan"
        verbose_name_plural = "Detail Perhitungan"

    def __str__(self):
        return f"{self.hasil} - {self.aturan.kode}"


