"""Level 3 - Menengah (046-070)."""
import os

from curriculum.api import U, H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = "clab-ncp-bootcamp-"
U1 = "clab-ncp-uc1-"
UC = "python3 %s/validation/usecases.py " % ROOT


def bgp(asn, lo, peers=("swp1", "swp2"), extra=()):
    """full underlay config for one bootcamp switch"""
    n = ["nv set interface lo ip address %s/32" % lo, "nv set interface " + ",".join(peers), "nv set router bgp autonomous-system %s" % asn, "nv set router bgp router-id %s" % lo]
    for p in peers:
        n.append("nv set vrf default router bgp neighbor %s remote-as external" % p)
    n.append("nv set vrf default router bgp address-family ipv4-unicast network %s/32" % lo)
    return n + list(extra)


U(id=46, level=3, area="BGP", src="Day 4 U12 (peer-group)", kind="RUN", lab="bootcamp", mins=20,
  title="BGP peer-group",
  goal="Menyatukan konfigurasi neighbor yang sama dalam satu peer-group (skala ke banyak spine).",
  steps=["Di leaf1 buat `peer-group SPINE remote-as external`.", "Pasangkan swp1 dan swp2 ke grup: `neighbor swp1 peer-group SPINE`.", "Cek sesi dan `show running-config | include peer-group`."],
  setup={"leaf1": ["nv set interface lo ip address 172.16.100.1/32", "nv set interface swp1-2", "nv set router bgp autonomous-system 65101", "nv set router bgp router-id 172.16.100.1",
                   "nv set vrf default router bgp peer-group SPINE remote-as external", "nv set vrf default router bgp neighbor swp1 peer-group SPINE", "nv set vrf default router bgp neighbor swp2 peer-group SPINE"],
         "spine3": bgp(65100, "172.16.100.3", ("swp1",)), "spine4": bgp(65100, "172.16.100.4", ("swp1",))},
  checks=[("leaf1", "vtysh -c 'show bgp summary json' | grep -c Established", r"^2$", "dua sesi Established via peer-group"), ("leaf1", "vtysh -c 'show running-config'", r"peer-group SPINE", "konfigurasi memakai peer-group")],
  qa=[("Apa keuntungan peer-group?", "Satu tempat mengubah kebijakan/timer untuk semua neighbor sejenis; mengurangi kesalahan konfigurasi dan beban update.")])

U(id=47, level=3, area="BGP", src="Day 4 U12 (timers)", kind="RUN", lab="bootcamp", mins=20,
  title="Timer BGP: keepalive dan hold",
  goal="Memperpendek timer agar kegagalan terdeteksi lebih cepat.",
  steps=["Atur `timers keepalive 1 hold 3` pada neighbor di leaf1 dan spine3.", "`show bgp neighbors swp1` menampilkan hold time 3 detik."],
  setup={"leaf1": bgp(65101, "172.16.100.1", ("swp1",), ["nv set vrf default router bgp neighbor swp1 timers keepalive 1", "nv set vrf default router bgp neighbor swp1 timers hold 3"]),
         "spine3": bgp(65100, "172.16.100.3", ("swp1",), ["nv set vrf default router bgp neighbor swp1 timers keepalive 1", "nv set vrf default router bgp neighbor swp1 timers hold 3"])},
  checks=[("leaf1", "vtysh -c 'show bgp neighbors swp1'", r"Hold time is 3.*Keepalive interval is 1|hold time is 3", "timer hold 3 detik terpasang")],
  qa=[("Risiko timer terlalu pendek?", "Flap berlebihan saat CPU sibuk; sebaiknya gunakan BFD untuk deteksi cepat dan biarkan timer BGP sedang.")])

U(id=48, level=3, area="BGP", src="Day 4 U12 (BFD)", kind="RUN", lab="bootcamp", mins=20,
  title="BFD: deteksi kegagalan link cepat",
  goal="Mengaktifkan BFD pada sesi BGP dan melihat sesi BFD up.",
  steps=["`nv set vrf default router bgp neighbor swp1 bfd enable on` di kedua sisi.", "`vtysh -c 'show bfd peers brief'`: status up."],
  setup={"leaf1": bgp(65101, "172.16.100.1", ("swp1",), ["nv set vrf default router bgp neighbor swp1 bfd enable on"]),
         "spine3": bgp(65100, "172.16.100.3", ("swp1",), ["nv set vrf default router bgp neighbor swp1 bfd enable on"])},
  checks=[("leaf1", "vtysh -c 'show bfd peers brief'", r"\bup\b", "sesi BFD up")],
  qa=[("Mengapa BFD dipakai bersama BGP di AI fabric?", "Hold time BGP 9 detik terlalu lama bagi training; BFD mendeteksi putus dalam ratusan milidetik lalu memicu penarikan rute.")])

U(id=49, level=3, area="BGP", src="Day 4 U12 (redistribute)", kind="RUN", lab="bootcamp", mins=15,
  title="Redistribute connected",
  goal="Mengiklankan semua subnet terhubung tanpa menulis network satu per satu.",
  steps=["leaf1 swp8 10.8.8.1/24.", "`nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on`.", "Di spine3: prefix 10.8.8.0/24 dari BGP."],
  setup={"leaf1": bgp(65101, "172.16.100.1", ("swp1",), ["nv set interface swp8 ip address 10.8.8.1/24", "nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on"]),
         "spine3": bgp(65100, "172.16.100.3", ("swp1",))},
  checks=[("spine3", "vtysh -c 'show ip route bgp'", r"10\.8\.8\.0/24", "spine3 mempelajari 10.8.8.0/24")],
  qa=[("Risiko redistribute connected?", "Semua interface terhubung (termasuk manajemen) ikut bocor ke fabric; di produksi gunakan route-map/filter.")])

U(id=50, level=3, area="BGP", src="Day 4 U11 (BGP Overview)", kind="RUN", lab="bootcamp", mins=20,
  title="BGP numbered neighbor dengan alamat IP",
  goal="Membentuk sesi eBGP klasik dengan alamat /30 dan membandingkannya dengan unnumbered.",
  steps=["leaf1 swp1 10.1.3.1/30, spine3 swp1 10.1.3.2/30.", "`neighbor 10.1.3.2 remote-as 65100` (leaf1) dan `neighbor 10.1.3.1 remote-as 65101` (spine3)."],
  setup={"leaf1": ["nv set interface swp1 ip address 10.1.3.1/30", "nv set router bgp autonomous-system 65101", "nv set router bgp router-id 172.16.100.1", "nv set vrf default router bgp neighbor 10.1.3.2 remote-as 65100"],
         "spine3": ["nv set interface swp1 ip address 10.1.3.2/30", "nv set router bgp autonomous-system 65100", "nv set router bgp router-id 172.16.100.3", "nv set vrf default router bgp neighbor 10.1.3.1 remote-as 65101"]},
  checks=[("leaf1", "vtysh -c 'show bgp summary'", r"10\.1\.3\.2.*65100", "peer 10.1.3.2 AS 65100"), ("leaf1", "vtysh -c 'show bgp summary json'", r'"state":\s*"Established"', "sesi Established")],
  qa=[("Kelebihan unnumbered dibanding numbered?", "Tidak ada alamat link untuk direncanakan, dihabiskan, atau salah ketik; cocok untuk fabric skala besar.")])

U(id=51, level=3, area="BGP", src="Day 4 lab guide P5 (pertanyaan lanjutan)", kind="RUN", lab="bootcamp", mins=15,
  title="Mengapa spine tidak melihat loopback spine lain?",
  goal="Memahami AS-path loop prevention pada desain spine ber-ASN sama.",
  steps=["`make solve P=05`.", "Di spine3: `show ip route 172.16.100.4/32` (tidak ada).", "Dari leaf1 kedua loopback spine terlihat."],
  base="p05-bgp-unnumbered", wait=15,
  checks=[("spine3", "vtysh -c 'show ip route 172.16.100.4/32'", r"Network not in table", "spine3 tidak punya rute ke loopback spine4"), ("leaf1", "vtysh -c 'show ip route 172.16.100.4/32'", r"Known via", "leaf1 punya rute ke spine4")],
  qa=[("Bagaimana agar spine saling melihat?", "ASN berbeda per spine atau `allowas-in`; biasanya tidak perlu karena spine hanya transit.")])

U(id=52, level=3, area="BGP", src="Day 4 U12 (agregasi)", kind="RUN", lab="bootcamp", mins=20,
  title="Agregasi prefix",
  goal="Meringkas dua /24 host leaf2 menjadi satu /23 untuk mengurangi tabel rute spine.",
  steps=["`make solve P=05`.", "Di leaf2: `nv set vrf default router bgp address-family ipv4-unicast aggregate-route 172.16.28.0/23`.", "Di spine3 muncul 172.16.28.0/23."],
  base="p05-bgp-unnumbered", setup={"leaf2": ["nv set vrf default router bgp address-family ipv4-unicast aggregate-route 172.16.28.0/23"]}, wait=15,
  checks=[("spine3", "vtysh -c 'show ip route bgp'", r"172\.16\.28\.0/23", "spine3 menerima agregat /23")],
  qa=[("Trade-off agregasi?", "Tabel rute lebih kecil, tetapi detail kegagalan prefix spesifik tersembunyi (blackhole bila anggota mati).")])

U(id=53, level=3, area="VXLAN", src="Day 4 U14 (VXLAN)", kind="RUN", lab="bootcamp", mins=30,
  title="VXLAN statis dengan head-end replication",
  goal="Menyambung L2 antar-leaf dengan VXLAN tanpa EVPN: daftar VTEP ditulis manual dan MAC dipelajari lewat data plane.",
  steps=["Mulai dari underlay P05 (loopback saling terjangkau).", "Hapus L3 di swp8; swp8 access VLAN 10; VLAN 10 -> VNI 10.",
         "`nve vxlan source address <loopback>`, `nve vxlan mac-learning on`, `flooding head-end-replication <loopback peer>`.", "host1 dan host3 satu subnet 10.10.10.0/24: ping."],
  base="p05-bgp-unnumbered", base_hosts=False,
  setup={"leaf1": ["nv unset interface swp8", "nv unset interface swp9", "nv set interface swp8 bridge domain br_default access 10", "nv set bridge domain br_default vlan 10", "nv set nve vxlan source address 172.16.100.1",
                   "nv set nve vxlan mac-learning on", "nv set bridge domain br_default vlan 10 vni 10", "nv set bridge domain br_default vlan 10 vni 10 flooding head-end-replication 172.16.100.2"],
         "leaf2": ["nv unset interface swp8", "nv unset interface swp9", "nv set interface swp8 bridge domain br_default access 10", "nv set bridge domain br_default vlan 10", "nv set nve vxlan source address 172.16.100.2",
                   "nv set nve vxlan mac-learning on", "nv set bridge domain br_default vlan 10 vni 10", "nv set bridge domain br_default vlan 10 vni 10 flooding head-end-replication 172.16.100.1"]},
  hosts={"host1": H("10.10.10.1/24"), "host3": H("10.10.10.3/24")}, wait=20,
  checks=[("host1", "ping -c 3 -W 2 10.10.10.3", r" 0% packet loss", "ping lintas VXLAN statis"), ("leaf1", "bridge fdb show dev vxlan10", r"00:00:00:00:00:00 dst 172\.16\.100\.2", "entri flood ke VTEP leaf2")],
  qa=[("Kelemahan VXLAN statis?", "Daftar VTEP manual (tidak skala) dan flood-and-learn; EVPN menggantinya dengan control plane BGP.")])

U(id=54, level=3, area="EVPN", src="Day 4 U15 (EVPN)", kind="RUN", lab="bootcamp", mins=25,
  title="EVPN L2 VNI end-to-end",
  goal="Membangun L2 overlay dengan EVPN dan memeriksa VNI serta VTEP remote.",
  steps=["`make solve P=06`.", "`show evpn vni` di leaf1: VNI 10 dan 20 dengan satu remote VTEP.", "Ping host1-host3."],
  base="p06-vxlan-evpn", wait=20,
  checks=[("leaf1", "vtysh -c 'show evpn vni'", r"10\s+L2\s+vxlan10", "VNI 10 L2 ada"), ("leaf1", "vtysh -c 'show evpn vni'", r"20\s+L2\s+vxlan20", "VNI 20 L2 ada"), ("host1", "ping -c 2 -W 2 172.16.10.28", r" 0% packet loss", "host1 ke host3 lewat VNI 10")],
  qa=[("Apa bedanya dengan VXLAN statis?", "VTEP dan MAC diiklankan lewat BGP EVPN (Type-3/Type-2); tidak ada daftar manual dan flood terbatas.")])

U(id=55, level=3, area="EVPN", src="Day 4 lab guide P6", kind="RUN", lab="bootcamp", mins=20,
  title="VLAN berbeda per leaf, VNI sama",
  goal="Menunjukkan bahwa VLAN bersifat lokal dan VNI yang global.",
  steps=["`make solve P=06`.", "leaf1: VNI 10 = VLAN 10; leaf2: VNI 10 = VLAN 100.", "Bandingkan `bridge vlan show dev vxlan10` di kedua leaf (PVID VLAN pada port VXLAN)."],
  base="p06-vxlan-evpn", wait=20,
  checks=[("leaf1", "bridge vlan show dev vxlan10", r"\b10 PVID", "leaf1: vxlan10 (VNI 10) memetakan VLAN 10"), ("leaf2", "bridge vlan show dev vxlan10", r"\b100 PVID", "leaf2: vxlan10 (VNI 10) memetakan VLAN 100")],
  qa=[("Mengapa ini berguna di operasi?", "Tiap rak/leaf dapat memakai VLAN ID sendiri tanpa tabrakan; yang harus konsisten hanya VNI.")])

U(id=56, level=3, area="EVPN", src="Day 4 U15 (route type)", kind="RUN", lab="bootcamp", mins=20,
  title="Route type EVPN: Type-2 dan Type-3",
  goal="Mengenali route MAC/IP (Type-2) dan inclusive multicast (Type-3).",
  steps=["`make solve P=06`, ping antar-host.", "`show bgp l2vpn evpn route type macip` (Type-2).", "`... type multicast` (Type-3)."],
  base="p06-vxlan-evpn", wait=20,
  pre=[("host1", "ping -c 2 -W 2 172.16.10.28 >/dev/null 2>&1; true")],
  checks=[("leaf1", "vtysh -c 'show bgp l2vpn evpn route type macip'", r"\[2\]", "route Type-2 (MAC/IP)"), ("leaf1", "vtysh -c 'show bgp l2vpn evpn route type multicast'", r"\[3\]", "route Type-3 (flood list)")],
  qa=[("Fungsi Type-3?", "Mengumumkan VTEP yang berpartisipasi di sebuah VNI sehingga flood BUM hanya dikirim ke VTEP terkait (head-end replication).")])

U(id=57, level=3, area="Multi-tenant", src="Day 1 U2 (multi-tenancy), Day 4 U15", kind="RUN", lab="bootcamp", mins=25,
  title="Dua tenant dengan subnet yang sama (overlapping IP)",
  goal="Memisahkan dua tenant dengan VNI berbeda walau memakai 192.168.1.0/24 yang sama.",
  steps=["`make uc UC=2 A=up` (atau jalankan verifikasi di bawah).", "host1/host3 = tenant A (VNI 5100), host2/host4 = tenant B (VNI 5200).", "host1 tidak mencapai host4 padahal satu subnet."],
  base="uc2-tenancy", wait=25,
  checks=[("host1", "ping -c 2 -W 2 192.168.1.13", r" 0% packet loss", "tenant A saling terjangkau"), ("host2", "ping -c 2 -W 2 192.168.1.14", r" 0% packet loss", "tenant B saling terjangkau"),
          ("host1", "ping -c 2 -W 1 192.168.1.14", r" 100% packet loss", "isolasi antar-tenant")],
  qa=[("Mengapa ARP tidak bocor antar-tenant?", "Broadcast dibatasi domain VNI; VNI berbeda berarti domain L2 berbeda.")])

U(id=58, level=3, area="VXLAN", src="Day 4 U14 (overhead VXLAN)", kind="RUN", lab="bootcamp", mins=20,
  title="MTU dan jumbo frame melewati VXLAN",
  goal="Membuktikan ping jumbo 9000 byte lolos melalui overlay (overhead 50 byte).",
  steps=["`make solve P=06`; set MTU host 9000.", "`ping -M do -s 8972 172.16.10.28` dari host1."],
  base="p06-vxlan-evpn", hosts={"host1": "ip link set eth2 mtu 9000", "host3": "ip link set eth2 mtu 9000"}, wait=20,
  checks=[("host1", "ping -c 2 -W 2 -M do -s 8972 172.16.10.28", r" 0% packet loss", "paket 9000 byte lolos lewat VXLAN"), ("leaf1", "ip -d link show vxlan10", r"mtu 9166", "MTU vxlan10 = 9166 (9216 - 50)")],
  qa=[("Dari mana 9166?", "MTU underlay 9216 dikurangi overhead VXLAN 50 byte (outer IP 20 + UDP 8 + VXLAN 8 + inner Ethernet 14).")])

U(id=59, level=3, area="VXLAN", src="Day 4 U14", kind="RUN", lab="bootcamp", mins=20,
  title="Mengamati BUM flooding di VXLAN",
  goal="Menangkap trafik UDP 4789 dan memahami encapsulation.",
  steps=["`make solve P=06`.", "Di leaf1: `tcpdump -ni any udp port 4789` sambil ping host1-host3.", "Lihat paket VXLAN dengan VNI 10."],
  base="p06-vxlan-evpn", wait=20,
  checks=[("local", "(docker exec %sleaf1 timeout 8 tcpdump -ni any -c 2 udp port 4789 2>&1 | grep -c VXLAN) & sleep 1; docker exec %shost1 ping -c 3 -W 1 172.16.10.28 >/dev/null; wait" % (B, B), r"^[1-9]", "paket VXLAN terlihat di underlay")],
  qa=[("Port UDP VXLAN?", "4789 (IANA).")])

U(id=60, level=3, area="AI fabric", src="Day 1 U2 (rail-optimized), Day 2 U2", kind="RUN", lab="uc1", mins=30,
  title="Rail fabric: BGP dan BFD siap",
  goal="Memastikan underlay rail-optimized (4 leaf rail, 2 spine) naik penuh.",
  steps=["`make uc UC=1 A=up` dan tunggu ~20 detik.", "Setiap leaf: 2 peer; spine: 4 peer; BFD up."],
  checks=[("uc1:leaf1", "vtysh -c 'show bgp summary json' | jq '[.ipv4Unicast.peers[] | select(.state==\"Established\")] | length'", r"^2$", "leaf1: 2 uplink Established"), ("uc1:spine1", "vtysh -c 'show bgp summary json' | jq '[.ipv4Unicast.peers[] | select(.state==\"Established\")] | length'", r"^4$", "spine1: 4 peer Established"),
          ("uc1:leaf1", "vtysh -c 'show bfd peers brief'", r"\bup\b", "BFD up")],
  qa=[("Mengapa 4 leaf rail, bukan 2?", "Satu leaf per rail: NIC ke-N tiap server selalu ke leaf N sehingga trafik rail-aligned lokal ke satu leaf.")])

U(id=61, level=3, area="AI fabric", src="Day 1 U2 (8 rails)", kind="RUN", lab="uc1", mins=20,
  title="Rail-local vs lintas-rail: jumlah hop",
  goal="Membuktikan jalur rail-local 1 hop leaf dan lintas-rail 3 hop (leaf-spine-leaf).",
  steps=["`traceroute -n -s 10.1.1.1 10.1.2.1` dari gpu1.", "`traceroute -n -s 10.1.1.1 10.2.2.1`."],
  checks=[("uc1:gpu1", "traceroute -n -w 1 -s 10.1.1.1 10.1.2.1", r"(?m)^\s*2\s+10\.1\.2\.1", "rail-local: tujuan di hop ke-2 (hanya leaf1 di tengah)"),
          ("uc1:gpu1", "traceroute -n -w 1 -s 10.1.1.1 10.2.2.1", r"(?m)^\s*4\s+10\.2\.2\.1", "lintas-rail: tujuan di hop ke-4 (leaf, spine, leaf)")],
  qa=[("Dampak pada NCCL?", "Trafik rail-aligned memakai jalur terpendek; trafik lintas-rail membebani spine dan menambah latensi.")])

U(id=62, level=3, area="AI fabric", src="Day 1 U2 (multi-NIC HGX)", kind="RUN", lab="uc1", mins=20,
  title="Policy routing multi-NIC pada GPU server",
  goal="Memahami mengapa server dengan 4 NIC memerlukan `ip rule` per alamat sumber.",
  steps=["`ip rule` dan `ip route show table 101` di gpu1.", "Tanpa rule, balasan bisa keluar dari NIC yang salah."],
  checks=[("uc1:gpu1", "ip rule", r"from 10\.1\.1\.1 lookup 101", "rule per sumber NIC1"), ("uc1:gpu1", "ip route show table 101", r"default via 10\.1\.1\.0 dev eth1", "tabel 101 default via leaf1")],
  qa=[("Mengapa routing default tunggal bermasalah di multi-NIC?", "Balasan memakai tabel utama sehingga bisa keluar dari NIC lain (asimetris) dan dibuang oleh rp_filter atau salah rail.")])

U(id=63, level=3, area="AI fabric", src="Day 1 U2 (ECMP), lab AI", kind="RUN", lab="bootcamp", mins=25,
  title="Polarisasi ECMP pada elephant flow",
  goal="Mengukur distribusi 16 aliran antar dua server dengan hash L3 vs L4.",
  steps=["`make solve P=05`.", "`python3 validation/usecases.py uc3-ecmp`.", "Hash L3: satu uplink membawa hampir 100%; hash L4: aliran terbagi."],
  base="p05-bgp-unnumbered", wait=20, timeout=120,
  checks=[("local", UC + "uc3-ecmp", r"L3 hash.*(100\.0%|9\d\.\d%)", "hash L3 terpolarisasi"), ("local", UC + "uc3-ecmp", r"L4 hash.*(?:[2-7]\d\.\d)%.*(?:[2-7]\d\.\d)%", "hash L4 terdistribusi")],
  qa=[("Bagaimana vendor mengatasi polarisasi?", "Flowlet/dynamic load balancing, adaptive routing, atau packet spraying di silikon.")])

U(id=64, level=3, area="InfiniBand", src="Day 2 U2 (SM), ibsim", kind="RUN", lab="ib", fresh=True, mins=20,
  title="InfiniBand: link putus dan SM mengalihkan rute",
  goal="Memutus uplink leaf01-spine01 dan melihat SM memprogram ulang LFT.",
  steps=["`make uc UC=4 A=break`.", "Semua tujuan remote kini keluar via port 22.", "`make uc UC=4 A=restore`."],
  checks=[("local", UC + "uc4-break", r"spine02", "jalur baru melewati spine02"), ("local", UC + "uc4-break", r"leaf01 LFT: \{[^}]*22: 1\d", "port 22 membawa tujuan yang tadinya terbagi")],
  post=[("local", UC + "uc4-restore")], timeout=60,
  qa=[("Mengapa perlu sweep ulang?", "SM menghitung ulang routing setelah topologi berubah (di lab ini dipicu SIGHUP).")])

U(id=65, level=3, area="InfiniBand", src="Day 2 U2 (routing engine)", kind="RUN", lab="ib", ib_routing="updn", mins=20,
  title="InfiniBand: routing engine updn",
  goal="Menjalankan OpenSM dengan routing engine Up/Down dan memastikan LFT terprogram.",
  steps=["Mulai ulang simulator: `docker run -d --name ncp-ibsim -e IB_ROUTING=updn ncp-lab/ibsim`.", "Cek log OpenSM dan `ibroute 2`."],
  checks=[("ibsim", "ps -eo args | grep opensm | grep -c 'routing_engine updn'", r"^[1-9]", "OpenSM berjalan dengan routing engine updn"), ("ib:", "sminfo", r"SMINFO_MASTER", "SM master"), ("ib:", "ibroute 2 | grep -c '^0x'", r"^2\d$", "LFT terprogram")],
  qa=[("Kapan memilih ftree vs updn?", "ftree untuk fat tree teratur (performa lebih baik); updn serbaguna untuk topologi tak beraturan, bebas deadlock.")])

U(id=66, level=3, area="InfiniBand", src="Day 2 U3 (ibdiagnet counters)", kind="RUN", lab="ib", fresh=True, mins=20,
  title="InfiniBand: menemukan port bermasalah dari counter",
  goal="Menyuntik error pada satu port lalu mendeteksinya dengan perfquery.",
  steps=["`docker exec ncp-ibsim ibsim-cmd PerformanceSet '\"leaf01\"[1]' PortCounters.SymbolErrorCounter=900`.", "`perfquery 2 1`: SymbolErrorCounter 900."],
  pre=[("ibsim", "ibsim-cmd PerformanceSet '\"leaf01\"[1]' PortCounters.SymbolErrorCounter=900 >/dev/null")],
  checks=[("ib:", "perfquery 2 1", r"SymbolErrorCounter:\.+900", "counter error terlihat"), ("ib:", "perfquery 2 2", r"SymbolErrorCounter:\.+0\b", "port lain bersih")],
  qa=[("Tindakan di lapangan?", "Bersihkan counter (`ibdiagnet -pc`), tunggu, lihat apakah naik lagi; reseat/ganti kabel atau transceiver lalu ulangi.")])

U(id=67, level=3, area="InfiniBand", src="Day 2 U4 (UFM topology compare)", kind="RUN", lab="ib", fresh=True, mins=25,
  title="InfiniBand: membandingkan snapshot topologi",
  goal="Meniru topology compare: snapshot sebelum dan sesudah link putus lalu diff.",
  steps=["`ibnetdiscover > a.topo`.", "Putus link (ibsim Unlink), sweep SM.", "`ibnetdiscover > b.topo` lalu `diff a.topo b.topo`."],
  checks=[("ib:", "ibnetdiscover > /tmp/a.topo; ibsim-cmd Unlink '\"leaf01\"[21]' >/dev/null; pkill -HUP opensm; sleep 6; ibnetdiscover > /tmp/b.topo; diff /tmp/a.topo /tmp/b.topo | grep -c '^[<>]'", r"^[1-9]", "diff topologi menunjukkan perubahan")],
  post=[("ibsim", "ibsim-cmd ReLink '\"leaf01\"[21]' >/dev/null; pkill -HUP opensm")],
  qa=[("Fitur UFM yang setara?", "Topology Compare: master topology disimpan sebagai referensi lalu dibandingkan harian atau sesuai kebutuhan.")])

U(id=68, level=3, area="InfiniBand", src="Day 2 U3 (ibdiagnet)", kind="DRILL", mins=25,
  title="Drill: alur debug fabric dengan ibdiagnet",
  goal="Menghafal proses debug dan membaca ringkasan laporan ibdiagnet (alat proprietary, tidak ada di simulator).",
  steps=["Tuliskan urutan debug 5 langkah, lalu cocokkan dengan kunci."],
  drill=[("ibdiagnet -pc", "Langkah 1: bersihkan semua counter lalu mulai uji."), ("(tunggu 30-60 menit, jalankan trafik MPI di semua node)", "Langkah 2: beri waktu agar error muncul."),
         ("ibdiagnet -ls 50 -lw 4x -P all=1", "Langkah 3: periksa error di atas ambang; verifikasi speed/width link."), ("(perbaiki: reseat/ganti kabel, port switch, HCA)", "Langkah 4: perbaiki link bermasalah."),
         ("ulangi dari langkah 1", "Langkah 5: ulangi sampai fabric bersih.")],
  qa=[("Apa isi output default?", "ibdiagnet.log, .lst (node/port/link), .fdbs (forwarding table), .sm, .pm (counter), .pkey, .db_csv."), ("Arti severity?", "I = informasi, W = peringatan, E = error.")])

U(id=69, level=3, area="Desain", src="Day 1 U2 (2K rail pod)", kind="CALC", mins=15,
  title="Kapasitas fat tree dua tingkat",
  goal="Menghitung jumlah endpoint maksimum fat tree non-blocking dua tingkat dari switch 64 port.",
  steps=["Leaf: 32 port ke bawah, 32 ke atas.", "Spine: 64 port; jumlah leaf maksimum = 64.", "Endpoint = leaf x 32."],
  calc="64*32", expect=2048, solution="64 leaf x 32 port bawah = 2048 endpoint (setara satu 2K rail POD per rail)",
  qa=[("Bagaimana menambah skala di atas itu?", "Tambah tingkat core (tiga tingkat) atau gunakan banyak POD seperti desain 8 POD x 2K rail.")])

U(id=70, level=3, area="MIG", src="Day 1 U4 (mig-parted config)", kind="RUN", lab="bootcamp", mins=20,
  title="Menulis dan memvalidasi konfigurasi mig-parted",
  goal="Menyusun config.yaml MIG Partition Editor dan memeriksa kerangkanya otomatis.",
  steps=["Buat config dengan label `all-disabled` dan `all-1g.5gb`.", "Validasi: `mig-configs` -> label -> devices, mig-enabled, mig-devices."],
  solution="""version: v1
mig-configs:
  all-disabled:
    - devices: all
      mig-enabled: false
  all-1g.5gb:
    - devices: all
      mig-enabled: true
      mig-devices:
        "1g.5gb": 7""",
  checks=[("leaf1", """cat > /tmp/mig.yaml <<'EOF'
version: v1
mig-configs:
  all-disabled:
    - devices: all
      mig-enabled: false
  all-1g.5gb:
    - devices: all
      mig-enabled: true
      mig-devices:
        "1g.5gb": 7
EOF
python3 - <<'PY'
import yaml
d = yaml.safe_load(open('/tmp/mig.yaml'))
assert d['version'] == 'v1'
for name, cfgs in d['mig-configs'].items():
    for c in cfgs:
        assert 'devices' in c and 'mig-enabled' in c
        if c['mig-enabled']:
            assert sum(c['mig-devices'].values()) <= 7
print('VALID', sorted(d['mig-configs']))
PY""", r"VALID", "kerangka YAML mig-parted valid")],
  qa=[("Perintah menerapkannya?", "`sudo nvidia-mig-parted apply -f config.yaml -c all-1g.5gb`; MIG Manager membuatnya persisten setelah reboot.")])
