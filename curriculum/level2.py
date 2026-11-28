"""Level 2 - Dasar (021-045)."""
from curriculum.api import U, H

B = "clab-ncp-bootcamp-"
GW = "; ip route replace 172.16.0.0/16 via %s dev eth2"

U(id=21, level=2, area="Layer 2", src="Day 3 U5 (VLAN-aware bridge)", kind="RUN", lab="bootcamp", mins=15,
  title="VLAN access port dan isolasi",
  goal="Memisahkan dua host di satu switch dengan VLAN berbeda lalu menyatukannya dengan mengganti VLAN port.",
  steps=["Di leaf1: `nv set bridge domain br_default vlan 10,20`; swp8 access 10, swp9 access 20; apply.",
         "host1 192.168.5.1/24 dan host2 192.168.5.2/24: ping gagal (VLAN berbeda).",
         "Pindahkan swp9 ke VLAN 10, apply, tunggu STP (~8 detik): ping berhasil."],
  setup={"leaf1": ["nv set bridge domain br_default vlan 10,20", "nv set interface swp8 bridge domain br_default access 10", "nv set interface swp9 bridge domain br_default access 20"]},
  hosts={"host1": H("192.168.5.1/24"), "host2": H("192.168.5.2/24")}, wait=10,
  checks=[("host1", "ping -c 2 -W 1 192.168.5.2", r" 100% packet loss", "VLAN berbeda: host1 tidak mencapai host2"),
          ("leaf1", "nv set interface swp9 bridge domain br_default access 10; nv config apply >/dev/null; sleep 10; ping -c1 -W1 127.0.0.1 >/dev/null; echo done", "done", "pindahkan swp9 ke VLAN 10"),
          ("host1", "ping -c 2 -W 2 192.168.5.2", r" 0% packet loss", "VLAN sama: host1 mencapai host2")],
  qa=[("Apa arti access port?", "Port yang membawa satu VLAN tanpa tag (PVID/untagged) ke host.")])

U(id=22, level=2, area="Layer 2", src="Day 3 U5 (trunk dan native VLAN)", kind="RUN", lab="bootcamp", mins=20,
  title="Trunk antar-switch dan native VLAN",
  goal="Membawa dua VLAN melewati satu link trunk antar-leaf.",
  steps=["leaf1 dan leaf2: VLAN 10,20; swp8 access 10, swp9 access 20; swp5 `bridge domain br_default` (trunk).", "host1 dan host3 VLAN 10 (192.168.10.x); host2 dan host4 VLAN 20 (192.168.20.x).", "`bridge vlan show dev swp5`: VLAN 10 dan 20 tagged, VLAN 1 untagged."],
  setup={n: ["nv set bridge domain br_default vlan 10,20", "nv set interface swp5 bridge domain br_default", "nv set interface swp8 bridge domain br_default access 10", "nv set interface swp9 bridge domain br_default access 20"] for n in ("leaf1", "leaf2")},
  hosts={"host1": H("192.168.10.1/24"), "host3": H("192.168.10.3/24"), "host2": H("192.168.20.2/24"), "host4": H("192.168.20.4/24")}, wait=10,
  checks=[("leaf1", "bridge vlan show dev swp5", r"10.*20", "swp5 membawa VLAN 10 dan 20"), ("host1", "ping -c 2 -W 2 192.168.10.3", r" 0% packet loss", "VLAN 10 melewati trunk"),
          ("host2", "ping -c 2 -W 2 192.168.20.4", r" 0% packet loss", "VLAN 20 melewati trunk")],
  qa=[("Apa itu native VLAN?", "VLAN yang dibawa tanpa tag di trunk (default VLAN 1 di Cumulus).")])

U(id=23, level=2, area="Layer 2", src="Day 3 U7 (STP)", kind="RUN", lab="bootcamp", mins=15,
  title="STP: menentukan root bridge",
  goal="Menjadikan spine3 root bridge dengan priority rendah.",
  steps=["`make solve P=03` (spine3 priority 4096).", "Di spine3: bandingkan `root_id` dan `bridge_id` di `/sys/class/net/br_default/bridge/`."],
  base="p03-vlans-trunking", wait=10,
  checks=[("spine3", '[ "$(cat /sys/class/net/br_default/bridge/root_id)" = "$(cat /sys/class/net/br_default/bridge/bridge_id)" ] && echo ROOT', "ROOT", "spine3 adalah root bridge")],
  qa=[("Bagaimana root dipilih?", "Bridge ID terendah (priority lalu MAC) menang; priority diatur kelipatan 4096.")])

U(id=24, level=2, area="Layer 2", src="Day 3 U7 (STP)", kind="RUN", lab="bootcamp", mins=15,
  title="STP: port blocking memutus loop",
  goal="Membuktikan bahwa topologi cincin L2 aman karena ada port yang diblokir.",
  steps=["`make solve P=03`.", "Hitung port `state blocking` di semua switch: `bridge link show`.", "Ping host1 ke host3 tetap berhasil."],
  base="p03-vlans-trunking", wait=12,
  checks=[("local", "for n in leaf1 leaf2 spine3 spine4; do docker exec %s$n bridge link show; done | grep -c 'state blocking'" % B, r"^[1-9]", "minimal satu port blocking"),
          ("host1", "ping -c 2 -W 2 172.16.2.3", r" 0% packet loss", "trafik tetap mengalir tanpa badai broadcast")],
  qa=[("Apa risiko loop L2 tanpa STP?", "Broadcast storm: frame berputar tanpa TTL sehingga CPU/link jenuh dalam hitungan detik.")])

U(id=25, level=2, area="Layer 2", src="Day 3 U6 (Bonds)", kind="RUN", lab="bootcamp", mins=15,
  title="Bond LACP antar-leaf",
  goal="Menggabungkan dua link menjadi satu bond 802.3ad dan memverifikasi negosiasi LACP.",
  steps=["`make solve P=04b`.", "`cat /proc/net/bonding/bond56`: kedua slave up, Partner Mac Address terisi."],
  base="p04b-bond-lacp", wait=10,
  checks=[("leaf1", "cat /proc/net/bonding/bond56", r"Slave Interface: swp5.*Slave Interface: swp6", "dua slave swp5 dan swp6"),
          ("leaf1", "cat /proc/net/bonding/bond56", r"!Partner Mac Address: 00:00:00:00:00:00", "LACP mempelajari MAC mitra"), ("host1", "ping -c 2 -W 2 172.16.2.3", r" 0% packet loss", "trafik lewat bond")],
  qa=[("Mengapa LACP lebih aman dari mode static?", "Negosiasi mendeteksi salah kabel dan mitra yang tidak mendukung sebelum trafik dikirim.")])

U(id=26, level=2, area="Layer 2", src="Day 3 U6 (Bonds)", kind="RUN", lab="bootcamp", mins=15,
  title="Failover anggota bond",
  goal="Mematikan satu link bond dan memastikan trafik tidak terputus.",
  steps=["`make solve P=04b`.", "Matikan swp5 di leaf1: `ip link set swp5 down`.", "Ping host1-host3 tetap berhasil lewat swp6."],
  base="p04b-bond-lacp", wait=10,
  checks=[("local", "docker exec %sleaf1 ip link set swp5 down; sleep 4; docker exec %shost1 ping -c 3 -W 2 172.16.2.3" % (B, B), r" 0% packet loss", "ping tetap lolos dengan satu link")],
  post=[("leaf1", "ip link set swp5 up")],
  qa=[("Berapa bandwidth bond setelah satu anggota mati?", "Setengahnya, tetapi koneksi tetap hidup; hash layer3+4 memindahkan aliran ke anggota yang tersisa.")])

U(id=27, level=2, area="Layer 2", src="Day 3 U6 (mode bond)", kind="RUN", lab="bootcamp", mins=15,
  title="Salah konfigurasi: LACP di satu sisi, static di sisi lain",
  goal="Melihat gejala ketidakcocokan mode bond: mitra LACP tidak pernah terisi.",
  steps=["`make solve P=04b`.", "Di leaf2: `nv set interface bond56 bond mode static; nv config apply`.", "Di leaf1: Partner Mac Address menjadi 00:00:00:00:00:00."],
  base="p04b-bond-lacp", wait=10,
  checks=[("local", "docker exec %sleaf2 sh -c 'nv set interface bond56 bond mode static; nv config apply >/dev/null'; sleep 8; docker exec %sleaf1 cat /proc/net/bonding/bond56" % (B, B), r"Partner Mac Address: 00:00:00:00:00:00", "leaf1 tidak mendapat mitra LACP")],
  qa=[("Bagaimana mendiagnosisnya di lapangan?", "Periksa Partner Mac dan Aggregator ID di /proc/net/bonding; LACP aktif satu sisi tanpa balasan menandakan mitra tidak berbicara LACP.")])

U(id=28, level=2, area="Layer 2/3", src="Day 4 U9 (SVI)", kind="RUN", lab="bootcamp", mins=20,
  title="SVI dan routing antar-VLAN",
  goal="Membuat gateway di switch (SVI) agar dua VLAN dapat berkomunikasi.",
  steps=["leaf1: VLAN 2 (swp8) dan VLAN 3 (swp9).", "`nv set interface vlan2 ip address 172.16.2.1/24` dan vlan3 172.16.3.1/24.", "host1 172.16.2.11 gateway .1; host2 172.16.3.12 gateway .1; ping lintas VLAN."],
  setup={"leaf1": ["nv set bridge domain br_default vlan 2-3", "nv set interface swp8 bridge domain br_default access 2", "nv set interface swp9 bridge domain br_default access 3",
                   "nv set interface vlan2 ip address 172.16.2.1/24", "nv set interface vlan3 ip address 172.16.3.1/24"]},
  hosts={"host1": H("172.16.2.11/24") + GW % "172.16.2.1", "host2": H("172.16.3.12/24") + GW % "172.16.3.1"}, wait=10,
  checks=[("host1", "ping -c 2 -W 2 172.16.3.12", r" 0% packet loss", "routing antar-VLAN lewat SVI"), ("leaf1", "ip -br addr show vlan2", r"172\.16\.2\.1/24", "SVI vlan2 berisi gateway")],
  qa=[("Apa bedanya SVI dan port routed?", "SVI adalah interface L3 untuk sebuah VLAN pada bridge; port routed adalah L3 langsung di port fisik.")])

U(id=29, level=2, area="Layer 2/3", src="Day 4 U9 (VRR)", kind="RUN", lab="bootcamp", mins=15,
  title="VRR: gateway virtual dengan MAC bersama",
  goal="Memastikan host menerima MAC virtual yang sama untuk gateway anycast.",
  steps=["`make solve P=04`.", "Dari host1: `ping 172.16.2.254`, lalu `ip neigh show 172.16.2.254`.", "MAC harus 00:00:5e:00:01:02."],
  base="p04-vrr", wait=12,
  checks=[("host1", "ping -c1 -W2 172.16.2.254 >/dev/null; ip neigh show 172.16.2.254", r"00:00:5e:00:01:02", "MAC gateway = MAC VRR")],
  qa=[("Mengapa gateway VRR tetap hidup saat satu leaf mati?", "Kedua leaf memegang IP dan MAC virtual yang sama; host tidak melihat perbedaan, selama ia tersambung ke leaf yang hidup.")])

U(id=30, level=2, area="Layer 2", src="Day 3 U5 (bridge)", kind="RUN", lab="bootcamp", mins=15,
  title="Tabel MAC bridge",
  goal="Membaca MAC address yang dipelajari bridge dan port tempat host berada.",
  steps=["`make solve P=03`, ping host1-host3.", "`bridge fdb show br br_default` di leaf1: cari MAC host1 di swp8."],
  base="p03-vlans-trunking", wait=12,
  checks=[("local", "docker exec %shost1 ping -c2 -W2 172.16.2.3 >/dev/null; M=$(docker exec %shost1 cat /sys/class/net/eth2/address); docker exec %sleaf1 bridge fdb show br br_default | grep -i $M" % (B, B, B), r"dev swp8 vlan 2", "MAC host1 dipelajari di swp8 VLAN 2")],
  qa=[("Berapa lama entri MAC bertahan?", "Aging time (default 300 detik) bila tidak ada trafik dari MAC tersebut.")])

U(id=31, level=2, area="Routing", src="Day 4 U9/U10", kind="RUN", lab="bootcamp", mins=10,
  title="Link point-to-point /31",
  goal="Memakai /31 untuk menghemat alamat pada link routed.",
  steps=["leaf1 swp1 10.9.9.0/31 dan spine3 swp1 10.9.9.1/31.", "Ping antar ujung link."],
  setup={"leaf1": ["nv set interface swp1 ip address 10.9.9.0/31"], "spine3": ["nv set interface swp1 ip address 10.9.9.1/31"]},
  checks=[("leaf1", "ping -c 2 -W 2 10.9.9.1", r" 0% packet loss", "ping lewat link /31")],
  qa=[("Mengapa /31 sah untuk link point-to-point?", "RFC 3021: tidak perlu alamat network/broadcast pada link dua titik, jadi 2 alamat cukup.")])

U(id=32, level=2, area="BGP", src="Day 4 U13 (BGP Unnumbered)", kind="RUN", lab="bootcamp", mins=20,
  title="BGP unnumbered: satu sesi pertama",
  goal="Membentuk sesi eBGP antara leaf1 dan spine3 tanpa alamat IP di link.",
  steps=["leaf1 ASN 65101, spine3 ASN 65100, neighbor swp1 remote-as external.", "`vtysh -c 'show bgp summary'`: peer berstatus Established."],
  setup={"leaf1": ["nv set interface swp1", "nv set router bgp autonomous-system 65101", "nv set router bgp router-id 172.16.100.1", "nv set vrf default router bgp neighbor swp1 remote-as external"],
         "spine3": ["nv set interface swp1", "nv set router bgp autonomous-system 65100", "nv set router bgp router-id 172.16.100.3", "nv set vrf default router bgp neighbor swp1 remote-as external"]},
  checks=[("leaf1", "vtysh -c 'show bgp summary json'", r'"state":\s*"Established"', "sesi Established")],
  qa=[("Dari mana alamat next hop?", "IPv6 link-local tetangga yang dipelajari lewat neighbor discovery (RFC 5549).")])

U(id=33, level=2, area="BGP", src="Day 4 U13", kind="RUN", lab="bootcamp", mins=15,
  title="BGP: mengiklankan loopback dan prefix",
  goal="Menukar prefix loopback antar-switch lewat BGP.",
  steps=["`make solve P=05`.", "`vtysh -c 'show ip route bgp'` di leaf1: loopback leaf2 dan spine."],
  base="p05-bgp-unnumbered", wait=15,
  checks=[("leaf1", "vtysh -c 'show ip route bgp'", r"172\.16\.100\.2/32", "leaf1 mengenal loopback leaf2"), ("leaf1", "vtysh -c 'show ip route bgp'", r"172\.16\.28\.0/24", "leaf1 mengenal subnet host leaf2")],
  qa=[("Apa fungsi perintah network pada address-family?", "Menginstruksikan BGP mengiklankan prefix tersebut jika ada di tabel rute.")])

U(id=34, level=2, area="BGP", src="Day 4 U12 (BGP in the Data Center)", kind="RUN", lab="bootcamp", mins=15,
  title="Rencana ASN dan router-id",
  goal="Memverifikasi rencana ASN: spine berbagi ASN, tiap leaf punya ASN sendiri.",
  steps=["`make solve P=05`.", "`show bgp summary` di leaf1 (AS 65101) dan spine3 (AS 65100)."],
  base="p05-bgp-unnumbered", wait=15,
  checks=[("leaf1", "vtysh -c 'show bgp summary'", r"local AS number 65101", "leaf1 AS 65101"), ("spine3", "vtysh -c 'show bgp summary'", r"local AS number 65100", "spine3 AS 65100"),
          ("leaf1", "vtysh -c 'show bgp summary'", r"router identifier 172\.16\.100\.1", "router-id = loopback")],
  qa=[("Mengapa ASN leaf harus unik pada desain eBGP everywhere?", "Agar AS-path loop prevention tidak membuang rute antar-leaf dan peering berstatus eksternal.")])

U(id=35, level=2, area="BGP", src="Day 4 U12", kind="RUN", lab="bootcamp", mins=15,
  title="ECMP: dua jalur sama biaya",
  goal="Melihat rute menuju subnet remote memakai kedua spine.",
  steps=["`make solve P=05`.", "`show ip route 172.16.28.0/24`: dua next hop link-local."],
  base="p05-bgp-unnumbered", wait=15,
  checks=[("leaf1", "vtysh -c 'show ip route 172.16.28.0/24'", r"swp1.*swp2|swp2.*swp1", "dua next hop via swp1 dan swp2")],
  qa=[("Apa yang membuat ECMP aktif antar ASN berbeda?", "maximum-paths dan multipath-relax pada BGP; nv-lite merendernya otomatis.")])

U(id=36, level=2, area="InfiniBand", src="Day 2 hands-on P2", kind="RUN", lab="ib", mins=10,
  title="InfiniBand: status link dengan iblinkinfo",
  goal="Membaca status fisik dan logis seluruh link fabric.",
  steps=["`iblinkinfo | head -20`.", "Hitung link Active."],
  checks=[("ib:", "iblinkinfo | grep -c Active", r"^\d{2,}$", "puluhan link Active"), ("ib:", "iblinkinfo | head -4", r"LinkUp", "state fisik LinkUp")],
  qa=[("Apa arti Active/LinkUp?", "Logical state Active (SM sudah mengonfigurasi port) dan physical state LinkUp (sinyal normal).")])

U(id=37, level=2, area="InfiniBand", src="Day 2 U2 dan hands-on P4", kind="RUN", lab="ib", mins=10,
  title="InfiniBand: subnet manager master",
  goal="Mengenali SM master, LID, dan state-nya.",
  steps=["`sminfo`.", "Cocokkan SM LID dengan hasil ibstat."],
  checks=[("ib:", "sminfo", r"SMINFO_MASTER", "SM berstatus MASTER"), ("ib:", "sminfo", r"sm lid 1\b", "SM di LID 1")],
  qa=[("Berapa SM master per subnet?", "Hanya satu; SM lain berstatus standby dan mengambil alih bila master gagal.")])

U(id=38, level=2, area="InfiniBand", src="Day 2 U2 (LFT) dan hands-on P4", kind="RUN", lab="ib", mins=15,
  title="InfiniBand: Linear Forwarding Table",
  goal="Membaca tabel forwarding switch: tujuan LID ke port keluar.",
  steps=["`ibroute 2` (leaf01).", "Hitung tujuan per port keluar."],
  checks=[("ib:", "ibroute 2 | grep -c '^0x'", r"^2\d$", "LFT berisi sekitar 24 tujuan"), ("ib:", "ibroute 2", r"dgx01 mlx5_0", "tujuan HCA tercantum")],
  qa=[("Siapa yang menghitung dan memprogram LFT?", "Subnet Manager lewat routing engine (mis. ftree, updn).")])

U(id=39, level=2, area="InfiniBand", src="Day 2 hands-on P5", kind="RUN", lab="ib", mins=15,
  title="InfiniBand: ibtracert, rail-local vs lintas-rail",
  goal="Menelusuri jalur antar-LID dan membedakan jalur satu leaf dengan jalur lewat spine.",
  steps=["`ibtracert 5 12` (satu leaf).", "`ibtracert 5 8` (beda rail, lewat spine)."],
  checks=[("ib:", "ibtracert 5 12", r"!spine", "jalur satu leaf tanpa spine"), ("ib:", "ibtracert 5 8", r"spine", "jalur lintas-rail lewat spine")],
  qa=[("Mengapa NCCL menyukai trafik rail-aligned?", "Hop lebih sedikit, latensi rendah, dan tidak membebani spine.")])

U(id=40, level=2, area="InfiniBand", src="Day 2 hands-on P2", kind="RUN", lab="ib", fresh=True, mins=10,
  title="InfiniBand: counter port dengan perfquery",
  goal="Membaca counter error dan trafik sebuah port.",
  steps=["`perfquery 2 1`.", "Perhatikan SymbolErrorCounter, LinkDownedCounter, PortXmitDiscards."],
  checks=[("ib:", "perfquery 2 1", r"PortXmitData", "counter trafik tersedia"), ("ib:", "perfquery 2 1", r"SymbolErrorCounter:\.+0\b", "tidak ada symbol error pada kondisi sehat")],
  qa=[("Counter mana yang menandakan kabel buruk?", "SymbolErrorCounter, LinkErrorRecoveryCounter, LinkDownedCounter yang naik terus.")])

U(id=41, level=2, area="MIG", src="Day 1 U4 (MIG profile)", kind="CALC", mins=10,
  title="MIG: kombinasi profil yang valid",
  goal="Menghitung sisa slice jika membuat 3 instance 2g.10gb pada GPU 7 slice.",
  steps=["GPU dibagi 7 slice compute; profil 2g memakai 2 slice.", "3 x 2g = 6 slice, sisa 1 slice untuk satu 1g.5gb."],
  calc="7-3*2", expect=1, solution="7 - 3x2 = 1 slice tersisa -> tambah 1x 1g.5gb (profil sesuai tabel `nvidia-smi mig -lgip`)",
  qa=[("Perintah melihat profil yang tersedia?", "`sudo nvidia-smi mig -lgip`.")])

U(id=42, level=2, area="GPU tools", src="Day 1 outline (DCGM), Day 1 U4", kind="DRILL", mins=20,
  title="Drill: nvidia-smi dan DCGM",
  goal="Menghafal perintah diagnosis GPU dasar dan maknanya (tidak dijalankan: tidak ada GPU).",
  steps=["Tulis perintah untuk tiap pertanyaan, lalu cocokkan dengan kunci."],
  drill=[("nvidia-smi", "Ringkasan GPU, driver, memori, proses; dan bagian MIG devices bila MIG aktif."), ("nvidia-smi -L", "Daftar GPU dan UUID (serta MIG devices)."),
         ("nvidia-smi topo -m", "Matriks topologi: NVLink (NV#), PIX/PXB/PHB/SYS ke NIC dan CPU affinity."), ("dcgmi discovery -l", "Daftar GPU yang dikenal DCGM."),
         ("dcgmi diag -r 1", "Diagnostik level 1 (cepat); level 2/3 lebih dalam dan lama.")],
  qa=[("Kapan memakai dcgmi diag dibanding nvidia-smi?", "nvidia-smi untuk status cepat; dcgmi diag untuk memvalidasi kesehatan (stress, memori, PCIe) sebelum GPU diserahkan ke tenant.")])

U(id=43, level=2, area="BCM", src="Day 5 U2 dan hands-on P1", kind="DRILL", mins=20,
  title="Drill: cmsh dasar (device dan category)",
  goal="Berlatih alur cmsh: lihat, tambah, clone node, commit (tidak dijalankan: tidak ada BCM).",
  steps=["Tulis urutan perintah, lalu cocokkan dengan kunci."],
  drill=[("cmsh\n[bcm]% device\n[bcm->device]% list", "Masuk ke shell manajemen, mode device, daftar node."),
         ("[bcm->device]% add physicalnode node002 10.141.0.2\n[bcm->device*[node002*]% commit", "Menambah node fisik; perubahan baru berlaku setelah commit."),
         ("[bcm->device]% clone node001 node002", "Menduplikasi konfigurasi node."), ("[bcm]% category\n[bcm->category]% list", "Mode kategori: kelompok node berbagi konfigurasi.")],
  qa=[("Apa arti tanda * pada prompt cmsh?", "Ada perubahan yang belum di-commit.")])

U(id=44, level=2, area="Container", src="Day 1 outline (NGC, Docker)", kind="DRILL", mins=15,
  title="Drill: container GPU dan NGC",
  goal="Mengenal alur menjalankan container GPU dari registry NGC (tidak dijalankan: tidak ada GPU).",
  steps=["Tulis perintah menjalankan container dengan akses semua GPU dan memeriksa GPU di dalamnya."],
  drill=[("docker run --rm --gpus all nvcr.io/nvidia/pytorch:<tag> nvidia-smi", "Menjalankan nvidia-smi di dalam container NGC dengan semua GPU (butuh NVIDIA Container Toolkit)."),
         ("docker images", "Image yang sudah ada di cache lokal; cache mengurangi waktu tarik image pada node.")],
  qa=[("Mengapa memakai image NGC?", "Image teruji dan dioptimalkan NVIDIA (CUDA, cuDNN, NCCL) sehingga hasil konsisten antar node.")])

U(id=45, level=2, area="Performa", src="Day 5 Basic Performance Training", kind="CALC", mins=15,
  title="Throughput teoritis InfiniBand dengan bandwidth factor",
  goal="Menghitung bandwidth maksimum port 400G dari overhead header.",
  steps=["IB: overhead LRH8 + BTH12 + RETH16 + ICRC4 + VCRC2 = 42 B; MTU 4092.", "Bandwidth = 400 x MTU / (MTU + overhead)."],
  calc="400*4092/(4092+42)", expect=395.94, tol=0.1,
  solution="IB: 400 x 4092/4134 = 395.9 Gbps (materi: 396)\nIPoIB: 400 x 2044/(2044+66) = 387.5\nRoCE: 400 x 1024/(1024+82) = 370.3\nTCP: 400 x 1460/(1460+82) = 378.7",
  qa=[("Mengapa RoCE lebih rendah dari IB pada MTU berbeda?", "Overhead header lebih besar (82 B vs 42 B) dan MTU 1024 menurunkan rasio payload.")])
