# UC-085: Drill: monitoring BCM, trigger, dan action

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | BCM |
| Sumber materi | Day 5 U3 (Monitoring) |
| Jenis | DRILL, latihan perintah dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 25 menit |
| Status uji | tidak dieksekusi (tidak ada perangkat/kluster di laptop; kunci jawaban saja) |

## Tujuan

Memahami rantai data producer -> measurable -> trigger -> action (tidak dijalankan: tidak ada BCM).

## Langkah

1. Susun contoh: suhu CPU >= 100 C memicu power off node.

## Drill (kunci jawaban)

```bash
# komponen
```
Data producer (sampling), measurable (metric, health check PASS/FAIL/UNKNOWN, enumeration), consolidator (rata-rata hari/jam/minggu), trigger (ekspresi true/false), action (skrip).

```bash
# severity
```
0 debug/info, 10 notice, 20 warning, 30 error, 40 alert; trigger juga dipantau untuk flapping.

```bash
# action contoh
```
PowerOn, PowerOff, PowerReset, Drain, Undrain, Reboot, Shutdown, ImageUpdate, Event, killprocess, remount, testaction, email ke admin.

```bash
[bcm-head1]% monitoring setup use ldap
[bcm-head1->monitoring->setup[ldap]]% set disabled yes
[...]% commit
```
Menonaktifkan health check ldap lewat cmsh.

## Pertanyaan dan jawaban

<details><summary>Apa itu flapping?</summary>

Measurable naik-turun melewati ambang berulang dalam waktu singkat; BCM memicu flapping alert.
</details>
