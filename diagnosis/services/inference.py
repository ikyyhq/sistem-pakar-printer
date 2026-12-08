
from decimal import Decimal

from django.db import transaction

from diagnosis.models import (
    Aturan,
    JawabanKonsultasi,
    HasilDiagnosis,
    DetailPerhitungan,
)


def combine_cf(cf_lama, cf_baru):
    """
    Menggabungkan dua nilai CF positif.
    CF kombinasi = CF1 + CF2 * (1 - CF1)
    """
    hasil = cf_lama + cf_baru * (Decimal("1.00") - cf_lama)
    return hasil.quantize(Decimal("0.0001"))


@transaction.atomic
def proses_diagnosis(konsultasi):
    """
    Menjalankan Forward Chaining dan Certainty Factor
    berdasarkan jawaban dalam satu konsultasi.
    """

    # 1. Ambil jawaban pengguna yang memiliki nilai CF > 0
    jawaban = JawabanKonsultasi.objects.filter(
        konsultasi=konsultasi,
        cf_user__gt=Decimal("0.00"),
    ).select_related("gejala")

    fakta = {
        item.gejala_id: item.cf_user
        for item in jawaban
    }

    if not fakta:
        HasilDiagnosis.objects.filter(
            konsultasi=konsultasi
        ).delete()

        konsultasi.status = "SELESAI"
        konsultasi.save(update_fields=["status"])

        return []

    # 2. Forward Chaining: cocokkan fakta dengan aturan aktif
    aturan_aktif = Aturan.objects.filter(
        aktif=True,
        gejala_id__in=fakta.keys(),
    ).select_related("gejala", "kerusakan").order_by("kode")

    # 3. Hitung CF setiap aturan dan kelompokkan berdasarkan diagnosis
    kelompok = {}

    for aturan in aturan_aktif:
        cf_user = fakta[aturan.gejala_id]
        cf_pakar = aturan.cf_pakar

        cf_aturan = (
            cf_pakar * cf_user
        ).quantize(Decimal("0.0001"))

        if cf_aturan <= Decimal("0.0000"):
            continue

        diagnosis_id = aturan.kerusakan_id

        if diagnosis_id not in kelompok:
            kelompok[diagnosis_id] = {
                "kerusakan": aturan.kerusakan,
                "cf_akhir": Decimal("0.0000"),
                "detail": [],
            }

        data = kelompok[diagnosis_id]

        # 4. Gabungkan CF dari aturan untuk diagnosis yang sama
        cf_gabungan = combine_cf(
            data["cf_akhir"],
            cf_aturan,
        )

        data["cf_akhir"] = cf_gabungan

        data["detail"].append({
            "aturan": aturan,
            "cf_pakar": cf_pakar,
            "cf_user": cf_user,
            "cf_aturan": cf_aturan,
            "cf_gabungan": cf_gabungan,
        })

    # Hapus hasil lama agar pemrosesan ulang tidak menggandakan data
    HasilDiagnosis.objects.filter(
        konsultasi=konsultasi
    ).delete()

    # 5. Urutkan diagnosis dari CF tertinggi
    daftar_hasil = sorted(
        kelompok.values(),
        key=lambda item: (
            -item["cf_akhir"],
            item["kerusakan"].kode,
        ),
    )

    hasil_tersimpan = []
    peringkat = 0
    cf_sebelumnya = None

    for posisi, data in enumerate(daftar_hasil, start=1):
        cf_akhir = data["cf_akhir"]

        # Diagnosis dengan nilai sama memperoleh peringkat sama
        if cf_akhir != cf_sebelumnya:
            peringkat = posisi

        hasil = HasilDiagnosis.objects.create(
            konsultasi=konsultasi,
            kerusakan=data["kerusakan"],
            nilai_cf=cf_akhir,
            peringkat=peringkat,
        )

        # 6. Simpan detail dan snapshot bobot CF pakar
        detail_objects = []

        for item in data["detail"]:
            detail_objects.append(
                DetailPerhitungan(
                    hasil=hasil,
                    aturan=item["aturan"],
                    cf_pakar_snapshot=item["cf_pakar"],
                    cf_user=item["cf_user"],
                    cf_aturan=item["cf_aturan"],
                    cf_gabungan=item["cf_gabungan"],
                )
            )

        DetailPerhitungan.objects.bulk_create(detail_objects)

        hasil_tersimpan.append(hasil)
        cf_sebelumnya = cf_akhir

    # 7. Tandai konsultasi selesai
    konsultasi.status = "SELESAI"
    konsultasi.save(update_fields=["status"])

    return hasil_tersimpan
