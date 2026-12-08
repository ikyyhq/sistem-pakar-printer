
from django.urls import path

from . import views

urlpatterns = [
    path("", views.beranda, name="beranda"),
    path("konsultasi/", views.konsultasi, name="konsultasi"),
    path("admin-masuk/", views.login_admin, name="login_admin"),
    path("admin-panel/", views.dashboard_admin, name="dashboard_admin"),
    path("admin-panel/data/<str:jenis>/", views.kelola_data, name="kelola_data"),
    path("admin-panel/data/<str:jenis>/tambah/", views.ubah_data, name="tambah_data"),
    path("admin-panel/data/<str:jenis>/<int:pk>/ubah/", views.ubah_data, name="ubah_data"),
    path("admin-panel/data/<str:jenis>/<int:pk>/hapus/", views.hapus_data, name="hapus_data"),
    path("admin-panel/riwayat/", views.riwayat_konsultasi, name="riwayat_konsultasi"),
    path("admin-panel/riwayat/<int:pk>/", views.detail_riwayat, name="detail_riwayat"),
    path("admin-keluar/", views.logout_admin, name="logout_admin"),
    path(
        "hasil/<int:konsultasi_id>/",
        views.hasil_diagnosis,
        name="hasil_diagnosis",
    ),
]
