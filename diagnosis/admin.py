
from django.contrib import admin
from .models import (
    Gejala,
    Kerusakan,
    Aturan,
    SkalaKeyakinan,
    Konsultasi,
    JawabanKonsultasi,
    HasilDiagnosis,
    DetailPerhitungan,
)

admin.site.site_header = "EpsonCare · Pengelolaan Sistem Pakar"
admin.site.site_title = "EpsonCare Admin"
admin.site.index_title = "Basis pengetahuan printer Epson"


@admin.register(Gejala)
class GejalaAdmin(admin.ModelAdmin):
    list_display = ("kode", "nama", "tampil_di_konsultasi", "aktif")
    search_fields = ("kode", "nama")
    list_filter = ("tampil_di_konsultasi", "aktif")
    ordering = ("urutan", "kode")


@admin.register(Kerusakan)
class KerusakanAdmin(admin.ModelAdmin):
    list_display = ("kode", "nama", "aktif")
    search_fields = ("kode", "nama")
    list_filter = ("aktif",)
    ordering = ("urutan", "kode")


@admin.register(Aturan)
class AturanAdmin(admin.ModelAdmin):
    list_display = (
        "kode", "gejala", "kerusakan",
        "cf_pakar", "status_validasi", "aktif"
    )
    search_fields = ("kode", "gejala__nama", "kerusakan__nama")
    list_filter = ("status_validasi", "aktif")
    list_select_related = ("gejala", "kerusakan")


@admin.register(SkalaKeyakinan)
class SkalaKeyakinanAdmin(admin.ModelAdmin):
    list_display = ("label", "nilai_cf", "urutan")
    ordering = ("urutan",)


class JawabanKonsultasiInline(admin.TabularInline):
    model = JawabanKonsultasi
    extra = 0
    readonly_fields = ("gejala", "label_keyakinan", "cf_user")


@admin.register(Konsultasi)
class KonsultasiAdmin(admin.ModelAdmin):
    list_display = ("id", "waktu", "status")
    list_filter = ("status", "waktu")
    ordering = ("-waktu",)
    inlines = [JawabanKonsultasiInline]
    readonly_fields = ("waktu",)


@admin.register(JawabanKonsultasi)
class JawabanKonsultasiAdmin(admin.ModelAdmin):
    list_display = (
        "konsultasi", "gejala", "label_keyakinan", "cf_user"
    )
    list_select_related = ("konsultasi", "gejala")
    search_fields = ("gejala__kode", "gejala__nama")


@admin.register(HasilDiagnosis)
class HasilDiagnosisAdmin(admin.ModelAdmin):
    list_display = ("konsultasi", "kerusakan", "nilai_cf", "peringkat")
    list_select_related = ("konsultasi", "kerusakan")
    ordering = ("konsultasi", "peringkat")


@admin.register(DetailPerhitungan)
class DetailPerhitunganAdmin(admin.ModelAdmin):
    list_display = (
        "hasil", "aturan", "cf_pakar_snapshot",
        "cf_user", "cf_aturan", "cf_gabungan"
    )
    list_select_related = ("hasil", "aturan")
