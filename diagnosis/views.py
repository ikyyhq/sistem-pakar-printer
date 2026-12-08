
from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.http import Http404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Q
from django.db.models.deletion import ProtectedError

from .forms import KonsultasiForm, GejalaAdminForm, KerusakanAdminForm, AturanAdminForm
from .models import (
    Aturan,
    Gejala,
    Kerusakan,
    Konsultasi,
    JawabanKonsultasi,
    HasilDiagnosis,
)
from .services.inference import proses_diagnosis

ADMIN_DATA = {
    "gejala": (Gejala, GejalaAdminForm, "Kelola gejala"),
    "diagnosis": (Kerusakan, KerusakanAdminForm, "Kelola diagnosis"),
    "aturan": (Aturan, AturanAdminForm, "Kelola aturan & CF"),
}


def staf_saja(view):
    return user_passes_test(
        lambda user: user.is_authenticated and user.is_staff,
        login_url="login_admin",
    )(view)


def beranda(request):
    return render(request, "diagnosis/beranda.html")


def login_admin(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect("dashboard_admin")
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_staff:
            login(request, user)
            return redirect("dashboard_admin")
        messages.error(request, "Username atau kata sandi tidak valid.")
    return render(request, "diagnosis/login.html")


@staf_saja
def dashboard_admin(request):
    return render(request, "diagnosis/dashboard_admin.html", {
        "jumlah_gejala": Gejala.objects.count(),
        "jumlah_diagnosis": Kerusakan.objects.count(),
        "jumlah_aturan": Aturan.objects.filter(aktif=True).count(),
        "jumlah_konsultasi": Konsultasi.objects.count(),
    })


@staf_saja
def kelola_data(request, jenis):
    if jenis not in ADMIN_DATA:
        raise Http404
    model, form_class, judul = ADMIN_DATA[jenis]
    daftar = model.objects.all()
    if jenis == "aturan":
        daftar = daftar.select_related("gejala", "kerusakan")
    cari = request.GET.get("q", "").strip()
    if cari:
        if jenis == "gejala":
            daftar = daftar.filter(Q(kode__icontains=cari) | Q(nama__icontains=cari))
        elif jenis == "diagnosis":
            daftar = daftar.filter(Q(kode__icontains=cari) | Q(nama__icontains=cari))
        else:
            daftar = daftar.filter(Q(kode__icontains=cari) | Q(gejala__kode__icontains=cari) | Q(gejala__nama__icontains=cari) | Q(kerusakan__kode__icontains=cari) | Q(kerusakan__nama__icontains=cari))
    return render(request, "diagnosis/admin_list.html", {"jenis": jenis, "judul": judul, "daftar": daftar, "cari": cari})


@staf_saja
def ubah_data(request, jenis, pk=None):
    if jenis not in ADMIN_DATA:
        raise Http404
    model, form_class, judul = ADMIN_DATA[jenis]
    instance = get_object_or_404(model, pk=pk) if pk else None
    form = form_class(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        if jenis == "aturan":
            obj.status_validasi = Aturan.StatusValidasi.TERVALIDASI
        elif jenis == "gejala":
            obj.tampil_di_konsultasi = True
        obj.save()
        messages.success(request, "Data berhasil disimpan.")
        return redirect("kelola_data", jenis=jenis)
    return render(request, "diagnosis/admin_form.html", {"jenis": jenis, "judul": judul, "form": form, "instance": instance})


@staf_saja
def hapus_data(request, jenis, pk):
    if jenis not in ADMIN_DATA:
        raise Http404
    model, _, judul = ADMIN_DATA[jenis]
    instance = get_object_or_404(model, pk=pk)
    if request.method == "POST":
        try:
            instance.delete()
            messages.success(request, "Data berhasil dihapus.")
        except ProtectedError:
            messages.error(request, "Data masih dipakai aturan atau riwayat, sehingga tidak dapat dihapus.")
        return redirect("kelola_data", jenis=jenis)
    return render(request, "diagnosis/admin_delete.html", {"jenis": jenis, "judul": judul, "instance": instance})


@staf_saja
def riwayat_konsultasi(request):
    daftar = Konsultasi.objects.all()
    cari = request.GET.get("q", "").strip()
    if cari.isdigit():
        daftar = daftar.filter(pk=int(cari))
    return render(request, "diagnosis/admin_riwayat.html", {"daftar": daftar, "cari": cari})


@staf_saja
def detail_riwayat(request, pk):
    konsultasi_item = get_object_or_404(Konsultasi, pk=pk)
    jawaban = konsultasi_item.jawaban.select_related("gejala").order_by("gejala__urutan", "gejala__kode")
    hasil = konsultasi_item.hasil_diagnosis.select_related("kerusakan").prefetch_related("detail_perhitungan__aturan__gejala")
    return render(request, "diagnosis/admin_riwayat_detail.html", {"konsultasi_item": konsultasi_item, "jawaban": jawaban, "hasil": hasil})


@staf_saja
def logout_admin(request):
    if request.method == "POST":
        logout(request)
    return redirect("beranda")


def konsultasi(request):
    gejala_list = Gejala.objects.filter(
        aktif=True,
        tampil_di_konsultasi=True,
    ).order_by("urutan", "kode")
    for gejala in gejala_list:
        gejala.bantuan = gejala.bantuan or {
            "G03": "Jawab bila Anda dapat melihat langsung cartridge. Jika tidak dapat memeriksanya, pilih Tidak tahu.",
            "G25": "Jawab hanya jika driver sudah diperiksa atau teknisi menyatakan bermasalah. Jika belum, pilih Tidak tahu.",
            "G29": "Periksa terminal dengan perangkat listrik lain. Pilih Tidak tahu bila belum memeriksa sumber listrik.",
            "G30": "Pilih gejala ini jika muncul pesan paper feed error pada layar printer atau komputer.",
            "G31": "Periksa selang hanya jika terlihat. Jika tidak dapat memastikannya, pilih Tidak tahu.",
        }.get(gejala.kode, "Pilih Tidak tahu jika Anda tidak dapat memastikan kondisi ini." if gejala.kode in {"G03", "G25", "G29", "G30", "G31"} else "")

    if request.method == "POST":
        form = KonsultasiForm(request.POST)

        if form.is_valid():
            konsultasi_baru = Konsultasi.objects.create()

            jawaban_dibuat = []

            for gejala in gejala_list:
                nilai = form.cleaned_data.get(
                    f"gejala_{gejala.pk}", ""
                )

                if nilai == "":
                    continue

                if nilai == "UNKNOWN":
                    cf_user = None
                    label = "Tidak tahu"
                else:
                    cf_user = Decimal(nilai)
                    label = form.LABEL_KEYAKINAN[nilai]

                jawaban_dibuat.append(
                    JawabanKonsultasi(
                        konsultasi=konsultasi_baru,
                        gejala=gejala,
                        label_keyakinan=label,
                        cf_user=cf_user,
                    )
                )

            JawabanKonsultasi.objects.bulk_create(jawaban_dibuat)

            hasil = proses_diagnosis(konsultasi_baru)

            return redirect(
                "hasil_diagnosis",
                konsultasi_id=konsultasi_baru.pk,
            )

    else:
        form = KonsultasiForm()

    return render(request, "diagnosis/konsultasi.html", {
        "form": form,
        "gejala_list": gejala_list,
    })




def hasil_diagnosis(request, konsultasi_id):
    data_konsultasi = get_object_or_404(
        Konsultasi,
        pk=konsultasi_id,
    )

    hasil = list(
        HasilDiagnosis.objects.filter(
            konsultasi=data_konsultasi,
        ).select_related(
            "kerusakan"
        ).prefetch_related(
            "detail_perhitungan__aturan"
        ).order_by("peringkat")
    )

    for item in hasil:
        item.nilai_persen = item.nilai_cf * Decimal("100")

    return render(request, "diagnosis/hasil.html", {
        "konsultasi": data_konsultasi,
        "hasil": hasil,
    })
