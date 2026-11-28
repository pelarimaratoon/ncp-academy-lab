"""Level 4 - Lanjut (071-090)."""
import os

from curriculum.api import U, H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = "clab-ncp-bootcamp-"
U1 = "clab-ncp-uc1-"
UC = "python3 %s/validation/usecases.py " % ROOT

U(id=71, level=4, area="InfiniBand", src="Day 2 U4 (UFM)", kind="TEORI", mins=25,
  title="UFM: arsitektur, fitur, dan HA",
  goal="Menjelaskan apa yang dikelola UFM dan bagaimana ketersediaan tingginya.",
  steps=["Gambar: UFM server, SM, SHARP aggregation manager, REST API, GUI, fabric.", "Sebutkan fitur utama dan bentuk deployment."],
  solution="""Fungsi : mengelola Subnet Manager dan layanan SHARP; discovery otomatis, manajemen perangkat terpusat, provisioning, upgrade software/FW.
Fitur  : validasi fabric dan cluster, telemetri jaringan, monitor trafik/performa/kesehatan, laporan, REST API lengkap, GUI web.
Bentuk : software atau appliance (1U, MLNX-OS); mode manajemen penuh atau monitoring saja.
HA     : minimal dua instance (pasangan appliance) dengan heartbeat/sinkronisasi (VIP, DRBD): satu aktif, satu standby.""",
  qa=[("Mengapa SM sebaiknya dikelola UFM, bukan OpenSM mandiri?", "UFM menambah GUI, telemetri, event, topology compare, dan HA terintegrasi; OpenSM mandiri hanya menyediakan fungsi SM."),
      ("Apa itu SHARP?", "In-network aggregation: switch ikut menghitung reduksi sehingga mempercepat collective; dikelola Aggregation Manager.")])

U(id=72, level=4, area="InfiniBand", src="Day 2 U4 (UFM dashboard)", kind="TEORI", mins=25,
  title="UFM: traffic map, kesehatan, dan topology compare",
  goal="Membaca dashboard UFM untuk menemukan perangkat bermasalah dan perubahan topologi.",
  steps=["Pelajari tier traffic map dan arti bar BW vs CBW.", "Jelaskan master topology snapshot dan laporan banding."],
  solution="""Tier 1: trafik yang diinjeksi semua adapter.   Tier 2: edge switch -> core (leaf -> spine).
Tier 3: core -> edge switch (spine -> leaf).    Tier 4: edge switch -> adapter.
Bar hijau = bandwidth (%), merah = congested bandwidth (CBW, %); tampil min/rata-rata/maks.
Topology Compare: snapshot master disimpan sebagai referensi (mis. /opt/ufm/files/periodicTopo/master.topo); laporan harian dan custom membandingkan keadaan baru.
Health: system health logs, SM fabric logs, filter event menurut severity/waktu/kata; threshold dan TTL event dapat diatur.""",
  qa=[("Tier mana yang menunjukkan masalah hot spot di spine?", "Tier 2 dan 3 (leaf ke spine dan sebaliknya); CBW merah tinggi berarti kongesti di sana.")])

U(id=73, level=4, area="Keamanan", src="Day 2 U5 (Partitions/PKEY)", kind="CALC", mins=15,
  title="PKEY: bit keanggotaan full dan limited",
  goal="Mengekstrak nomor partisi dan keanggotaan dari nilai PKEY 16-bit.",
  steps=["Bit tertinggi (MSB) PKEY: 1 = full member, 0 = limited member.", "Nomor partisi = 15 bit rendah.", "PKEY 0x8001: full member partisi 0x0001."],
  calc="0x8001 & 0x7FFF", expect=1,
  solution="""Aturan komunikasi: full<->full ya; full<->limited ya; limited<->limited TIDAK.
Contoh: 0xFFFF = default partition (0x7FFF) full; 0x7FFF = limited.
Pemakaian limited: storage target (initiator tidak bicara antar-initiator), jaringan manajemen IPoIB.""",
  qa=[("SM harus full atau limited?", "Full; anggota lain limited agar hanya bisa bicara ke SM/target, bukan antar-anggota."), ("Siapa yang menegakkan PKEY?", "Penerima di link layer (HCA); SM mengisi tabel PKEY port.")])

U(id=74, level=4, area="Keamanan", src="Day 2 U5 (partitions.conf)", kind="RUN", lab="ib", fresh=True, mins=25,
  title="Mengonfigurasi partisi tenant di OpenSM",
  goal="Menulis partitions.conf untuk dua tenant dan memuatnya ke SM (penegakan PKEY tidak disimulasikan).",
  steps=["Edit `/etc/opensm/partitions.conf` di kontainer simulator.", "Format: `<nama>=<pkey>, ipoib : <portguid>=full, ...;`.", "`pkill -HUP opensm`; pastikan SM tetap MASTER."],
  solution="""Default=0x7fff, ipoib : ALL=full;
tenant_a=0x0002, ipoib : 0x0000000000100002=full, 0x000000000010000a=full;
tenant_b=0x0003, ipoib : 0x0000000000100004=full, 0x000000000010000c=full;""",
  pre=[("ibsim", "printf 'tenant_a=0x0002, ipoib : 0x0000000000100002=full, 0x000000000010000a=full;\\ntenant_b=0x0003, ipoib : 0x0000000000100004=full, 0x000000000010000c=full;\\n' >> /etc/opensm/partitions.conf; pkill -HUP opensm; sleep 6")],
  checks=[("ibsim", "grep -c tenant_ /etc/opensm/partitions.conf", r"^2$", "dua partisi tenant tertulis"), ("ib:", "sminfo", r"SMINFO_MASTER", "SM tetap master setelah reload")],
  qa=[("Apa isi ipoib pada definisi partisi?", "Flag yang membuat SM membuat multicast group IPoIB untuk partisi itu."), ("Mengapa tidak bisa diuji di simulator?", "ibsim tidak menegakkan PKEY pada data path dan SA menolak kueri PKey tabel dari requester tak tepercaya.")])

U(id=75, level=4, area="Desain", src="Day 1 U2 (16.384 GPU)", kind="CALC", mins=10,
  title="Skala referensi: 8 POD x 2K rail",
  goal="Menghitung total GPU pada desain scale-out referensi.",
  steps=["Satu POD 2K rail = 2048 GPU; skala = 8 POD."],
  calc="8*2048", expect=16384, solution="8 x 2048 = 16.384 GPU (sesuai materi: hingga 16k GPU)",
  qa=[("Apa itu SU?", "Scalable Unit: blok server dan leaf yang diulang; satu POD terdiri 8 SU.")])

U(id=76, level=4, area="AI fabric", src="Day 4 U12 (BFD), UC1", kind="RUN", lab="uc1", mins=25,
  title="Failover uplink terukur dengan BFD",
  goal="Memutus uplink aktif saat trafik berjalan dan mengukur outage.",
  steps=["`python3 validation/usecases.py uc1-failover`.", "Hasil: outage dalam ratusan ms."],
  timeout=90,
  checks=[("local", UC + "uc1-failover", r"outage ~(\d{1,3}|1\d{3}) ms", "outage <= 2 detik (BFD)")],
  qa=[("Bagaimana memperpendek lagi?", "Timer BFD lebih agresif (mis. 100 ms x 3) dan ECMP lokal cepat (prefix-independent convergence).")])

U(id=77, level=4, area="AI fabric", src="UC1", kind="RUN", lab="uc1", mins=25,
  title="Kegagalan satu spine dan blast radius",
  goal="Mematikan seluruh port spine1 dan memastikan semua rail tetap terhubung lewat spine2.",
  steps=["Di spine1: `ip link set swp1..4 down`.", "Ping lintas-rail tetap berhasil.", "Leaf1 kini memiliki satu next hop."],
  pre=[("uc1:spine1", "for p in swp1 swp2 swp3 swp4; do ip link set $p down; done")], wait=8,
  checks=[("uc1:gpu1", "ping -c 3 -W 2 -I 10.1.1.1 10.2.2.1", r" 0% packet loss", "lintas-rail tetap hidup"), ("uc1:leaf1", "ip route show 10.2.2.0/31", r"!swp9", "next hop via spine1 (swp9) hilang dari tabel kernel")],
  post=[("uc1:spine1", "for p in swp1 swp2 swp3 swp4; do ip link set $p up; done")],
  qa=[("Berapa kapasitas lintas-rail tersisa?", "Setengah (satu dari dua spine); karena itu desain menjaga oversubscription 1:1 saat sehat dan memantau headroom.")])

U(id=78, level=4, area="AI fabric", src="UC1", kind="RUN", lab="uc1", mins=25,
  title="Kegagalan satu leaf rail: blast radius per rail",
  goal="Mematikan seluruh port server pada leaf2 dan melihat hanya rail 2 yang terdampak.",
  steps=["Di leaf2: matikan swp1-4 (port server).", "Rail 1 tetap berjalan; NIC rail 2 tidak terjangkau."],
  pre=[("uc1:leaf2", "for p in swp1 swp2 swp3 swp4; do ip link set $p down; done")], wait=5,
  checks=[("uc1:gpu1", "ping -c 3 -W 2 -I 10.1.1.1 10.1.2.1", r" 0% packet loss", "rail 1 tidak terpengaruh"), ("uc1:gpu1", "ping -c 3 -W 1 -I 10.1.1.1 10.2.2.1", r" 100% packet loss", "NIC rail 2 gpu2 tidak terjangkau")],
  post=[("uc1:leaf2", "for p in swp1 swp2 swp3 swp4; do ip link set $p up; done")],
  qa=[("Keuntungan rail-optimized terhadap kegagalan?", "Kegagalan satu leaf hanya menurunkan 1/8 bandwidth tiap server (satu rail), bukan memutus server.")])

U(id=79, level=4, area="AI fabric", src="Day 5 Performance (MTU)", kind="RUN", lab="uc1", mins=20,
  title="Jumbo frame 9000 end-to-end di rail fabric",
  goal="Membuktikan MTU 9000 konsisten dari server melewati leaf dan spine.",
  steps=["`ip route flush cache` (buang PMTU yang tercache dari uji sebelumnya).", "`ping -M do -s 8972 -I 10.1.1.1 10.2.2.1`.", "`-s 8973` gagal di sumber (melebihi MTU 9000)."],
  checks=[("uc1:gpu1", "ip route flush cache; ping -c 2 -W 2 -M do -s 8972 -I 10.1.1.1 10.2.2.1", r" 0% packet loss", "9000 byte lolos lintas-rail"), ("uc1:gpu1", "ping -c 1 -W 2 -M do -s 8973 -I 10.1.1.1 10.2.2.1", r"message too long|100% packet loss", "9001 byte ditolak")],
  qa=[("Apa itu PMTU cache?", "Kernel menyimpan MTU jalur hasil ICMP 'fragmentation needed' beberapa menit; setelah MTU diperbaiki, `ip route flush cache` memastikan nilai lama tidak tersisa."),
      ("Mengapa MTU harus konsisten end-to-end?", "Satu hop dengan MTU kecil menjatuhkan paket DF atau memaksa PMTUD dan fragmentasi yang merusak performa RDMA/TCP.")])

U(id=80, level=4, area="Multi-tenant", src="UC2", kind="RUN", lab="bootcamp", mins=25,
  title="Kebocoran tenant akibat salah konfigurasi port",
  goal="Menunjukkan bahwa satu port salah VLAN menembus isolasi tenant.",
  steps=["Mulai dari UC2 (`make uc UC=2 A=up`).", "Di leaf2 pindahkan swp9 (tenant B) ke VLAN 100 (tenant A).", "host1 kini dapat mencapai host4."],
  base="uc2-tenancy", wait=20,
  checks=[("local", "docker exec %sleaf2 sh -c 'nv set interface swp9 bridge domain br_default access 100; nv config apply >/dev/null'; sleep 4; docker exec %shost1 ping -c 3 -W 2 192.168.1.14" % (B, B), r" 0% packet loss", "isolasi tenant bocor")],
  qa=[("Bagaimana mencegahnya?", "Sumber kebenaran tunggal (IaC), validasi otomatis pasca-perubahan, dan audit konfigurasi port vs inventori tenant.")])

U(id=81, level=4, area="EVPN", src="Day 4 U15", kind="RUN", lab="bootcamp", mins=20,
  title="EVPN ARP/ND suppression",
  goal="Mengurangi flooding ARP di overlay dengan suppression pada VTEP.",
  steps=["`make solve P=06` lalu `nv set nve vxlan arp-nd-suppress on` di kedua leaf.", "`bridge -d link show dev vxlan10`: neigh_suppress on."],
  base="p06-vxlan-evpn", setup={"leaf1": ["nv set nve vxlan arp-nd-suppress on"], "leaf2": ["nv set nve vxlan arp-nd-suppress on"]}, wait=20,
  checks=[("leaf1", "bridge -d link show dev vxlan10", r"neigh_suppress on", "neigh_suppress aktif pada vxlan10"), ("host1", "ping -c 2 -W 2 172.16.10.28", r" 0% packet loss", "konektivitas tetap normal")],
  qa=[("Bagaimana suppression bekerja?", "VTEP menjawab ARP dari tabel neighbor hasil EVPN Type-2 sehingga request tidak dibanjirkan ke seluruh VTEP.")])

U(id=82, level=4, area="EVPN", src="Day 4 U16-U17", kind="RUNVRF", lab="bootcamp", mins=40,
  title="Symmetric routing: VRF dan L3 VNI",
  goal="Routing antar-subnet terdistribusi dengan anycast gateway dan VNI transit per tenant.",
  steps=["`make solve P=07` (butuh kernel dengan VRF).", "host1 -> host4 lewat dua gateway VRR.", "`show evpn vni`: VNI 4001 tipe L3."],
  base="p07-symmetric-routing", wait=30, hosts={"host4": "ping -c 1 -W 2 172.16.20.254 >/dev/null 2>&1; true", "host1": "ping -c 1 -W 2 172.16.10.254 >/dev/null 2>&1; true"},
  checks=[("leaf1", "vtysh -c 'show evpn vni'", r"4001\s+L3", "L3 VNI 4001"), ("host1", "ping -c 2 -W 2 172.16.20.29", r" 0% packet loss", "routing simetris host1 -> host4")],
  qa=[("Apa beda simetris dan asimetris?", "Simetris: ingress dan egress sama-sama routing lewat L3 VNI sehingga leaf tak perlu semua subnet; asimetris: hanya ingress yang routing.")])

U(id=83, level=4, area="EVPN", src="Day 4 U16", kind="RUNVRF", lab="bootcamp", mins=40,
  title="Route Type-5 dan advertise prefix tenant",
  goal="Mengiklankan prefix tenant (bukan hanya host /32) lewat EVPN Type-5.",
  steps=["Mulai dari P07; tambahkan `redistribute connected` pada VRF NVIDIA.", "`show bgp l2vpn evpn route type prefix`."],
  base="p07-symmetric-routing", wait=30,
  setup={"leaf1": ["nv set vrf NVIDIA router bgp address-family ipv4-unicast redistribute connected enable on"], "leaf2": ["nv set vrf NVIDIA router bgp address-family ipv4-unicast redistribute connected enable on"]},
  checks=[("leaf1", "vtysh -c 'show bgp l2vpn evpn route type prefix'", r"\[5\]", "route Type-5 tampil")],
  qa=[("Kapan Type-5 diperlukan?", "Untuk subnet di balik router/VRF atau default route eksternal, yang tidak dipelajari lewat MAC/IP Type-2.")])

U(id=84, level=4, area="BCM", src="Day 5 U2 (Roles, overlay)", kind="CALC", mins=15,
  title="BCM: prioritas role node vs kategori vs overlay",
  goal="Menentukan role mana yang berlaku bila ada role dari kategori (250), overlay (500 default), dan node (750).",
  steps=["Role di level kategori prioritas tetap 250; level node tetap 750.", "Overlay memakai 0-1000 kecuali 250 dan 750; default 500.", "Prioritas tertinggi menang."],
  calc="max(250, 500, 750)", expect=750, solution="Role yang ditetapkan langsung pada node (750) mengalahkan overlay default (500) dan role kategori (250).",
  qa=[("Bolehkah overlay berprioritas 750?", "Tidak: 250 dan 750 dilarang untuk overlay agar tidak ambigu dengan role kategori dan node.")])

U(id=85, level=4, area="BCM", src="Day 5 U3 (Monitoring)", kind="DRILL", mins=25,
  title="Drill: monitoring BCM, trigger, dan action",
  goal="Memahami rantai data producer -> measurable -> trigger -> action (tidak dijalankan: tidak ada BCM).",
  steps=["Susun contoh: suhu CPU >= 100 C memicu power off node."],
  drill=[("# komponen", "Data producer (sampling), measurable (metric, health check PASS/FAIL/UNKNOWN, enumeration), consolidator (rata-rata hari/jam/minggu), trigger (ekspresi true/false), action (skrip)."),
         ("# severity", "0 debug/info, 10 notice, 20 warning, 30 error, 40 alert; trigger juga dipantau untuk flapping."),
         ("# action contoh", "PowerOn, PowerOff, PowerReset, Drain, Undrain, Reboot, Shutdown, ImageUpdate, Event, killprocess, remount, testaction, email ke admin."),
         ("[bcm-head1]% monitoring setup use ldap\n[bcm-head1->monitoring->setup[ldap]]% set disabled yes\n[...]% commit", "Menonaktifkan health check ldap lewat cmsh.")],
  qa=[("Apa itu flapping?", "Measurable naik-turun melewati ambang berulang dalam waktu singkat; BCM memicu flapping alert.")])

U(id=86, level=4, area="BCM", src="Day 5 U4 (User management)", kind="DRILL", mins=25,
  title="Drill: user LDAP internal dan eksternal",
  goal="Mengelola pengguna di BCM dan memahami integrasi LDAP eksternal (tidak dijalankan).",
  steps=["Tulis perintah membuat dan menghapus user di cmsh.", "Daftar syarat integrasi LDAP eksternal."],
  drill=[("[root@bcm10 ~]# cmsh\n[bcm10]% user\n[bcm10->user]% add testuser\n[bcm10->user*[testuser*]]% commit", "Membuat user; password wajib agar bisa login."),
         ("[bcm10->user]% remove -d testuser; commit", "Menghapus user (opsi -d)."),
         ("# LDAP eksternal", "Port 636 di ShoreWall head node harus terbuka; head node dan node eksternal harus saling resolve; health check ldap diubah (user permanen) atau dimatikan; klien LDAP langsung ke server eksternal untuk cluster kecil, replikasi (provider -> consumer) untuk cluster besar; port 389/689 terbuka.")],
  qa=[("Mengapa replikasi LDAP untuk cluster besar?", "Mengurangi trafik ke server eksternal dan menjaga login tetap jalan saat server eksternal sulit dijangkau.")])

U(id=87, level=4, area="Kubernetes", src="Day 5 U5.2 (namespace quota, GPU)", kind="RUN", lab="bootcamp", mins=25,
  title="Manifest Kubernetes: Pod 1 GPU dan quota namespace",
  goal="Menulis Pod yang meminta 1 GPU dan ResourceQuota namespace, divalidasi kerangkanya otomatis.",
  steps=["Pod: image CUDA, perintah nvidia-smi, `resources.limits.nvidia.com/gpu: 1`.", "Namespace tenant-a dengan ResourceQuota `requests.nvidia.com/gpu: \"4\"`."],
  solution="""apiVersion: v1
kind: Namespace
metadata: {name: tenant-a}
---
apiVersion: v1
kind: ResourceQuota
metadata: {name: gpu-quota, namespace: tenant-a}
spec:
  hard: {requests.nvidia.com/gpu: "4"}
---
apiVersion: v1
kind: Pod
metadata: {name: smi, namespace: tenant-a}
spec:
  restartPolicy: Never
  containers:
  - name: smi
    image: nvcr.io/nvidia/cuda:12.4.0-base-ubuntu22.04
    command: ["nvidia-smi"]
    resources:
      limits: {nvidia.com/gpu: 1}""",
  checks=[("leaf1", """cat > /tmp/k.yaml <<'EOF'
apiVersion: v1
kind: Namespace
metadata: {name: tenant-a}
---
apiVersion: v1
kind: ResourceQuota
metadata: {name: gpu-quota, namespace: tenant-a}
spec:
  hard: {requests.nvidia.com/gpu: "4"}
---
apiVersion: v1
kind: Pod
metadata: {name: smi, namespace: tenant-a}
spec:
  restartPolicy: Never
  containers:
  - name: smi
    image: nvcr.io/nvidia/cuda:12.4.0-base-ubuntu22.04
    command: ["nvidia-smi"]
    resources:
      limits: {nvidia.com/gpu: 1}
EOF
python3 - <<'PY'
import yaml
docs = list(yaml.safe_load_all(open('/tmp/k.yaml')))
kinds = [d['kind'] for d in docs]
assert kinds == ['Namespace', 'ResourceQuota', 'Pod'], kinds
pod = docs[2]
assert pod['spec']['containers'][0]['resources']['limits']['nvidia.com/gpu'] == 1
assert docs[1]['spec']['hard']['requests.nvidia.com/gpu'] == '4'
assert all(d['metadata'].get('namespace', 'tenant-a') == 'tenant-a' for d in docs[1:])
print('VALID', kinds)
PY""", r"VALID", "manifest Namespace/ResourceQuota/Pod valid")],
  qa=[("Apa yang membuat pod tidak jalan jika quota habis?", "ResourceQuota menolak pembuatan pod yang melebihi total permintaan GPU namespace; pod ditolak saat admission.")])

U(id=88, level=4, area="Kubernetes", src="Day 5 U5.2 (GPU and Network Operator)", kind="TEORI", mins=20,
  title="GPU Operator dan Network Operator",
  goal="Menjelaskan komponen yang dipasang operator agar GPU dan NIC RDMA dapat dipakai pod (ringkasan umum; cocokkan dengan slide).",
  steps=["Daftar komponen per operator.", "Jelaskan apa yang berubah jika node ditambah."],
  solution="""GPU Operator    : mengotomasi driver NVIDIA, container toolkit, device plugin (resource nvidia.com/gpu), DCGM exporter, feature discovery, MIG manager.
Network Operator: mengotomasi driver MOFED, device plugin RDMA/SR-IOV, CNI sekunder (mis. Multus) agar pod mendapat antarmuka RDMA.
Node baru       : operator memasang komponen pada node berlabel GPU/NIC secara otomatis.""",
  qa=[("Mengapa memakai operator, bukan memasang driver manual?", "Konsistensi versi, upgrade terkoordinasi, dan self-healing lewat pola controller Kubernetes.")])

U(id=89, level=4, area="Slurm", src="Day 1 outline (Slurm), Day 5", kind="DRILL", mins=25,
  title="Drill: job GPU multi-node dengan Slurm",
  goal="Menulis skrip sbatch untuk 2 node x 8 GPU (ringkasan umum; tidak dijalankan: tidak ada Slurm).",
  steps=["Tentukan node, task per node, dan GPU per node.", "Kirim dengan sbatch, pantau dengan squeue."],
  drill=[("#!/bin/bash\n#SBATCH --nodes=2\n#SBATCH --ntasks-per-node=8\n#SBATCH --gres=gpu:8\n#SBATCH --time=01:00:00\nsrun python train.py", "Dua node, satu task per GPU, 8 GPU per node via gres."),
         ("sbatch job.sh\nsqueue -u $USER\nsinfo -N -l", "Kirim job, lihat antrean, lihat status node."), ("scancel <jobid>", "Membatalkan job.")],
  qa=[("Mengapa satu task per GPU?", "Setiap rank framework (mis. PyTorch DDP) memegang satu GPU; srun menyebar rank ke seluruh GPU.")])

U(id=90, level=4, area="Performa", src="Day 5 Basic Performance Training", kind="DRILL", mins=30,
  title="Drill: disiplin benchmark (NUMA, isolasi core, hugepages)",
  goal="Menyiapkan lingkungan benchmark agar hasil mendekati line rate (tidak dijalankan: tidak ada NIC/GPU).",
  steps=["Pilih core di NUMA yang sama dengan NIC.", "Isolasi core dari scheduler OS.", "Alokasikan hugepages untuk mengurangi overhead memori."],
  drill=[("taskset -c 10 ib_write_bw -d mlx5_2 ...", "Mengikat proses ke core 10 di NUMA 0 (NIC CX7 berada di NUMA 0: core 0-51,104-155)."),
         ('grubby --update-kernel=ALL --args="isolcpus=20-30,40-45 nohz_full=20-30,40-45 rcu_nocbs=20-30,40-45"', "Mengeluarkan core dari scheduling umum agar penuh untuk benchmark."),
         ('grubby --update-kernel=ALL --args="default_hugepagesz=1G hugepagesz=1G hugepages=80"', "Memesan 80 hugepage 1 GB: alokasi memori blok besar, mengurangi page table entry."),
         ("dmidecode | grep -i 'Configured Mem'", "Memeriksa DIMM dan kecepatan: uji TCP sangat membutuhkan bandwidth memori.")],
  qa=[("Mengapa NUMA penting?", "Akses memori/NIC lintas NUMA lebih lambat; ikat proses ke NUMA tempat NIC terpasang."), ("Kapan benchmark dibatasi CPU?", "TCP, message rate, dan RDMA bandwidth ukuran sedang: CPU melakukan banyak kerja per paket.")])
