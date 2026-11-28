"""Level 6 - Spesialis (101-116): kongesti (ECN, PFC, DCQCN) dan compute terdistribusi (all-reduce)."""
import os

from curriculum.api import U

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CP = "python3 %s/validation/compute.py " % ROOT
ARE = "Kongesti & lossless"
ARC = "Komputasi terdistribusi"

ECN_LEAF = ["nv set interface swp8-9 bridge domain br_default access 10", "nv set interface swp9 qos shaper rate 100",
            "nv set qos congestion-control ecn on", "nv set qos congestion-control min-threshold 30000", "nv set qos congestion-control max-threshold 90000"]


def ecn_hosts(flag):
    f = "ip addr flush dev eth2; ip link set eth2 mtu 1500 up; ip addr add %s dev eth2; sysctl -w net.ipv4.tcp_ecn=" + str(flag)
    return {"host1": f % "10.9.0.1/24", "host2": f % "10.9.0.2/24"}


MODEL_NOTE = "Ini MODEL deterministik (laptop tidak punya NIC RoCE/DCB); hasilnya menunjukkan perilaku, bukan angka hardware."

U(id=101, level=6, area=ARE, src="Day 3 (QoS/RoCE), Day 1 U2", kind="CALC", mins=15,
  title="Probabilitas marking ECN (RED)",
  goal="Menghitung probabilitas switch menandai paket CE pada antrean tertentu.",
  steps=["RED memarkir paket secara linear antara Kmin dan Kmax: p = Pmax x (q - Kmin) / (Kmax - Kmin).", "Hitung untuk Kmin=30.000 B, Kmax=90.000 B, Pmax=0,02 dan antrean 60.000 B.", "Di bawah Kmin tidak ada marking; di atas Kmax semua paket ditandai."],
  calc="0.02*(60000-30000)/(90000-30000)", expect=0.01, tol=1e-9,
  solution="p = 0,02 x 30.000 / 60.000 = 0,01 (1%). Di antrean 90.000 B atau lebih marking menjadi 100% pada implementasi ECN switch umum.",
  qa=[("Mengapa marking dimulai sebelum buffer penuh?", "Agar sender mengurangi laju sebelum paket terbuang; ECN memberi sinyal kongesti tanpa membuang paket.")])

U(id=102, level=6, area=ARE, src="Day 3 (QoS/RoCE), lab ECN", kind="RUN", lab="bootcamp", mins=25,
  title="Kongesti tanpa ECN: paket terbuang",
  goal="Membuat bottleneck 100 Mbit di swp9 leaf1 dan melihat paket dibuang ketika sender tidak mendukung ECN.",
  steps=["Pada leaf1: `nv set interface swp9 qos shaper rate 100` (ekstensi lab nv-lite untuk membuat bottleneck) dan aktifkan RED: `nv set qos congestion-control ecn on` dengan Kmin 30.000 dan Kmax 90.000.", "Host1 dan host2 satu subnet 10.9.0.0/24 (VLAN 10) dengan `tcp_ecn=0`.", "Jalankan 4 aliran iperf3 dari host1 ke host2: `python3 validation/compute.py ecn-run --keep`.", "Lihat `nv show qos` pada leaf1: marked 0, dropped besar."],
  setup={"leaf1": ECN_LEAF}, hosts=ecn_hosts(0), timeout=90,
  checks=[("local", CP + "ecn-run --keep", r"ecn=off .*marked=0 dropped=([1-9]\d{2,})", "TCP tanpa ECN: RED membuang paket (dropped >= 100), marked 0")],
  qa=[("Mengapa RED membuang paket di sini?", "Paket tanpa bit ECT tidak boleh ditandai, jadi satu-satunya cara memberi sinyal kongesti adalah membuangnya."), ("Apa dampak drop pada RDMA?", "RoCE sangat sensitif terhadap kehilangan paket (go-back-N), sehingga jaringan AI memakai ECN/PFC agar nyaris tanpa drop.")])

U(id=103, level=6, area=ARE, src="Day 3 (QoS/RoCE), lab ECN", kind="RUN", lab="bootcamp", mins=25,
  title="ECN aktif: marking menggantikan drop",
  goal="Mengaktifkan ECN di sender sehingga switch menandai (CE) alih-alih membuang paket pada bottleneck yang sama.",
  steps=["Gunakan konfigurasi UC-102 (bottleneck 100 Mbit + RED ecn).", "Aktifkan ECN di host: `sysctl -w net.ipv4.tcp_ecn=1` (host1 dan host2).", "Ulangi `python3 validation/compute.py ecn-run --keep`.", "`nv show qos`: marked ratusan, dropped hampir nol; throughput tetap ~95 Mbit."],
  setup={"leaf1": ECN_LEAF}, hosts=ecn_hosts(1), timeout=90,
  checks=[("local", CP + "ecn-run --keep", r"ecn=on mbps=(9\d|8\d) marked=([1-9]\d{2,}) dropped=\d{1,2}\s*$", "ECN: marked >= 100, dropped < 100, throughput ~90+ Mbit")],
  qa=[("Apa yang dilakukan TCP saat menerima ECE?", "Mengurangi cwnd seperti saat loss tetapi tanpa retransmisi; pada RoCE fungsi ini dilakukan DCQCN lewat CNP.")])

U(id=104, level=6, area=ARE, src="Day 3 (QoS/RoCE), tuning", kind="RUN", lab="bootcamp", mins=30,
  title="Tuning ambang ECN: rendah vs tinggi",
  goal="Membandingkan jumlah marking dengan ambang rendah (Kmin 5 KB, Kmax 15 KB) dan tinggi (150 KB / 400 KB) pada beban yang sama.",
  steps=["Jalankan `python3 validation/compute.py ecn-run --min 5000 --max 15000`.", "Jalankan lagi dengan `--min 150000 --max 400000`.", "Bandingkan kolom marked: ambang rendah menandai jauh lebih banyak sehingga antrean (latensi) lebih pendek, dengan risiko throughput turun jika terlalu agresif."],
  setup={"leaf1": ECN_LEAF}, hosts=ecn_hosts(1), timeout=120,
  checks=[("local", "a=$(%secn-run --min 5000 --max 15000 | sed 's/.*marked=\\([0-9]*\\).*/\\1/'); b=$(%secn-run --min 150000 --max 400000 | sed 's/.*marked=\\([0-9]*\\).*/\\1/'); echo low=$a high=$b; [ $a -gt $((b*5)) ] && echo LOW_MARKS_MORE" % (CP, CP), r"LOW_MARKS_MORE", "ambang rendah menghasilkan >= 5x lebih banyak marking")],
  qa=[("Bagaimana memilih Kmin dan Kmax di produksi?", "Kmin kira-kira 1 BDP-hop, Kmax beberapa kali Kmin, lalu disetel dengan uji beban nyata; terlalu rendah memangkas throughput, terlalu tinggi menambah latensi dan risiko overflow.")])

U(id=105, level=6, area=ARE, src="Day 1 U2, Day 3 (PFC)", kind="CALC", mins=20,
  title="Menghitung headroom PFC",
  goal="Menghitung buffer headroom minimum per port per prioritas agar PFC tidak kehilangan paket.",
  steps=["Headroom = 2 x MTU (paket yang sedang dikirim di kedua sisi) + data in-flight selama round trip kabel + data selama waktu reaksi pause.", "Parameter: 400 Gbps, MTU 4096 B, kabel 100 m (5 ns/m, satu arah), waktu reaksi 1 us.", "In-flight round trip = 2 x 500 ns x 50 GB/s = 50.000 B; reaksi = 1 us x 50 GB/s = 50.000 B."],
  calc="2*4096 + 2*100*5e-9*(400e9/8) + 1e-6*(400e9/8)", expect=108192, tol=1,
  solution="headroom = 8.192 + 50.000 + 50.000 = 108.192 byte per port per prioritas lossless. Dengan 64 port x 2 prioritas lebih dari 13 MB hanya untuk headroom.",
  qa=[("Mengapa kabel lebih panjang butuh headroom lebih besar?", "Lebih banyak data masih dalam perjalanan setelah frame pause dikirim; headroom harus menampungnya agar tidak ada drop."), ("Apa akibat headroom kurang?", "Drop di jaringan lossless, yang merusak asumsi RoCE dan memicu retransmisi besar.")])

U(id=106, level=6, area=ARE, src="Day 3 (QoS/RoCE)", kind="DRILL", mins=25,
  title="Drill konfigurasi RoCE: PFC + ECN di Cumulus",
  goal="Menghafal alur konfigurasi QoS RoCE di switch NVIDIA Spectrum/Cumulus.",
  steps=["Tuliskan perintah mengaktifkan profil RoCE lossless.", "Tuliskan perintah mengatur ambang ECN per traffic class.", "Tuliskan perintah memeriksa PFC dan counter pause.", "Cocokkan dengan kunci jawaban; selalu verifikasi sintaks pada dokumentasi rilis Anda."],
  drill=[("nv set qos roce enable on\nnv set qos roce mode lossless\nnv config apply", "Mengaktifkan profil RoCE bawaan (PFC pada prioritas 3 dan ECN) dalam mode lossless."),
         ("nv set qos congestion-control default-global traffic-class 3 min-threshold 500000 max-threshold 1500000 ecn enabled", "Mengatur ambang ECN/RED untuk traffic class RoCE; nama profil dan sintaks dapat berbeda per rilis."),
         ("nv show qos roce\nnv show qos pfc\nnv show interface swp1 qos pfc", "Memeriksa status RoCE dan PFC; counter pause (tx/rx) menunjukkan port yang mem-pause."),
         ("nv set qos congestion-control ecn on   # di nv-lite lab ini", "Di nv-lite perintah ini dirender menjadi `tc qdisc ... red ecn` pada semua swp; PFC dicatat tetapi tidak ditegakkan (veth tidak punya DCB).")],
  qa=[("Mengapa RoCE memakai PFC dan ECN bersamaan?", "ECN menjaga antrean pendek dengan menurunkan laju sender (DCQCN); PFC adalah jaring pengaman lossless agar tidak ada drop saat burst.")])

U(id=107, level=6, area=ARE, src="Day 3 (PFC), model", kind="RUN", lab="model", mins=20,
  title="PFC: lossless vs lossy (model)",
  goal="Menunjukkan bahwa PFC mengubah overflow buffer menjadi pause sehingga tidak ada paket terbuang. " + MODEL_NOTE,
  steps=["Jalankan `python3 validation/compute.py pfc-sim --pfc 0`: incast 150% menghasilkan ribuan drop.", "Jalankan `--pfc 1`: drop 0 dan ada pause event (XOFF/XON).", "Ubah ambang XOFF/XON di `pfc_sim()` untuk melihat efeknya."],
  checks=[("local", CP + "pfc-sim --pfc 0", r"pfc=off .*drops=([1-9]\d+) pause_events=0", "tanpa PFC: buffer overflow, drop > 0"), ("local", CP + "pfc-sim --pfc 1", r"pfc=on .*drops=0 pause_events=([1-9]\d*)", "dengan PFC: drop 0, ada pause event")],
  qa=[("Apa risiko PFC?", "Pause menyebar mundur (head-of-line blocking, PFC storm, deadlock); karena itu perlu watchdog dan ECN agar pause jarang terjadi.")])

U(id=108, level=6, area=ARE, src="Day 3 (PFC), model", kind="RUN", lab="model", mins=20,
  title="Head-of-line blocking karena PFC (model)",
  goal="Memperlihatkan korban (victim) yang berbagi prioritas dengan aggressor ikut terhenti, dan bahwa prioritas terpisah menyelamatkannya. " + MODEL_NOTE,
  steps=["`pfc-sim --pfc 1 --same-prio 1`: victim hanya mendapat sekitar 67%.", "`pfc-sim --pfc 1 --same-prio 0`: victim 100% karena pause hanya pada prioritas aggressor.", "Simpulkan: pisahkan kelas trafik (prioritas) dan jangan menjadikan semua trafik lossless."],
  checks=[("local", CP + "pfc-sim --pfc 1 --same-prio 1", r"same_priority=yes .*victim_pct=([5-7]\d)\s*$", "prioritas sama: victim 50-79%"), ("local", CP + "pfc-sim --pfc 1 --same-prio 0", r"same_priority=no .*victim_pct=100", "prioritas berbeda: victim 100%")],
  qa=[("Bagaimana PFC storm terjadi?", "NIC/switch macet terus-menerus mengirim pause sehingga pause menjalar ke seluruh fabric; PFC watchdog memutus prioritas yang macet.")])

U(id=109, level=6, area=ARE, src="Day 3 (RoCE/DCQCN), model", kind="RUN", lab="model", mins=25,
  title="DCQCN konvergen ke pembagian adil (model)",
  goal="Memodelkan 4 sender RoCE yang memakai ECN/CNP untuk berbagi satu link 100 sampai utilisasi tinggi dan adil. " + MODEL_NOTE,
  steps=["Jalankan `python3 validation/compute.py dcqcn-sim`.", "Output: util (total laju / kapasitas), fairness (indeks Jain), qmax.", "Baca fungsi `dcqcn_sim()` untuk melihat cut rate alpha/2 dan recovery."],
  checks=[("local", CP + "dcqcn-sim", r"util=(0\.9\d|1\.0\d) fairness=(0\.9\d|1\.00)", "utilisasi >= 0.9 dan fairness >= 0.9")],
  qa=[("Apa peran CNP?", "Congestion Notification Packet: receiver mengirimnya ke sender saat menerima paket CE; sender menurunkan laju dengan faktor alpha/2.")])

U(id=110, level=6, area=ARE, src="Day 3 (RoCE/DCQCN), tuning", kind="RUN", lab="model", mins=25,
  title="Ambang ECN menentukan kedalaman antrean (model)",
  goal="Membuktikan Kmax rendah menjaga antrean pendek pada DCQCN. " + MODEL_NOTE,
  steps=["`dcqcn-sim --kmin 5 --kmax 15` dan `dcqcn-sim --kmin 60 --kmax 200`.", "Bandingkan qmax: ambang rendah menghasilkan antrean maksimum jauh lebih kecil.", "Utilisasi tetap tinggi pada keduanya."],
  checks=[("local", "a=$(%sdcqcn-sim --kmin 5 --kmax 15 | sed 's/.*qmax=\\([0-9]*\\).*/\\1/'); b=$(%sdcqcn-sim --kmin 60 --kmax 200 | sed 's/.*qmax=\\([0-9]*\\).*/\\1/'); echo low=$a high=$b; [ $a -lt $b ] && echo LOW_QUEUE_SMALLER" % (CP, CP), r"LOW_QUEUE_SMALLER", "ambang rendah: antrean maksimum lebih kecil")],
  qa=[("Mengapa antrean pendek penting untuk AI?", "Latensi ekor memperlambat setiap iterasi collective; satu link lambat menahan seluruh job.")])

U(id=111, level=6, area=ARE, src="Day 3, Day 1 U2", kind="TEORI", mins=30,
  title="Merancang jaringan lossless: ECN, PFC, atau routing adaptif?",
  goal="Memilih kombinasi mekanisme kongesti yang tepat untuk fabric training AI.",
  steps=["Tuliskan tujuan: drop nyaris nol, latensi ekor rendah, tanpa deadlock.", "Petakan peran ECN, PFC, adaptive routing/packet spraying, dan buffer.", "Tentukan di mana masing-masing dikonfigurasi (NIC, leaf, spine)."],
  solution="""ECN + DCQCN : kontrol laju sender, menjaga antrean pendek (pilihan utama).
PFC         : jaring pengaman lossless pada prioritas RoCE saja; ambang XOFF di atas ambang ECN agar ECN bereaksi lebih dulu.
Adaptive routing / spraying : meratakan beban antar-uplink (UC-093 menunjukkan polarisasi ECMP) sehingga kongesti lokal berkurang.
Buffer/headroom : hitung per port (UC-105).
Operasional  : PFC watchdog, pantau counter pause/ECN, pisahkan kelas trafik (UC-108).""",
  qa=[("Mengapa ambang ECN harus lebih rendah dari XOFF?", "Agar sender sudah memperlambat sebelum PFC perlu mem-pause; PFC tinggal untuk lonjakan yang tidak sempat dikendalikan ECN.")])

U(id=112, level=6, area=ARC, src="Day 1 U1-U2 (collective), lab compute", kind="RUN", lab="bootcamp", mins=30,
  title="All-reduce ring 4 node di atas fabric",
  goal="Menjalankan all-reduce ring (reduce-scatter + all-gather) nyata melalui TCP antar host1-host4 di atas fabric BGP, dan memverifikasi hasil jumlahnya benar.",
  steps=["Pastikan fabric BGP unnumbered hidup (`make solve P=05`, tunggu ~25 detik).", "Jalankan `python3 validation/compute.py allreduce --mb 4`.", "Setiap rank berisi nilai rank+1; hasil benar bila semua elemen = 1+2+3+4 = 10 (correct=yes).", "busbw = 2(n-1)/n x ukuran / waktu; mirip metrik nccl-tests."],
  base="p05-bgp-unnumbered", wait=25, timeout=120,
  checks=[("local", CP + "allreduce --mb 4", r"allreduce ranks=4 .*busbw=([1-9]\d*) correct=yes", "all-reduce 4 rank selesai dengan hasil benar")],
  qa=[("Apa bedanya dengan NCCL?", "Ini ring all-reduce Python di CPU; NCCL memakai GPU, NVLink, dan RDMA. Aliran trafik dan rumus busbw sama sehingga fabric dapat diuji sebelum GPU tersedia.")])

U(id=113, level=6, area=ARC, src="Day 1 U2 (collective), performa", kind="RUN", lab="bootcamp", mins=30,
  title="Bottleneck satu link memperlambat seluruh all-reduce",
  goal="Membatasi satu host ke 30 Mbit dan melihat busbw seluruh job turun drastis (straggler).",
  steps=["Jalankan all-reduce sehat: `python3 validation/compute.py allreduce --mb 4` (ratusan Mbit).", "Jalankan dengan batas: `--rate 30` membatasi eth2 semua host ke 30 Mbit (tbf).", "Bandingkan busbw: job berjalan sebesar link paling lambat."],
  base="p05-bgp-unnumbered", wait=25, timeout=180,
  checks=[("local", "a=$(%sallreduce --mb 4 | sed 's/.*busbw=\\([0-9]*\\).*/\\1/'); b=$(%sallreduce --mb 4 --rate 30 | sed 's/.*busbw=\\([0-9]*\\).*/\\1/'); echo healthy=$a limited=$b; [ $a -gt $((b*5)) ] && echo DEGRADE_VISIBLE" % (CP, CP), r"DEGRADE_VISIBLE", "busbw sehat >= 5x busbw terbatas")],
  qa=[("Mengapa satu link lambat memengaruhi semua?", "Collective sinkron: setiap langkah menunggu rank paling lambat, sehingga seluruh job bergerak sebesar link terburuk.")])

U(id=114, level=6, area=ARC, src="Day 4 (BGP ECMP), UC1", kind="RUN", lab="bootcamp", mins=30,
  title="All-reduce selamat dari kegagalan uplink",
  goal="Mematikan satu uplink leaf1 dan memastikan all-reduce tetap selesai dengan hasil benar lewat jalur ECMP lain.",
  steps=["Fabric BGP unnumbered hidup (`make solve P=05`).", "Jalankan `python3 validation/compute.py allreduce --mb 4 --down leaf1:swp1` (swp1 dimatikan, menunggu 8 detik).", "BGP mencabut jalur swp1; trafik lewat swp2 dan hasil tetap benar."],
  base="p05-bgp-unnumbered", wait=25, timeout=180,
  checks=[("local", CP + "allreduce --mb 4 --down leaf1:swp1", r"allreduce ranks=4 .*correct=yes", "all-reduce selesai benar saat leaf1:swp1 mati")],
  qa=[("Mengapa job NCCL asli bisa tetap terputus?", "Convergence BGP/timer lebih lambat dari timeout NCCL; karena itu BFD dan timer cepat penting (UC-048).")])

U(id=115, level=6, area=ARC, src="Day 1 U1-U2 (NCCL)", kind="CALC", mins=20,
  title="algbw dan busbw all-reduce NCCL",
  goal="Menghitung bandwidth algoritma dan bus untuk all-reduce 8 GPU.",
  steps=["algbw = ukuran data / waktu. busbw = algbw x 2(n-1)/n untuk all-reduce.", "Contoh: n = 8 GPU, 1 GiB, selesai dalam 6 ms.", "Hitung busbw dalam GB/s (1 GiB = 1,073741824 GB)."],
  calc="round(1.073741824/0.006*2*7/8, 1)", expect=313.2, tol=0.1,
  solution="algbw = 1,0737 GB / 0,006 s = 178,96 GB/s; busbw = 178,96 x 14/8 = 313,2 GB/s. busbw dibandingkan dengan kecepatan link/NVLink untuk menilai efisiensi.",
  qa=[("Mengapa memakai busbw, bukan algbw?", "busbw tidak bergantung jumlah rank sehingga dapat dibandingkan langsung dengan bandwidth hardware.")])

U(id=116, level=6, area=ARC, src="Day 1 U1, Day 2 hands-on, performa", kind="DRILL", mins=30,
  title="Drill benchmark compute: nccl-tests, ib_write_bw, dcgmi",
  goal="Menghafal perintah validasi cluster GPU (tidak dijalankan: butuh GPU/NIC asli).",
  steps=["Tuliskan perintah menjalankan all-reduce 8 GPU.", "Tuliskan perintah mengukur bandwidth NIC.", "Tuliskan perintah diagnostik GPU."],
  drill=[("./build/all_reduce_perf -b 8 -e 8G -f 2 -g 8", "nccl-tests: ukuran 8 B sampai 8 GiB, faktor 2, 8 GPU; lihat kolom busbw."),
         ("mpirun -np 16 -H n1:8,n2:8 ./build/all_reduce_perf -b 1G -e 8G -f 2 -g 1", "Dua node, 16 rank (satu GPU per rank); hasil melewati fabric Ethernet/IB."),
         ("ib_write_bw -d mlx5_0 -a --report_gbits   # server; lalu dari client: ib_write_bw -d mlx5_0 <server>", "Mengukur bandwidth RDMA Write pada satu NIC; harus mendekati line rate."),
         ("dcgmi diag -r 3\nnvidia-smi topo -m", "Diagnostik GPU level 3 dan matriks topologi (NVLink/PCIe/NUMA)."),
         ("NCCL_DEBUG=INFO NCCL_IB_HCA=mlx5 NCCL_SOCKET_IFNAME=eth0 ./all_reduce_perf ...", "Variabel lingkungan untuk melihat transport yang dipakai NCCL dan memilih NIC.")],
  qa=[("Urutan validasi yang benar?", "Diagnostik GPU, benchmark NIC (ib_write_bw), lalu NCCL satu node, lalu multi-node; jangan memulai dari job training.")])
