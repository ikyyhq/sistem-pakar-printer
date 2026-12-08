
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from diagnosis.models import Gejala, Kerusakan, Aturan


class Command(BaseCommand):
    help = "Memasukkan basis pengetahuan printer Epson"

    def add_arguments(self, parser):
        parser.add_argument(
            "--if-empty",
            action="store_true",
            help="Lewati pengisian jika basis pengetahuan sudah ada.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["if_empty"] and (
            Gejala.objects.exists() or Kerusakan.objects.exists() or Aturan.objects.exists()
        ):
            self.stdout.write("Basis pengetahuan sudah ada; seed awal dilewati.")
            return

        # ==========================================
        # 1. DATA GEJALA
        # ==========================================

        gejala_data = [
            ("G01", "Hasil cetak memiliki beberapa garis yang tidak teratur."),
            ("G02", "Warna hasil cetak tercampur atau tidak sesuai."),
            ("G03", "Bagian head cartridge tampak cacat saat diperiksa."),
            ("G04", "Cartridge tidak terdeteksi oleh printer."),
            ("G05", "Printer tampak normal saat dinyalakan."),
            ("G06", "Terdengar bunyi gear keras saat printer menarik kertas."),
            ("G07", "Kertas tidak tertarik masuk ke dalam printer."),
            ("G08", 'Komputer menampilkan pesan "Service Required".'),
            ("G09", "Lampu indikator printer berkedip."),
            ("G10", "Printer sama sekali tidak dapat digunakan."),
            ("G11", "Hasil cetak tampak terputus-putus, buram, atau bergaris parah."),
            ("G12", "Terdapat area tinta berlebihan pada hasil cetak."),
            ("G13", "Tidak ada tinta yang keluar saat mencetak."),
            ("G14", "Aliran tinta tersendat saat proses pencetakan."),
            ("G15", 'Komputer atau printer menampilkan status "General Error".'),
            ("G16", "Lampu indikator berkedip meminta penggantian atau reset cartridge."),
            ("G17", 'Komputer menampilkan status "ink cartridges cannot be recognized".'),
            ("G18", "Kertas tersangkut di dalam jalur cetak printer."),
            ("G19", "Karet penggerak/roller kertas licin atau aus."),
            ("G20", "Mekanisme pengumpanan kertas pada unit ASF macet atau tidak bergerak normal."),
            ("G21", "Pergerakan penarikan baris kertas (line feed) tidak presisi atau melompat."),
            ("G22", "Sensor jalur kertas terhalang kotoran atau benda asing."),
            ("G23", "Pegas atau tuas sensor kertas terlepas dari dudukannya."),
            ("G24", "Jalur lintasan kertas mengalami hambatan mekanis."),
            ("G25", "Driver printer rusak atau bermasalah pada komputer."),
            ("G26", "Encoder kotor akibat terkena tinta atau cipratan lainnya."),
            ("G27", "Unit pembersih tinta (purge/cleaning unit) macet atau tidak bekerja."),
            ("G28", "Tegangan pada unit catu daya (power supply) printer tidak stabil atau terputus."),
            ("G29", "Tidak terdapat aliran listrik pada terminal/sumber listrik."),
            ("G30", "Muncul pesan kesalahan pengumpanan kertas (paper feed error) pada layar."),
            ("G31", "Selang tinta terlepas, tertekuk, atau aliran tinta di selang tersendat."),
            ("G32", "Terdapat kebocoran atau rembesan tinta di sekitar tangki dan saluran tinta."),
            ("G33", "Hasil cetak berbayang atau posisi cetakan bergeser tidak sejajar."),
            ("G34", "Muncul pemberitahuan bahwa kapasitas bantalan pembuangan tinta (waste ink pad) penuh."),
        ]

        for urutan, (kode, nama) in enumerate(gejala_data, start=1):
            Gejala.objects.update_or_create(
                kode=kode,
                defaults={
                    "nama": nama,
                    "deskripsi": "",
                    "bantuan": "",
                    "tampil_di_konsultasi": True,
                    "aktif": True,
                    "urutan": urutan,
                },
            )

        # ==========================================
        # 2. DATA DIAGNOSIS KERUSAKAN
        # ==========================================

        kerusakan_data = [
            ("D01", "Cartridge rusak",
             "Kerusakan cartridge yang ditunjukkan oleh hasil cetak tidak normal atau kondisi cartridge yang tampak bermasalah."),

            ("D02", "Gangguan unit ASF",
             "Gangguan pada mekanisme pengumpanan dan penarikan kertas (Auto Sheet Feeder) saat proses pencetakan dimulai."),

            ("D03", "Service Required",
             "Status peringatan sistem printer yang merujuk pada penuhnya penghitung pembuangan tinta dan digabungkan penanganannya ke D11 (Waste ink pad penuh)."),

            ("D04", "Kerusakan head cetak",
             "Gangguan atau kerusakan pada komponen printhead yang berfungsi menyemprotkan butiran tinta ke permukaan kertas."),

            ("D05", "Gangguan chip cartridge",
             "Gangguan pembacaan atau kerusakan pada chip elektronik cartridge sehingga identitas cartridge tidak dikenali oleh printer."),

            ("D06", "General Error",
             "Kesalahan sistem umum pada printer yang dipicu oleh hambatan mekanik, sensor internal, atau gangguan komunikasi driver."),

            ("D07", "Paper Jam / gangguan jalur kertas",
             "Hambatan pada lintasan pergerakan kertas akibat kertas tersangkut, permukaan roller aus, atau kesalahan pengumpanan kertas."),

            ("D08", "Mati total",
             "Kondisi printer tidak memperoleh suplai daya listrik atau tidak dapat beroperasi sama sekali."),

            ("D09", "Mainboard rusak",
             "Kerusakan pada papan sirkuit utama pengendali kelistrikan, pemrosesan data cetak, dan koordinasi komponen printer."),

            ("D10", "Gangguan sistem/aliran tinta",
             "Hambatan distribusi tinta dari tangki dan selang menuju printhead akibat udara terjebak, selang tertekuk, atau kebocoran aliran."),

            ("D11", "Waste ink pad penuh",
             "Kapasitas bantalan penyerap tinta buangan dan penghitung (counter) pembuangan telah mencapai batas maksimum (Service Required)."),

            ("D12", "Gangguan encoder sensor",
             "Gangguan pembacaan posisi pergerakan rumah carriage akibat pita atau cakram encoder kotor terkena tinta maupun sensor bermasalah."),
        ]

        for urutan, (kode, nama, deskripsi) in enumerate(
            kerusakan_data, start=1
        ):
            Kerusakan.objects.update_or_create(
                kode=kode,
                defaults={
                    "nama": nama,
                    "deskripsi": deskripsi,
                    "solusi": "",
                    "aktif": True,
                    "urutan": urutan,
                },
            )

        # ==========================================
        # 3. DATA ATURAN DAN CF PAKAR
        # ==========================================

        aturan_data = [
            ("R01", "G01", "D01", "0.40", "Revisi pakar"),
            ("R02", "G02", "D01", "0.40", "Revisi pakar"),
            ("R03", "G03", "D01", "0.60", "Revisi pakar"),
            ("R04", "G04", "D01", "0.50", "Revisi pakar"),
            ("R05", "G06", "D02", "0.55", "Revisi pakar"),
            ("R06", "G07", "D02", "0.55", "Revisi pakar"),
            ("R07", "G08", "D11", "0.80", "Revisi pakar"),
            ("R08", "G09", "D04", "0.35", "Revisi pakar"),
            ("R09", "G10", "D08", "0.75", "Revisi pakar"),
            ("R10", "G10", "D09", "0.50", "Revisi pakar"),
            ("R11", "G11", "D04", "0.55", "Revisi pakar"),
            ("R12", "G12", "D04", "0.75", "Revisi pakar"),
            ("R13", "G13", "D10", "0.75", "Revisi pakar"),
            ("R14", "G14", "D05", "0.80", "Revisi pakar"),
            ("R15", "G15", "D05", "0.85", "Revisi pakar"),
            ("R16", "G16", "D05", "0.80", "Revisi pakar"),
            ("R17", "G17", "D05", "0.90", "Revisi pakar"),
            ("R18", "G18", "D07", "0.85", "Revisi pakar"),
            ("R19", "G19", "D07", "0.65", "Revisi pakar"),
            ("R20", "G20", "D06", "0.55", "Revisi pakar"),
            ("R21", "G21", "D06", "0.41", "Revisi pakar"),
            ("R22", "G22", "D06", "0.25", "Revisi pakar"),
            ("R23", "G23", "D06", "0.18", "Revisi pakar"),
            ("R24", "G24", "D06", "0.38", "Revisi pakar"),
            ("R25", "G25", "D06", "0.50", "Revisi pakar"),
            ("R26", "G26", "D12", "0.75", "Revisi pakar"),
            ("R27", "G27", "D08", "0.65", "Revisi pakar"),
            ("R28", "G28", "D06", "0.33", "Revisi pakar"),
            ("R29", "G30", "D07", "0.65", "Revisi pakar"),
            ("R30", "G31", "D10", "0.80", "Revisi pakar"),
            ("R31", "G32", "D10", "0.90", "Revisi pakar"),
            ("R32", "G33", "D12", "0.75", "Revisi pakar"),
            ("R33", "G34", "D11", "0.90", "Revisi pakar"),
        ]

        kode_aturan_terbaru = {baris[0] for baris in aturan_data}
        # Aturan lama yang tidak ada pada revisi dinonaktifkan agar tidak ikut
        # diagnosis baru. Baris tetap disimpan untuk menjaga riwayat perhitungan.
        Aturan.objects.exclude(kode__in=kode_aturan_terbaru).update(aktif=False)

        for kode, kode_gejala, kode_kerusakan, cf, sumber in aturan_data:

            gejala = Gejala.objects.get(kode=kode_gejala)
            kerusakan = Kerusakan.objects.get(kode=kode_kerusakan)

            Aturan.objects.update_or_create(
                kode=kode,
                defaults={
                    "gejala": gejala,
                    "kerusakan": kerusakan,
                    "cf_pakar": Decimal(cf),
                    "status_validasi": Aturan.StatusValidasi.TERVALIDASI,
                    "sumber": sumber,
                    "catatan": "Bobot dan relasi diperbarui berdasarkan revisi pakar.",
                    "aktif": True,
                },
            )

        # ==========================================
        # 4. LAPORAN HASIL IMPOR
        # ==========================================

        self.stdout.write(self.style.SUCCESS(
            "Basis pengetahuan berhasil dimasukkan!"
        ))

        self.stdout.write(f"Jumlah gejala    : {Gejala.objects.count()}")
        self.stdout.write(f"Gejala konsultasi: {Gejala.objects.filter(tampil_di_konsultasi=True).count()}")
        self.stdout.write(f"Jumlah kerusakan : {Kerusakan.objects.count()}")
        self.stdout.write(f"Jumlah aturan aktif: {Aturan.objects.filter(aktif=True).count()}")
