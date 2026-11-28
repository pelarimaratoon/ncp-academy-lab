"""Level 5 - Pakar (091-100)."""
import os

from curriculum.api import U, H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = "clab-ncp-bootcamp-"
UC = "python3 %s/validation/usecases.py " % ROOT
VER = "python3 %s/validation/verify.py " % ROOT

U(id=91, level=5, area="Desain", src="Day 1 U2 (reference architecture)", kind="CALC", mins=30,
  title="Desain fabric 1.024 GPU: jumlah server, leaf, spine",
  goal="Menghitung kebutuhan compute fabric non-blocking untuk 1.024 GPU dengan switch 64 port.",
  steps=["Server HGX = 8 GPU -> jumlah server.", "Setiap GPU 1 port; leaf 32 port bawah -> jumlah leaf.", "Non-blocking: leaf 32 uplink; spine 64 port -> jumlah spine."],
  calc="[1024//8, 1024//32, 1024//32*32//64]", expect=[128, 32, 16],
  solution="""server = 1024/8 = 128;  leaf = 1024/32 = 32;  spine = (32 leaf x 32 uplink)/64 port = 16
Total port compute = 1024 + kabel leaf-spine 1024. Catat: desain rail-optimized memecah leaf per rail (8 rail), sehingga 32 leaf = 8 rail x 4 leaf per rail.""",
  qa=[("Bagaimana jika oversubscription 2:1 diizinkan?", "Leaf 43 bawah : 21 atas; jumlah spine turun sekitar setengah tetapi collective lintas-rail bisa tersendat; hindari untuk training berskala besar.")])

U(id=92, level=5, area="Desain", src="Day 1 U2, Day 2 U5, Day 5", kind="TEORI", mins=45,
  title="Desain multi-tenant lintas lapisan",
  goal="Merancang isolasi tenant dari jaringan sampai orkestrasi dan menunjukkan titik kontrol tiap lapisan.",
  steps=["Pilih mekanisme untuk compute fabric, tenant access, storage, orkestrasi, manajemen.", "Tuliskan siapa/apa yang menegakkan dan cara mengauditnya."],
  solution="""Compute fabric (IB)  : PKEY per tenant (full/limited), M_Key untuk proteksi manajemen; SHARP multi-tenant.
Tenant access (Eth)  : VNI per tenant (L2) dan VRF + L3 VNI (L3); BlueField-3 sebagai batas zero-trust.
Storage               : segmentasi jaringan storage + kebijakan akses di sisi storage; BF3 mengoffload.
Orkestrasi            : namespace Kubernetes + ResourceQuota + RBAC; Slurm partisi/akun.
Manajemen             : control plane terisolasi dari compute; BCM RBAC, audit trail, LDAP.
Audit                 : IaC sebagai sumber kebenaran, validasi otomatis (seperti make verify), topology compare, log.""",
  qa=[("Titik kegagalan isolasi paling umum?", "Salah konfigurasi manual (port di VLAN/VNI salah, PKEY salah) dan jalur manajemen yang tidak terpisah."), ("Bagaimana membuktikan isolasi ke auditor?", "Uji negatif otomatis (tenant A tidak mencapai B) di tiap lapisan, dijalankan berkala dan dilampirkan sebagai bukti.")])

U(id=93, level=5, area="Insiden", src="UC3", kind="RUN", lab="bootcamp", mins=35,
  title="Insiden: fabric lambat karena polarisasi ECMP",
  goal="Mendiagnosis dan memperbaiki distribusi trafik yang menumpuk di satu uplink.",
  steps=["Gejala: throughput antar-server jauh di bawah kapasitas dan satu uplink jenuh.", "Ukur distribusi: `python3 validation/usecases.py uc3-measure`.", "Akar masalah: hash policy 0 (L3). Perbaikan: `sysctl -w net.ipv4.fib_multipath_hash_policy=1`.", "Ukur ulang."],
  base="p05-bgp-unnumbered", wait=20, timeout=120,
  checks=[("local", "docker exec %sleaf1 sysctl -w net.ipv4.fib_multipath_hash_policy=0 >/dev/null; %suc3-measure" % (B, UC), r"(100\.0%|9\d\.\d%)", "insiden direproduksi: satu uplink >= 90%"),
          ("local", "docker exec %sleaf1 sysctl -w net.ipv4.fib_multipath_hash_policy=1 >/dev/null; %suc3-measure" % (B, UC), r"swp1:\s+[2-7]\d\.\d%.*swp2:\s+[2-7]\d\.\d%", "setelah perbaikan terdistribusi seimbang")],
  qa=[("Mengapa hash L3 buruk untuk AI?", "Beberapa pasangan IP besar menghasilkan sedikit aliran besar; tanpa port dalam hash mereka bertumpuk pada jalur yang sama.")])

U(id=94, level=5, area="Insiden", src="UC2", kind="RUN", lab="bootcamp", mins=35,
  title="Insiden: tenant bocor, deteksi dan perbaikan",
  goal="Mendeteksi port yang salah VLAN lewat audit dan memulihkan isolasi.",
  steps=["Gejala: tenant B melihat host tenant A.", "Audit: `bridge vlan show dev swp9` di leaf2 menunjukkan VLAN 100 (seharusnya 200).", "Perbaikan: `nv set interface swp9 bridge domain br_default access 200`, apply.", "Uji negatif ulang."],
  base="uc2-tenancy", wait=20,
  pre=[("leaf2", "nv set interface swp9 bridge domain br_default access 100; nv config apply >/dev/null; sleep 3")],
  checks=[("leaf2", "bridge vlan show dev swp9", r"100", "audit menemukan swp9 di VLAN 100 (salah)"), ("host1", "ping -c 2 -W 2 192.168.1.14", r" 0% packet loss", "kebocoran terbukti"),
          ("local", "docker exec %sleaf2 sh -c 'nv set interface swp9 bridge domain br_default access 200; nv config apply >/dev/null'; sleep 4; docker exec %shost1 ping -c 2 -W 1 192.168.1.14" % (B, B), r" 100% packet loss", "isolasi pulih setelah perbaikan")],
  qa=[("Pelajaran proses?", "Perubahan manual tanpa validasi memicu insiden; tambahkan uji negatif otomatis ke pipeline perubahan.")])

U(id=95, level=5, area="Insiden", src="Day 2 U3, U4", kind="RUN", lab="ib", fresh=True, mins=35,
  title="Insiden InfiniBand: link degradasi dan pengurasan (drain)",
  goal="Menemukan link dengan error tinggi dan mengeluarkannya dari fabric tanpa memutus layanan.",
  steps=["Suntik error pada uplink leaf01 port 21.", "Deteksi: `perfquery 2 21` menunjukkan SymbolErrorCounter tinggi.", "Mitigasi: lepas link (Unlink), sweep SM.", "Verifikasi: semua tujuan lewat port 22 dan jalur tetap ada."],
  pre=[("ibsim", "ibsim-cmd PerformanceSet '\"leaf01\"[21]' PortCounters.SymbolErrorCounter=4000 >/dev/null")],
  checks=[("ib:", "perfquery 2 21", r"SymbolErrorCounter:\.+4000", "port 21 error tinggi terdeteksi"),
          ("ib:", "ibsim-cmd Unlink '\"leaf01\"[21]' >/dev/null; pkill -HUP opensm; sleep 6; ibroute 2 | grep -c ' 021 '", r"^0$", "tidak ada tujuan lagi lewat port 21"),
          ("ib:", "ibtracert 5 8", r"spine02", "trafik tetap mengalir lewat spine02")],
  post=[("ibsim", "ibsim-cmd ReLink '\"leaf01\"[21]' >/dev/null; pkill -HUP opensm")],
  qa=[("Mengapa drain lebih baik daripada membiarkan link error?", "Link ber-BER tinggi memicu retransmisi dan stall collective; mengeluarkannya lebih baik daripada throughput bergetar.")])

U(id=96, level=5, area="Insiden", src="Day 5 Performance (MTU)", kind="RUN", lab="bootcamp", mins=35,
  title="Insiden: MTU tidak konsisten di jalur",
  goal="Mendiagnosis kegagalan paket besar akibat satu hop ber-MTU kecil dan memperbaikinya.",
  steps=["Host MTU 9000; leaf1 swp1-2 MTU 1500 (salah).", "Gejala: ping kecil lolos, `ping -M do -s 8972` gagal.", "Perbaikan: MTU 9216 di uplink, apply, `ip route flush cache` di host; ping besar lolos."],
  base="p05-bgp-unnumbered", hosts={"host1": "ip link set eth2 mtu 9000", "host3": "ip link set eth2 mtu 9000"}, wait=20,
  pre=[("leaf1", "nv set interface swp1-2 link mtu 1500; nv config apply >/dev/null")], timeout=60,
  checks=[("host1", "ping -c 2 -W 2 172.16.28.2", r" 0% packet loss", "ping kecil lolos"), ("host1", "ping -c 2 -W 2 -M do -s 8972 172.16.28.2", r"!, 0% packet loss|!2 received", "ping jumbo gagal (MTU 1500 di uplink)"),
          ("local", "docker exec %sleaf1 sh -c 'nv set interface swp1-2 link mtu 9216; nv config apply >/dev/null'; sleep 15; docker exec %shost1 sh -c \'ip route flush cache; ping -c 2 -W 2 -M do -s 8972 172.16.28.2\'" % (B, B), r" 0% packet loss", "jumbo lolos setelah MTU diperbaiki")],
  qa=[("Mengapa gejalanya bisa menipu?", "Ping kecil, DNS, SSH tetap jalan; hanya aliran bersegmen besar (RDMA/TCP jumbo) yang gagal sehingga job training terlihat 'hang'.")])

U(id=97, level=5, area="Capstone", src="Seluruh Day 3-4, Day 1 U2", kind="RUN", lab="uc1", mins=90,
  title="Capstone Ethernet: bangun rail fabric dari nol sampai lulus verifikasi",
  goal="Membangun underlay rail-optimized sesuai spesifikasi (BGP unnumbered + BFD, 4 rail, 2 spine) dan melewati seluruh pemeriksaan otomatis.",
  steps=["Baca spesifikasi di `labs/uc1-rail-fabric/README.md` (alamat 10.<rail>.<server>.0/31, ASN spine 65000, leaf 65001-65004).", "Deploy kerangka: `make uc UC=1 A=up` (solusi disertakan; untuk latihan hapus isi `labs/uc1-rail-fabric/solution/*.nv` lalu tulis sendiri dan `nvl load`).",
         "Jalankan `make verify P=uc1`: 11 pemeriksaan termasuk failover terukur.", "Tambahkan satu server dan satu rail baru lewat UI (`make ui`) dan verifikasi."],
  timeout=120,
  checks=[("local", VER + "uc1", r"11 passed, 0 failed", "11 pemeriksaan capstone lulus")],
  qa=[("Apa tanda desain Anda benar-benar siap?", "Semua pemeriksaan otomatis hijau termasuk uji kegagalan (failover) dan uji negatif, bukan hanya ping yang berhasil.")])

U(id=98, level=5, area="Capstone", src="Day 2 seluruh", kind="RUN", lab="ib", fresh=True, mins=60,
  title="Capstone InfiniBand: runbook operasi harian",
  goal="Menjalankan pemeriksaan harian fabric (SM, inventaris, link, jalur, counter) dan skenario kegagalan sampai pulih.",
  steps=["Pemeriksaan harian: sminfo, ibswitches/ibhosts, iblinkinfo, perfquery.", "Skenario: putus link, deteksi, pemulihan (UC4).", "Jalankan `make verify P=ib` dan `make verify P=uc4`."],
  timeout=120,
  checks=[("local", VER + "ib", r"5 passed, 0 failed", "pemeriksaan harian fabric lulus"), ("local", VER + "uc4", r"5 passed, 0 failed", "skenario kegagalan dan pemulihan lulus")],
  qa=[("Apa yang harus ada di runbook nyata tetapi tidak bisa disimulasikan di sini?", "ibdiagnet terjadwal, firmware check, BER test, UFM health/topology compare, dan penanganan fisik kabel.")])

U(id=99, level=5, area="Capstone", src="Seluruh Day 1-5", kind="TEORI", mins=60,
  title="Capstone cluster: dari rak sampai job berjalan (checklist end-to-end)",
  goal="Menyusun urutan validasi lengkap sebelum cluster diserahkan ke tenant.",
  steps=["Urutkan lapisan dari fisik sampai aplikasi.", "Tulis kriteria lulus untuk tiap lapisan."],
  solution="""1 Fisik/OOB    : power, kabel (LLDP/PTM cocok rencana), BMC terjangkau di jaringan manajemen.
2 Provisioning : BCM: node ditemukan, kategori dan software image benar, node boot dan tersinkron.
3 Ethernet     : underlay BGP unnumbered + BFD up, ECMP, MTU konsisten, EVPN/VNI per tenant, uji negatif isolasi.
4 InfiniBand   : SM master (UFM HA), LID/LFT lengkap, ibdiagnet bersih (speed/width, counter), partisi per tenant.
5 Storage      : throughput baca/tulis dari semua node; checkpoint uji.
6 GPU          : dcgmi diag, nvidia-smi topo, MIG sesuai rencana, benchmark NIC (ib_write_bw) mendekati line rate dengan NUMA benar.
7 Orkestrasi   : Slurm/K8s; GPU/Network Operator; quota dan namespace tenant.
8 Keamanan     : RBAC, audit, zero trust, control plane terpisah.
9 Aplikasi     : job NCCL all-reduce multi-node memenuhi target bus bandwidth.""",
  qa=[("Urutan mana yang tidak boleh dibalik?", "Fisik dan jaringan harus sehat sebelum menyalahkan aplikasi; benchmark NIC sebelum NCCL; NCCL sebelum job produksi.")])

U(id=100, level=5, area="Ujian", src="Seluruh materi", kind="TEORI", mins=60,
  title="Ujian akhir: 20 pertanyaan lintas topik",
  goal="Mengukur penguasaan seluruh kurikulum. Jawab tanpa melihat solusi, lalu cocokkan.",
  steps=["Jawab 20 pertanyaan di bagian jawaban (sembunyikan dulu jawabannya).", "Nilai: >= 16 benar = siap; 12-15 = ulangi use case area yang salah; < 12 = ulangi dari level sebelumnya."],
  qa=[("1. Sebut tiga jaringan terpisah pada arsitektur NCP HGX.", "E-W compute (InfiniBand), N-S tenant/in-band (Ethernet), storage; plus out-of-band manajemen."),
      ("2. Mengapa spine eBGP-everywhere memakai satu ASN bersama?", "Menyederhanakan (transit saja); konsekuensinya spine tidak saling melihat loopback karena AS-path loop."),
      ("3. Hitung bandwidth IB 400G, MTU 4092, overhead 42 B.", "400 x 4092/4134 = 395,9 Gbps."),
      ("4. Apa yang menentukan LID dan siapa yang memberikannya?", "Subnet Manager saat inisialisasi; berbeda dari GUID tetap pabrik."),
      ("5. Aturan komunikasi PKEY?", "full-full ya, full-limited ya, limited-limited tidak."),
      ("6. Mengapa BFD untuk AI fabric?", "Konvergensi sub-detik; timer BGP 9 detik membuat job training berhenti."),
      ("7. Apa itu polarisasi ECMP dan solusinya?", "Aliran besar bertumpuk di satu jalur karena hash L3; hash L4/flowlet/adaptive routing/spraying."),
      ("8. Overhead VXLAN dan MTU underlay yang aman?", "50 byte; underlay 9216 untuk host 9000."),
      ("9. Beda VNI dan VLAN?", "VLAN lokal per leaf; VNI global per segmen overlay."),
      ("10. Apa bedanya EVPN Type-2, Type-3, Type-5?", "MAC/IP, inclusive multicast (VTEP flood list), prefix IP."),
      ("11. Mengapa symmetric routing lebih skalabel?", "Leaf tidak perlu semua subnet; routing di ingress dan egress via L3 VNI."),
      ("12. Mengapa MTU tidak konsisten berbahaya?", "Paket besar dijatuhkan, ping kecil tetap normal sehingga sulit dideteksi."),
      ("13. Apa itu MIG dan batasnya?", "Partisi GPU hingga 7 instance terisolasi per GPU; 56 per sistem 8 GPU."),
      ("14. Beda kategori node dan software image di BCM?", "Kategori = konfigurasi bersama; image = isi filesystem node."),
      ("15. Prioritas role di BCM?", "Kategori 250, overlay 500 default (0-1000 kecuali 250/750), node 750."),
      ("16. Fungsi ibdiagnet -pc?", "Membersihkan counter sebelum periode uji."),
      ("17. Fungsi UFM topology compare?", "Membandingkan topologi saat ini dengan snapshot master untuk menemukan perubahan."),
      ("18. Apa yang dilakukan GPU Operator?", "Mengotomasi driver, toolkit, device plugin, DCGM exporter, MIG manager."),
      ("19. Mengapa training butuh storage baca cepat dan cache?", "Dataset dibaca berulang tiap epoch dengan urutan acak."),
      ("20. Bagaimana membuktikan isolasi tenant?", "Uji negatif otomatis di tiap lapisan dan audit konfigurasi, bukan hanya uji positif.")])
