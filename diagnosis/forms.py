
from django import forms

from diagnosis.models import Gejala
from .models import Kerusakan, Aturan


class KonsultasiForm(forms.Form):
    SKALA_KEYAKINAN = [
        ("", "-- Pilih tingkat keyakinan --"),
        ("0.00", "Tidak"),
        ("UNKNOWN", "Tidak tahu"),
        ("0.40", "Mungkin"),
        ("0.60", "Kemungkinan besar"),
        ("0.80", "Hampir pasti"),
        ("1.00", "Pasti"),
    ]

    LABEL_KEYAKINAN = {
        "0.00": "Tidak",
        "UNKNOWN": "Tidak tahu",
        "0.40": "Mungkin",
        "0.60": "Kemungkinan besar",
        "0.80": "Hampir pasti",
        "1.00": "Pasti",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        gejala_list = Gejala.objects.filter(
            aktif=True,
            tampil_di_konsultasi=True,
        ).order_by("urutan", "kode")

        for gejala in gejala_list:
            bantuan = gejala.bantuan or {
                "G03": "Jawab bila Anda dapat melihat langsung cartridge. Jika tidak dapat memeriksanya, pilih Tidak tahu.",
                "G25": "Jawab hanya jika driver sudah diperiksa atau teknisi menyatakan bermasalah. Jika belum, pilih Tidak tahu.",
                "G29": "Periksa terminal dengan perangkat listrik lain. Pilih Tidak tahu bila belum memeriksa sumber listrik.",
                "G30": "Pilih gejala ini jika muncul pesan paper feed error pada layar printer atau komputer.",
                "G31": "Periksa selang hanya jika terlihat. Jika tidak dapat memastikannya, pilih Tidak tahu.",
            }.get(gejala.kode, "")
            self.fields[f"gejala_{gejala.pk}"] = forms.ChoiceField(
                label=f"{gejala.kode} - {gejala.nama}",
                help_text=bantuan,
                choices=self.SKALA_KEYAKINAN,
                required=False,
                widget=forms.Select(attrs={
                    "class": "form-select",
                }),
            )


class GejalaAdminForm(forms.ModelForm):
    class Meta:
        model = Gejala
        fields = ("kode", "nama", "deskripsi", "bantuan", "aktif", "urutan")
        widgets = {"deskripsi": forms.Textarea(attrs={"rows": 3}), "bantuan": forms.Textarea(attrs={"rows": 3})}


class KerusakanAdminForm(forms.ModelForm):
    class Meta:
        model = Kerusakan
        fields = ("kode", "nama", "deskripsi", "solusi", "aktif", "urutan")
        widgets = {"deskripsi": forms.Textarea(attrs={"rows": 3}), "solusi": forms.Textarea(attrs={"rows": 3})}


class AturanAdminForm(forms.ModelForm):
    class Meta:
        model = Aturan
        fields = ("kode", "gejala", "kerusakan", "cf_pakar", "sumber", "catatan", "aktif")
        widgets = {"sumber": forms.TextInput(), "catatan": forms.Textarea(attrs={"rows": 3}), "cf_pakar": forms.NumberInput(attrs={"min": "0", "max": "1", "step": "0.01"})}
