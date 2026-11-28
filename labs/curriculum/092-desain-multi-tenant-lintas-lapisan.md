# UC-092: Desain multi-tenant lintas lapisan

| | |
|---|---|
| Level | 5 - Pakar |
| Area | Desain |
| Sumber materi | Day 1 U2, Day 2 U5, Day 5 |
| Jenis | TEORI, konsep/desain dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 45 menit |
| Status uji | tidak dieksekusi (tidak ada perangkat/kluster di laptop; kunci jawaban saja) |

## Tujuan

Merancang isolasi tenant dari jaringan sampai orkestrasi dan menunjukkan titik kontrol tiap lapisan.

## Langkah

1. Pilih mekanisme untuk compute fabric, tenant access, storage, orkestrasi, manajemen.
2. Tuliskan siapa/apa yang menegakkan dan cara mengauditnya.

## Solusi

```bash
Compute fabric (IB)  : PKEY per tenant (full/limited), M_Key untuk proteksi manajemen; SHARP multi-tenant.
Tenant access (Eth)  : VNI per tenant (L2) dan VRF + L3 VNI (L3); BlueField-3 sebagai batas zero-trust.
Storage               : segmentasi jaringan storage + kebijakan akses di sisi storage; BF3 mengoffload.
Orkestrasi            : namespace Kubernetes + ResourceQuota + RBAC; Slurm partisi/akun.
Manajemen             : control plane terisolasi dari compute; BCM RBAC, audit trail, LDAP.
Audit                 : IaC sebagai sumber kebenaran, validasi otomatis (seperti make verify), topology compare, log.
```

## Pertanyaan dan jawaban

<details><summary>Titik kegagalan isolasi paling umum?</summary>

Salah konfigurasi manual (port di VLAN/VNI salah, PKEY salah) dan jalur manajemen yang tidak terpisah.
</details>

<details><summary>Bagaimana membuktikan isolasi ke auditor?</summary>

Uji negatif otomatis (tenant A tidak mencapai B) di tiap lapisan, dijalankan berkala dan dilampirkan sebagai bukti.
</details>
