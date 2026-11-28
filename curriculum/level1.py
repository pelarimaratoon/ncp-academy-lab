"""Level 1 - Pemula (001-020)."""
from curriculum.api import U, H

U(id=1, level=1, area="Arsitektur NCP", src="Day 1 U2 (NCP HGX Overview)", kind="TEORI", mins=20,
  title="Peta cluster NCP HGX: komponen dan jaringan",
  goal="Menyebut komponen referensi NCP HGX H100 dan fungsi tiap jaringannya, sebagai peta mental untuk semua use case berikutnya.",
  steps=["Gambar di kertas: compute node HGX, leaf, spine, storage, switch manajemen.",
         "Beri nama tiap jaringan: E-W compute, N-S tenant/in-band, high-speed storage, outer ring (data lake), out-of-band.",
         "Tulis teknologi dan fungsi masing-masing, lalu bandingkan dengan solusi."],
  solution="""E-W compute fabric : InfiniBand NDR (QM9790), 8 rail, fat tree non-blocking; 8 ConnectX-7 per HGX (1 per GPU)
N-S tenant access  : Ethernet (SN5600), BlueField-3 2x200GbE per HGX; juga membawa storage berperforma tinggi
High-speed storage : storage terkonvergensi dengan tenant access (atau fabric terpisah)
Outer ring storage : data lake / raw data, kebutuhan minimal
Out-of-band mgmt   : 1GbE, memantau dan mengelola semua perangkat DC
Skala referensi    : 2K-rail POD, 8 SU per POD, hingga 16.384 GPU (8 POD x 2K)""",
  qa=[("Mengapa compute fabric dan storage/in-band dipisah?", "Agar performa compute tidak terganggu trafik storage/tenant dan agar isolasi keamanan lebih mudah (arsitektur referensi menyebut storage dan in-band independen untuk performa maksimal)."),
      ("Apa peran BlueField-3 di setiap HGX?", "DPU untuk storage/in-band: mengoffload dan mempercepat storage, memungkinkan bare-metal-as-a-service zero-trust dan memisahkan infrastruktur dari beban kerja tenant.")])

U(id=2, level=1, area="Fondasi GPU", src="Day 1 U1 (Intro to GPU Computing)", kind="TEORI", mins=15,
  title="GPU vs CPU dan use case AI, HPC, grafis",
  goal="Menjelaskan mengapa AI/HPC dijalankan di GPU dan mengapa jaringan menjadi bagian dari performa komputasi.",
  steps=["Bandingkan CPU (sedikit core kompleks) dengan GPU (ribuan core sederhana) untuk operasi matriks.",
         "Sebutkan tiga kelompok use case: grafis, AI, HPC.",
         "Jelaskan mengapa satu node tidak cukup untuk model besar."],
  solution="""CPU: instruksi kompleks, sedikit core. GPU: instruksi sederhana, jumlah core jauh lebih banyak, memproses data secara paralel.
AI/HPC: beban terlalu besar untuk satu node -> disebar ke banyak node -> komunikasi antar-GPU (collective) menjadi bottleneck -> jaringan sangat menentukan.""",
  qa=[("Mengapa jaringan antar-node memengaruhi waktu training?", "Setiap iterasi GPU saling bertukar gradien (all-reduce). Jika jaringan lambat atau tersendat, GPU menunggu dan utilisasinya turun.")])

U(id=3, level=1, area="Cumulus / NVUE", src="Day 3 U3 (NVUE)", kind="RUN", lab="bootcamp", mins=15,
  title="Orientasi lab: siklus nv set, diff, apply",
  goal="Menjalankan siklus dasar NVUE: ubah konfigurasi pending, lihat diff, apply, lihat hasilnya di Linux.",
  steps=["`make shell N=leaf1`.", "Ketik `nv set system hostname leaf1` dan `nv set interface swp1-2`.", "`nv config diff`, lalu `nv config apply`.",
         "`ip -br link` (swp1-2 UP) dan `nv config history`."],
  solution="nv set system hostname leaf1\nnv set interface swp1-2\nnv config diff\nnv config apply",
  pre=[("leaf1", "nv set system hostname leaf1; nv set interface swp1-2; nv config apply")],
  checks=[("leaf1", "ip -br link show swp1", "UP", "swp1 naik setelah apply"), ("leaf1", "ip -br link show swp5", "DOWN", "swp5 yang tidak dikonfigurasi tetap down"),
          ("leaf1", "nv config history", "apply-id", "riwayat revisi tercatat")],
  qa=[("Apa bedanya nv set dan nv config apply?", "`nv set` hanya mengubah konfigurasi pending; `apply` mengaktifkannya ke sistem.")])

U(id=4, level=1, area="Cumulus / NVUE", src="Day 3 U4 (Interface), Day 3 U2 (LLDP)", kind="RUN", lab="bootcamp", mins=15,
  title="Port admin up/down dan tetangga LLDP",
  goal="Mengaktifkan port, melihat tetangga LLDP, dan mematikan port secara administratif.",
  steps=["Mulai dari kondisi praktik 01 (`make solve P=01`).", "`lldpctl | head -30` di leaf1: cari SysName spine3 dan spine4.",
         "`nv set interface swp5 link state down; nv config apply`, lalu `ip -br link show swp5`."],
  base="p01-first-steps", wait=5,
  checks=[("leaf1", "lldpctl", r"SysName:\s+spine3", "LLDP melihat spine3 di leaf1"),
          ("leaf1", "nv set interface swp5 link state down; nv config apply >/dev/null; ip -br link show swp5", "DOWN", "swp5 admin down")],
  qa=[("Mengapa LLDP berguna sebelum konfigurasi L3?", "Memverifikasi kabel fisik sesuai rencana (siapa tetangga di port mana) sebelum menyalahkan protokol.")])

U(id=5, level=1, area="Cumulus / NVUE", src="Day 3 U4 (Interface Configuration)", kind="RUN", lab="bootcamp", mins=15,
  title="Alamat IP, loopback, dan ping",
  goal="Memberi alamat pada loopback dan link routed, lalu menguji dengan ping.",
  steps=["`make solve P=02`.", "Di leaf1: `ip -br addr` (lo 172.16.100.1/32, swp1 172.16.13.1/24).", "`ping -c2 172.16.13.3` ke spine3."],
  base="p02-basic-switch",
  checks=[("leaf1", "ip -br addr show lo", r"172\.16\.100\.1/32", "loopback terkonfigurasi"), ("leaf1", "ping -c 2 -W 2 172.16.13.3", r" 0% packet loss", "leaf1 mencapai spine3")],
  qa=[("Mengapa loopback memakai /32?", "Satu alamat host stabil untuk router-id dan sumber VTEP yang tidak bergantung pada status satu link.")])

U(id=6, level=1, area="Cumulus / NVUE", src="Day 3 U4 (link mtu)", kind="RUN", lab="bootcamp", mins=15,
  title="MTU dan ping jumbo dengan DF",
  goal="Membuktikan batas MTU dengan ping tanpa fragmentasi.",
  steps=["`make solve P=02` (swp1 bermtu 9000).", "`ping -M do -s 8972 172.16.13.3` berhasil.", "`ping -M do -s 8973 172.16.13.3` gagal (message too long)."],
  base="p02-basic-switch",
  checks=[("leaf1", "ping -c 1 -W 2 -M do -s 8972 172.16.13.3", r"1 received", "8972+28=9000 byte lolos"),
          ("leaf1", "ping -c 1 -W 2 -M do -s 8973 172.16.13.3", r"!1 received", "8973 melewati MTU 9000 dan ditolak")],
  qa=[("Dari mana angka 28?", "Header IP 20 byte + ICMP 8 byte; payload ping + 28 = ukuran paket IP.")])

U(id=7, level=1, area="Cumulus / NVUE", src="Day 3 U3 (nv config diff/history)", kind="RUN", lab="bootcamp", mins=10,
  title="nv config diff, detach, dan history",
  goal="Membaca diff pending dan membatalkannya tanpa mengubah sistem.",
  steps=["`nv set interface swp3 ip address 10.3.3.1/24`.", "`nv config diff` (tampil `- set:`).", "`nv config detach` lalu `nv config diff` (kosong)."],
  checks=[("leaf1", "nv set interface swp3 ip address 10.3.3.1/24; nv config diff", r"10\.3\.3\.1/24", "diff menampilkan perubahan pending"),
          ("leaf1", "nv config detach; nv config diff", r"!10\.3\.3\.1", "detach membuang perubahan pending")],
  qa=[("Apa yang terjadi pada sistem setelah nv config detach?", "Tidak ada: detach hanya membuang konfigurasi pending yang belum di-apply.")])

U(id=8, level=1, area="Cumulus / NVUE", src="Day 4 lab guide Practice 1 (patch/replace)", kind="RUN", lab="bootcamp", mins=15,
  title="nv config patch dan replace dengan YAML",
  goal="Mengubah konfigurasi dari berkas YAML, cara umum untuk otomasi.",
  steps=["Buat `patch.yaml`: `- set: {interface: {swp3-4: {type: swp}}}`.", "`nv config patch patch.yaml` lalu `nv config diff`.", "Perhatikan kunci rentang `swp3-4`."],
  solution="echo '- set: {interface: {swp3-4: {type: swp}}}' > patch.yaml\nnv config patch patch.yaml\nnv config diff",
  checks=[("leaf1", "echo '- set: {interface: {swp3-4: {type: swp}}}' > /tmp/p.yaml; nv config patch /tmp/p.yaml; nv config diff; nv config detach", r"swp3-4", "patch YAML menghasilkan diff rentang swp3-4")],
  qa=[("Mengapa YAML cocok untuk otomasi?", "Konfigurasi menjadi data yang bisa dibangkitkan template dan disimpan di Git, lalu diterapkan idempoten.")])

U(id=9, level=1, area="Cumulus / NVUE", src="Day 4 lab guide Practice 1", kind="RUN", lab="bootcamp", mins=10,
  title="Kondisi pabrik: nv config apply empty",
  goal="Mengembalikan switch ke konfigurasi kosong sebelum memulai lab baru.",
  steps=["Aktifkan swp1: `nv set interface swp1; nv config apply`.", "`nvl reset` (setara `nv config apply empty`).", "Pastikan swp1 kembali DOWN."],
  checks=[("leaf1", "nv set interface swp1; nv config apply >/dev/null; nvl reset >/dev/null; ip -br link show swp1", "DOWN", "setelah reset swp1 kembali admin-down")],
  qa=[("Mengapa penting mulai dari konfigurasi kosong?", "Sisa konfigurasi lama sering menjadi sumber hasil lab yang tidak bisa direproduksi.")])

U(id=10, level=1, area="Routing", src="Day 4 U10 (FRR Protocol Stack)", kind="RUN", lab="bootcamp", mins=15,
  title="Membaca rute: tabel FRR vs kernel",
  goal="Memahami bahwa FRR menghitung rute dan memasukkannya ke kernel Linux.",
  steps=["`make solve P=05`.", "Di leaf1: `vtysh -c 'show ip route 172.16.28.0/24'` (Known via bgp).", "`ip route show 172.16.28.0/24` (rute yang sama di kernel, next hop IPv6 link-local)."],
  base="p05-bgp-unnumbered", wait=15,
  checks=[("leaf1", "vtysh -c 'show ip route 172.16.28.0/24'", r'Known via "bgp"', "FRR mengenal rute BGP"), ("leaf1", "ip route show 172.16.28.0/24", r"inet6 fe80", "kernel memakai next hop IPv6 link-local")],
  qa=[("Siapa yang mengisi tabel rute kernel?", "zebra (bagian FRR) memasang rute terbaik dari protokol ke kernel lewat netlink.")])

U(id=11, level=1, area="InfiniBand", src="Day 2 U2 (ibstat), hands-on P1", kind="RUN", lab="ib", mins=10,
  title="InfiniBand: identitas HCA dengan ibstat",
  goal="Membaca status port HCA: state, LID, SM LID, GUID.",
  steps=["`make ib-up`, `make ib-shell`.", "`ibstat`: perhatikan State, Physical state, Base lid, SM lid."],
  checks=[("ib:", "ibstat", r"State: Active", "port Active"), ("ib:", "ibstat", r"Base lid: 5", "LID 5 dari SM"), ("ib:", "ibstat", r"SM lid: 1", "SM berada di LID 1 (ufm01)")],
  qa=[("Siapa yang memberi LID?", "Subnet Manager saat inisialisasi fabric; GUID tetap dari pabrik.")])

U(id=12, level=1, area="InfiniBand", src="Day 2 hands-on P1-P2", kind="RUN", lab="ib", mins=10,
  title="InfiniBand: inventaris dengan ibhosts dan ibswitches",
  goal="Mendaftar semua HCA dan switch dalam subnet.",
  steps=["`ibhosts`, `ibswitches`.", "Hitung jumlahnya (17 HCA termasuk ufm01, 6 switch)."],
  checks=[("ib:", "ibhosts | wc -l", r"\b17\b", "17 channel adapter"), ("ib:", "ibswitches | wc -l", r"\b6\b", "6 switch (4 leaf, 2 spine)")],
  qa=[("Mengapa ada 4 HCA per server?", "Rail-optimized: tiap GPU/HCA terhubung ke leaf rail yang berbeda.")])

U(id=13, level=1, area="InfiniBand", src="Day 2 U2 (GUID, LID, GID)", kind="RUN", lab="ib", mins=10,
  title="GUID, LID, dan GID: tiga alamat InfiniBand",
  goal="Membedakan alamat L2 (LID 16-bit), identitas pabrik (GUID 64-bit), dan alamat L3 (GID 128-bit).",
  steps=["`ibstat`: catat Node GUID dan Base lid.", "GID default = subnet prefix (fe80::) + Port GUID."],
  checks=[("ib:", "ibstat", r"Node GUID: 0x[0-9a-f]{16}", "Node GUID 64-bit"), ("ib:", "ibstat", r"Port GUID: 0x[0-9a-f]{16}", "Port GUID 64-bit")],
  qa=[("GID default terbentuk dari apa?", "Subnet prefix 64-bit (default fe80::) digabung Port GUID 64-bit; berbentuk seperti alamat IPv6."),
      ("Siapa yang mengubah LID dan siapa GUID?", "LID ditetapkan SM dan dapat berubah; GUID dibakar vendor dan persisten.")])

U(id=14, level=1, area="Storage", src="Day 1 U3 (Storage for AI)", kind="TEORI", mins=20,
  title="Storage AI: NFS, parallel file system, object",
  goal="Memilih jenis storage yang tepat berdasarkan pola akses training.",
  steps=["Catat pola akses: data dibaca berulang dan acak; checkpoint ditulis berkala.", "Bandingkan NFS, parallel/distributed FS, dan object storage."],
  solution="""NFS             : paling umum, sederhana, POSIX, fitur enterprise (snapshot, replikasi); performa cukup baik.
Parallel/dist FS: data disebar ke banyak controller, klien khusus, mendukung InfiniBand; terbaik untuk I/O besar/paralel.
Object          : skala TB ke PB mudah, akses REST (S3), tanpa direktori; cocok untuk data lake/arsip.
Storage internal HGX (sekitar 30 TB NVMe) = cache performa, BUKAN penyimpanan jangka panjang.""",
  qa=[("Mengapa read/re-read lebih penting daripada write untuk training?", "Dataset dibaca berulang tiap epoch dengan urutan acak; write (checkpoint) makin penting untuk model besar."),
      ("Kapan metadata menjadi puncak beban?", "Saat aplikasi dimulai dan data pertama dibaca.")])

U(id=15, level=1, area="Storage", src="Day 1 U3 (training workflow)", kind="CALC", mins=10,
  title="Ukuran checkpoint dan waktu tulis",
  goal="Memperkirakan ukuran checkpoint model 70 miliar parameter dan waktu menulisnya ke storage 20 GB/s.",
  steps=["Asumsi umum: bobot bf16 2 B + master weights fp32 4 B + optimizer Adam (m, v fp32) 8 B = 14 B per parameter.", "Ukuran = parameter x 14 byte; waktu = ukuran / throughput."],
  calc="70e9*14/1e9", expect=980, tol=0.01, solution="ukuran = 70e9 x 14 B = 980 GB; waktu pada 20 GB/s = 980/20 = 49 detik",
  qa=[("Mengapa checkpoint sering ditulis oleh rank 0 atau dibagi per rank?", "Menulis dari satu rank membebani satu jalur; membagi per rank memanfaatkan bandwidth storage paralel.")])

U(id=16, level=1, area="MIG", src="Day 1 U4 (MIG)", kind="CALC", mins=5,
  title="MIG: jumlah GPU instance maksimum per sistem",
  goal="Menghitung batas GPU instance pada sistem 8 GPU.",
  steps=["MIG mendukung hingga 7 GPU instance per GPU.", "8 GPU x 7 instance."],
  calc="8*7", expect=56, solution="8 x 7 = 56 GPU instance (sesuai materi: hingga 56 GI pada DGX A100/H100)",
  qa=[("Apa isolasi yang diberikan MIG?", "Setiap GI punya alokasi compute dan memori sendiri sehingga job berbeda tidak saling mengganggu.")])

U(id=17, level=1, area="BCM", src="Day 5 U1 (BCM Overview)", kind="TEORI", mins=15,
  title="Base Command Manager: head node, CMDaemon, image",
  goal="Menjelaskan peran BCM dalam menyediakan dan mengelola cluster.",
  steps=["Gambar head node, compute node, CMDaemon, database, cmsh, Base View.", "Jelaskan alur provisioning node dari software image."],
  solution="""Head node    : menjalankan CMDaemon utama dan database cluster (nama node, IP, MAC); LDAP pusat.
Compute node : menjalankan CMDaemon ringan; berkomunikasi terenkripsi SSL dengan head node.
Alat admin   : Base View (GUI) dan cmsh (shell manajemen).
Software image: direktori berisi filesystem Linux lengkap = cetak biru isi node; node disinkronkan dengan image saat reboot.
Kategori node: sekelompok node berbagi konfigurasi yang sama.""",
  qa=[("Apa keuntungan software image + kategori?", "Perubahan sekali di image/kategori merambat ke banyak node dan mencegah server drift.")])

U(id=18, level=1, area="Kubernetes", src="Day 5 U5.2 (Kubernetes Overview)", kind="TEORI", mins=15,
  title="Kubernetes: node, pod, namespace, job",
  goal="Mengenal objek dasar Kubernetes dan komponen control plane.",
  steps=["Sebut komponen: kube-apiserver, etcd, scheduler, controller-manager, kubelet, kube-proxy.", "Bedakan Pod, Job, Deployment, DaemonSet, Namespace, Service."],
  solution="""Pod       : satu atau lebih container dengan jaringan/penyimpanan bersama.
Job       : menjalankan pod sampai selesai (cocok untuk training batch).
Deployment: menjaga jumlah replika pod tetap berjalan.
DaemonSet : satu replika pod di setiap node (mis. agen monitoring, driver).
Namespace : lingkungan terisolasi untuk multi-tenant, dapat diberi resource quota.
Service   : jaringan (ClusterIP, NodePort, LoadBalancer).""",
  qa=[("Siapa yang memilih node untuk sebuah pod?", "kube-scheduler, berdasarkan kebutuhan resource (mis. 1 GPU) dan node yang memenuhi syarat.")])

U(id=19, level=1, area="Control plane", src="Day 1 outline (K8s vs Slurm), Day 5", kind="TEORI", mins=10,
  title="Slurm vs Kubernetes untuk beban kerja AI",
  goal="Memilih workload manager yang sesuai.",
  steps=["Daftar karakter beban: batch multi-node bergantian, layanan inferensi, MLOps."],
  solution="Slurm: antrean job batch HPC/training multi-node, penjadwalan berbasis alokasi.\nKubernetes: layanan/MLOps, inferensi, container-native; GPU Operator dan Network Operator.\nBCM dapat menyiapkan dan mengelola keduanya.",
  qa=[("Bisakah satu cluster menjalankan keduanya?", "Bisa, dengan pembagian node atau kebijakan; BCM mendukung konfigurasi Slurm dan Kubernetes (serta auto scaler antar keduanya).")])

U(id=20, level=1, area="Keamanan", src="Day 1 U2 (zero trust), Day 2 U5", kind="TEORI", mins=15,
  title="Prinsip keamanan: zero trust dan isolasi control plane",
  goal="Menyebut prinsip keamanan arsitektur referensi dan mekanisme isolasinya.",
  steps=["Daftar tantangan: multi-tenant, permukaan serangan membesar.", "Pasangkan dengan mekanisme: BF3, partisi IB, VNI, namespace."],
  solution="""Zero trust        : infrastruktur diisolasi dari beban kerja tenant (BlueField-3, bare-metal-as-a-service).
Control plane      : terpisah dari compute.
Isolasi jaringan   : InfiniBand lewat PKEY (dan M_Key), Ethernet lewat VLAN/VNI/VRF.
Isolasi orkestrasi : namespace Kubernetes dengan quota; RBAC dan audit di BCM.""",
  qa=[("Apa beda PKEY dan M_Key?", "PKEY memisahkan partisi trafik data; M_Key melindungi akses manajemen ke port/node InfiniBand.")])
