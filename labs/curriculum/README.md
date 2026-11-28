# Kurikulum 116 use case AI Infrastructure

Belajar terstruktur dari pemula sampai pakar, mengikuti materi NCP HGX (Day 1-5) Anda. Urutan nomor = urutan belajar yang disarankan. English version: [en/README.md](en/README.md).

**Jenis use case (jujur tentang apa yang benar-benar dijalankan):**

- **RUN** (78): dijalankan di lab dan diverifikasi otomatis
- **RUNVRF** (2): butuh kernel dengan VRF (OrbStack/Colima)
- **CALC** (12): dihitung dan diverifikasi dengan Python
- **DRILL** (10): latihan perintah dengan kunci jawaban (tidak dieksekusi)
- **TEORI** (14): konsep/desain dengan kunci jawaban (tidak dieksekusi)

Ringkasan uji terakhir: **90** use case lulus verifikasi otomatis dari 92 yang bisa diverifikasi (RUN/CALC); 2 dilewati karena butuh VRF.

## Cara memakai

1. Buka use case sesuai urutan: baca Tujuan, kerjakan Langkah sendiri, lalu bandingkan dengan Solusi.
2. Untuk jenis RUN/CALC jalankan `make curriculum ID=NNN`: lab dikembalikan ke kondisi awal, solusi diterapkan, dan pemeriksaan otomatis dijalankan. Tanpa `ID` seluruh use case yang bisa diverifikasi dijalankan.
3. Prasyarat lab: `make up` (bootcamp), `make ib-up` (InfiniBand), `make uc UC=1 A=up` (rail fabric).
4. Atau pakai UI: `make ui` lalu tombol Kurikulum.

## Level 1 - Pemula

| # | Use case | Area | Jenis | Sumber | Status |
|---|---|---|---|---|---|
| 001 | [Peta cluster NCP HGX: komponen dan jaringan](001-peta-cluster-ncp-hgx-komponen-dan-jaringan.md) | Arsitektur NCP | TEORI | Day 1 U2 (NCP HGX Overview) | - |
| 002 | [GPU vs CPU dan use case AI, HPC, grafis](002-gpu-vs-cpu-dan-use-case-ai-hpc-grafis.md) | Fondasi GPU | TEORI | Day 1 U1 (Intro to GPU Computing) | - |
| 003 | [Orientasi lab: siklus nv set, diff, apply](003-orientasi-lab-siklus-nv-set-diff-apply.md) | Cumulus / NVUE | RUN | Day 3 U3 (NVUE) | lulus |
| 004 | [Port admin up/down dan tetangga LLDP](004-port-admin-up-down-dan-tetangga-lldp.md) | Cumulus / NVUE | RUN | Day 3 U4 (Interface), Day 3 U2 (LLDP) | lulus |
| 005 | [Alamat IP, loopback, dan ping](005-alamat-ip-loopback-dan-ping.md) | Cumulus / NVUE | RUN | Day 3 U4 (Interface Configuration) | lulus |
| 006 | [MTU dan ping jumbo dengan DF](006-mtu-dan-ping-jumbo-dengan-df.md) | Cumulus / NVUE | RUN | Day 3 U4 (link mtu) | lulus |
| 007 | [nv config diff, detach, dan history](007-nv-config-diff-detach-dan-history.md) | Cumulus / NVUE | RUN | Day 3 U3 (nv config diff/history) | lulus |
| 008 | [nv config patch dan replace dengan YAML](008-nv-config-patch-dan-replace-dengan-yaml.md) | Cumulus / NVUE | RUN | Day 4 lab guide Practice 1 (patch/replace) | lulus |
| 009 | [Kondisi pabrik: nv config apply empty](009-kondisi-pabrik-nv-config-apply-empty.md) | Cumulus / NVUE | RUN | Day 4 lab guide Practice 1 | lulus |
| 010 | [Membaca rute: tabel FRR vs kernel](010-membaca-rute-tabel-frr-vs-kernel.md) | Routing | RUN | Day 4 U10 (FRR Protocol Stack) | lulus |
| 011 | [InfiniBand: identitas HCA dengan ibstat](011-infiniband-identitas-hca-dengan-ibstat.md) | InfiniBand | RUN | Day 2 U2 (ibstat), hands-on P1 | lulus |
| 012 | [InfiniBand: inventaris dengan ibhosts dan ibswitches](012-infiniband-inventaris-dengan-ibhosts-dan-ibswitc.md) | InfiniBand | RUN | Day 2 hands-on P1-P2 | lulus |
| 013 | [GUID, LID, dan GID: tiga alamat InfiniBand](013-guid-lid-dan-gid-tiga-alamat-infiniband.md) | InfiniBand | RUN | Day 2 U2 (GUID, LID, GID) | lulus |
| 014 | [Storage AI: NFS, parallel file system, object](014-storage-ai-nfs-parallel-file-system-object.md) | Storage | TEORI | Day 1 U3 (Storage for AI) | - |
| 015 | [Ukuran checkpoint dan waktu tulis](015-ukuran-checkpoint-dan-waktu-tulis.md) | Storage | CALC | Day 1 U3 (training workflow) | lulus |
| 016 | [MIG: jumlah GPU instance maksimum per sistem](016-mig-jumlah-gpu-instance-maksimum-per-sistem.md) | MIG | CALC | Day 1 U4 (MIG) | lulus |
| 017 | [Base Command Manager: head node, CMDaemon, image](017-base-command-manager-head-node-cmdaemon-image.md) | BCM | TEORI | Day 5 U1 (BCM Overview) | - |
| 018 | [Kubernetes: node, pod, namespace, job](018-kubernetes-node-pod-namespace-job.md) | Kubernetes | TEORI | Day 5 U5.2 (Kubernetes Overview) | - |
| 019 | [Slurm vs Kubernetes untuk beban kerja AI](019-slurm-vs-kubernetes-untuk-beban-kerja-ai.md) | Control plane | TEORI | Day 1 outline (K8s vs Slurm), Day 5 | - |
| 020 | [Prinsip keamanan: zero trust dan isolasi control plane](020-prinsip-keamanan-zero-trust-dan-isolasi-control-.md) | Keamanan | TEORI | Day 1 U2 (zero trust), Day 2 U5 | - |

## Level 2 - Dasar

| # | Use case | Area | Jenis | Sumber | Status |
|---|---|---|---|---|---|
| 021 | [VLAN access port dan isolasi](021-vlan-access-port-dan-isolasi.md) | Layer 2 | RUN | Day 3 U5 (VLAN-aware bridge) | lulus |
| 022 | [Trunk antar-switch dan native VLAN](022-trunk-antar-switch-dan-native-vlan.md) | Layer 2 | RUN | Day 3 U5 (trunk dan native VLAN) | lulus |
| 023 | [STP: menentukan root bridge](023-stp-menentukan-root-bridge.md) | Layer 2 | RUN | Day 3 U7 (STP) | lulus |
| 024 | [STP: port blocking memutus loop](024-stp-port-blocking-memutus-loop.md) | Layer 2 | RUN | Day 3 U7 (STP) | lulus |
| 025 | [Bond LACP antar-leaf](025-bond-lacp-antar-leaf.md) | Layer 2 | RUN | Day 3 U6 (Bonds) | lulus |
| 026 | [Failover anggota bond](026-failover-anggota-bond.md) | Layer 2 | RUN | Day 3 U6 (Bonds) | lulus |
| 027 | [Salah konfigurasi: LACP di satu sisi, static di sisi lain](027-salah-konfigurasi-lacp-di-satu-sisi-static-di-si.md) | Layer 2 | RUN | Day 3 U6 (mode bond) | lulus |
| 028 | [SVI dan routing antar-VLAN](028-svi-dan-routing-antar-vlan.md) | Layer 2/3 | RUN | Day 4 U9 (SVI) | lulus |
| 029 | [VRR: gateway virtual dengan MAC bersama](029-vrr-gateway-virtual-dengan-mac-bersama.md) | Layer 2/3 | RUN | Day 4 U9 (VRR) | lulus |
| 030 | [Tabel MAC bridge](030-tabel-mac-bridge.md) | Layer 2 | RUN | Day 3 U5 (bridge) | lulus |
| 031 | [Link point-to-point /31](031-link-point-to-point-31.md) | Routing | RUN | Day 4 U9/U10 | lulus |
| 032 | [BGP unnumbered: satu sesi pertama](032-bgp-unnumbered-satu-sesi-pertama.md) | BGP | RUN | Day 4 U13 (BGP Unnumbered) | lulus |
| 033 | [BGP: mengiklankan loopback dan prefix](033-bgp-mengiklankan-loopback-dan-prefix.md) | BGP | RUN | Day 4 U13 | lulus |
| 034 | [Rencana ASN dan router-id](034-rencana-asn-dan-router-id.md) | BGP | RUN | Day 4 U12 (BGP in the Data Center) | lulus |
| 035 | [ECMP: dua jalur sama biaya](035-ecmp-dua-jalur-sama-biaya.md) | BGP | RUN | Day 4 U12 | lulus |
| 036 | [InfiniBand: status link dengan iblinkinfo](036-infiniband-status-link-dengan-iblinkinfo.md) | InfiniBand | RUN | Day 2 hands-on P2 | lulus |
| 037 | [InfiniBand: subnet manager master](037-infiniband-subnet-manager-master.md) | InfiniBand | RUN | Day 2 U2 dan hands-on P4 | lulus |
| 038 | [InfiniBand: Linear Forwarding Table](038-infiniband-linear-forwarding-table.md) | InfiniBand | RUN | Day 2 U2 (LFT) dan hands-on P4 | lulus |
| 039 | [InfiniBand: ibtracert, rail-local vs lintas-rail](039-infiniband-ibtracert-rail-local-vs-lintas-rail.md) | InfiniBand | RUN | Day 2 hands-on P5 | lulus |
| 040 | [InfiniBand: counter port dengan perfquery](040-infiniband-counter-port-dengan-perfquery.md) | InfiniBand | RUN | Day 2 hands-on P2 | lulus |
| 041 | [MIG: kombinasi profil yang valid](041-mig-kombinasi-profil-yang-valid.md) | MIG | CALC | Day 1 U4 (MIG profile) | lulus |
| 042 | [Drill: nvidia-smi dan DCGM](042-drill-nvidia-smi-dan-dcgm.md) | GPU tools | DRILL | Day 1 outline (DCGM), Day 1 U4 | - |
| 043 | [Drill: cmsh dasar (device dan category)](043-drill-cmsh-dasar-device-dan-category.md) | BCM | DRILL | Day 5 U2 dan hands-on P1 | - |
| 044 | [Drill: container GPU dan NGC](044-drill-container-gpu-dan-ngc.md) | Container | DRILL | Day 1 outline (NGC, Docker) | - |
| 045 | [Throughput teoritis InfiniBand dengan bandwidth factor](045-throughput-teoritis-infiniband-dengan-bandwidth-.md) | Performa | CALC | Day 5 Basic Performance Training | lulus |

## Level 3 - Menengah

| # | Use case | Area | Jenis | Sumber | Status |
|---|---|---|---|---|---|
| 046 | [BGP peer-group](046-bgp-peer-group.md) | BGP | RUN | Day 4 U12 (peer-group) | lulus |
| 047 | [Timer BGP: keepalive dan hold](047-timer-bgp-keepalive-dan-hold.md) | BGP | RUN | Day 4 U12 (timers) | lulus |
| 048 | [BFD: deteksi kegagalan link cepat](048-bfd-deteksi-kegagalan-link-cepat.md) | BGP | RUN | Day 4 U12 (BFD) | lulus |
| 049 | [Redistribute connected](049-redistribute-connected.md) | BGP | RUN | Day 4 U12 (redistribute) | lulus |
| 050 | [BGP numbered neighbor dengan alamat IP](050-bgp-numbered-neighbor-dengan-alamat-ip.md) | BGP | RUN | Day 4 U11 (BGP Overview) | lulus |
| 051 | [Mengapa spine tidak melihat loopback spine lain?](051-mengapa-spine-tidak-melihat-loopback-spine-lain.md) | BGP | RUN | Day 4 lab guide P5 (pertanyaan lanjutan) | lulus |
| 052 | [Agregasi prefix](052-agregasi-prefix.md) | BGP | RUN | Day 4 U12 (agregasi) | lulus |
| 053 | [VXLAN statis dengan head-end replication](053-vxlan-statis-dengan-head-end-replication.md) | VXLAN | RUN | Day 4 U14 (VXLAN) | lulus |
| 054 | [EVPN L2 VNI end-to-end](054-evpn-l2-vni-end-to-end.md) | EVPN | RUN | Day 4 U15 (EVPN) | lulus |
| 055 | [VLAN berbeda per leaf, VNI sama](055-vlan-berbeda-per-leaf-vni-sama.md) | EVPN | RUN | Day 4 lab guide P6 | lulus |
| 056 | [Route type EVPN: Type-2 dan Type-3](056-route-type-evpn-type-2-dan-type-3.md) | EVPN | RUN | Day 4 U15 (route type) | lulus |
| 057 | [Dua tenant dengan subnet yang sama (overlapping IP)](057-dua-tenant-dengan-subnet-yang-sama-overlapping-i.md) | Multi-tenant | RUN | Day 1 U2 (multi-tenancy), Day 4 U15 | lulus |
| 058 | [MTU dan jumbo frame melewati VXLAN](058-mtu-dan-jumbo-frame-melewati-vxlan.md) | VXLAN | RUN | Day 4 U14 (overhead VXLAN) | lulus |
| 059 | [Mengamati BUM flooding di VXLAN](059-mengamati-bum-flooding-di-vxlan.md) | VXLAN | RUN | Day 4 U14 | lulus |
| 060 | [Rail fabric: BGP dan BFD siap](060-rail-fabric-bgp-dan-bfd-siap.md) | AI fabric | RUN | Day 1 U2 (rail-optimized), Day 2 U2 | lulus |
| 061 | [Rail-local vs lintas-rail: jumlah hop](061-rail-local-vs-lintas-rail-jumlah-hop.md) | AI fabric | RUN | Day 1 U2 (8 rails) | lulus |
| 062 | [Policy routing multi-NIC pada GPU server](062-policy-routing-multi-nic-pada-gpu-server.md) | AI fabric | RUN | Day 1 U2 (multi-NIC HGX) | lulus |
| 063 | [Polarisasi ECMP pada elephant flow](063-polarisasi-ecmp-pada-elephant-flow.md) | AI fabric | RUN | Day 1 U2 (ECMP), lab AI | lulus |
| 064 | [InfiniBand: link putus dan SM mengalihkan rute](064-infiniband-link-putus-dan-sm-mengalihkan-rute.md) | InfiniBand | RUN | Day 2 U2 (SM), ibsim | lulus |
| 065 | [InfiniBand: routing engine updn](065-infiniband-routing-engine-updn.md) | InfiniBand | RUN | Day 2 U2 (routing engine) | lulus |
| 066 | [InfiniBand: menemukan port bermasalah dari counter](066-infiniband-menemukan-port-bermasalah-dari-counte.md) | InfiniBand | RUN | Day 2 U3 (ibdiagnet counters) | lulus |
| 067 | [InfiniBand: membandingkan snapshot topologi](067-infiniband-membandingkan-snapshot-topologi.md) | InfiniBand | RUN | Day 2 U4 (UFM topology compare) | lulus |
| 068 | [Drill: alur debug fabric dengan ibdiagnet](068-drill-alur-debug-fabric-dengan-ibdiagnet.md) | InfiniBand | DRILL | Day 2 U3 (ibdiagnet) | - |
| 069 | [Kapasitas fat tree dua tingkat](069-kapasitas-fat-tree-dua-tingkat.md) | Desain | CALC | Day 1 U2 (2K rail pod) | lulus |
| 070 | [Menulis dan memvalidasi konfigurasi mig-parted](070-menulis-dan-memvalidasi-konfigurasi-mig-parted.md) | MIG | RUN | Day 1 U4 (mig-parted config) | lulus |

## Level 4 - Lanjut

| # | Use case | Area | Jenis | Sumber | Status |
|---|---|---|---|---|---|
| 071 | [UFM: arsitektur, fitur, dan HA](071-ufm-arsitektur-fitur-dan-ha.md) | InfiniBand | TEORI | Day 2 U4 (UFM) | - |
| 072 | [UFM: traffic map, kesehatan, dan topology compare](072-ufm-traffic-map-kesehatan-dan-topology-compare.md) | InfiniBand | TEORI | Day 2 U4 (UFM dashboard) | - |
| 073 | [PKEY: bit keanggotaan full dan limited](073-pkey-bit-keanggotaan-full-dan-limited.md) | Keamanan | CALC | Day 2 U5 (Partitions/PKEY) | lulus |
| 074 | [Mengonfigurasi partisi tenant di OpenSM](074-mengonfigurasi-partisi-tenant-di-opensm.md) | Keamanan | RUN | Day 2 U5 (partitions.conf) | lulus |
| 075 | [Skala referensi: 8 POD x 2K rail](075-skala-referensi-8-pod-x-2k-rail.md) | Desain | CALC | Day 1 U2 (16.384 GPU) | lulus |
| 076 | [Failover uplink terukur dengan BFD](076-failover-uplink-terukur-dengan-bfd.md) | AI fabric | RUN | Day 4 U12 (BFD), UC1 | lulus |
| 077 | [Kegagalan satu spine dan blast radius](077-kegagalan-satu-spine-dan-blast-radius.md) | AI fabric | RUN | UC1 | lulus |
| 078 | [Kegagalan satu leaf rail: blast radius per rail](078-kegagalan-satu-leaf-rail-blast-radius-per-rail.md) | AI fabric | RUN | UC1 | lulus |
| 079 | [Jumbo frame 9000 end-to-end di rail fabric](079-jumbo-frame-9000-end-to-end-di-rail-fabric.md) | AI fabric | RUN | Day 5 Performance (MTU) | lulus |
| 080 | [Kebocoran tenant akibat salah konfigurasi port](080-kebocoran-tenant-akibat-salah-konfigurasi-port.md) | Multi-tenant | RUN | UC2 | lulus |
| 081 | [EVPN ARP/ND suppression](081-evpn-arp-nd-suppression.md) | EVPN | RUN | Day 4 U15 | lulus |
| 082 | [Symmetric routing: VRF dan L3 VNI](082-symmetric-routing-vrf-dan-l3-vni.md) | EVPN | RUNVRF | Day 4 U16-U17 | butuh VRF |
| 083 | [Route Type-5 dan advertise prefix tenant](083-route-type-5-dan-advertise-prefix-tenant.md) | EVPN | RUNVRF | Day 4 U16 | butuh VRF |
| 084 | [BCM: prioritas role node vs kategori vs overlay](084-bcm-prioritas-role-node-vs-kategori-vs-overlay.md) | BCM | CALC | Day 5 U2 (Roles, overlay) | lulus |
| 085 | [Drill: monitoring BCM, trigger, dan action](085-drill-monitoring-bcm-trigger-dan-action.md) | BCM | DRILL | Day 5 U3 (Monitoring) | - |
| 086 | [Drill: user LDAP internal dan eksternal](086-drill-user-ldap-internal-dan-eksternal.md) | BCM | DRILL | Day 5 U4 (User management) | - |
| 087 | [Manifest Kubernetes: Pod 1 GPU dan quota namespace](087-manifest-kubernetes-pod-1-gpu-dan-quota-namespac.md) | Kubernetes | RUN | Day 5 U5.2 (namespace quota, GPU) | lulus |
| 088 | [GPU Operator dan Network Operator](088-gpu-operator-dan-network-operator.md) | Kubernetes | TEORI | Day 5 U5.2 (GPU and Network Operator) | - |
| 089 | [Drill: job GPU multi-node dengan Slurm](089-drill-job-gpu-multi-node-dengan-slurm.md) | Slurm | DRILL | Day 1 outline (Slurm), Day 5 | - |
| 090 | [Drill: disiplin benchmark (NUMA, isolasi core, hugepages)](090-drill-disiplin-benchmark-numa-isolasi-core-hugep.md) | Performa | DRILL | Day 5 Basic Performance Training | - |

## Level 5 - Pakar

| # | Use case | Area | Jenis | Sumber | Status |
|---|---|---|---|---|---|
| 091 | [Desain fabric 1.024 GPU: jumlah server, leaf, spine](091-desain-fabric-1-024-gpu-jumlah-server-leaf-spine.md) | Desain | CALC | Day 1 U2 (reference architecture) | lulus |
| 092 | [Desain multi-tenant lintas lapisan](092-desain-multi-tenant-lintas-lapisan.md) | Desain | TEORI | Day 1 U2, Day 2 U5, Day 5 | - |
| 093 | [Insiden: fabric lambat karena polarisasi ECMP](093-insiden-fabric-lambat-karena-polarisasi-ecmp.md) | Insiden | RUN | UC3 | lulus |
| 094 | [Insiden: tenant bocor, deteksi dan perbaikan](094-insiden-tenant-bocor-deteksi-dan-perbaikan.md) | Insiden | RUN | UC2 | lulus |
| 095 | [Insiden InfiniBand: link degradasi dan pengurasan (drain)](095-insiden-infiniband-link-degradasi-dan-pengurasan.md) | Insiden | RUN | Day 2 U3, U4 | lulus |
| 096 | [Insiden: MTU tidak konsisten di jalur](096-insiden-mtu-tidak-konsisten-di-jalur.md) | Insiden | RUN | Day 5 Performance (MTU) | lulus |
| 097 | [Capstone Ethernet: bangun rail fabric dari nol sampai lulus verifikasi](097-capstone-ethernet-bangun-rail-fabric-dari-nol-sa.md) | Capstone | RUN | Seluruh Day 3-4, Day 1 U2 | lulus |
| 098 | [Capstone InfiniBand: runbook operasi harian](098-capstone-infiniband-runbook-operasi-harian.md) | Capstone | RUN | Day 2 seluruh | lulus |
| 099 | [Capstone cluster: dari rak sampai job berjalan (checklist end-to-end)](099-capstone-cluster-dari-rak-sampai-job-berjalan-ch.md) | Capstone | TEORI | Seluruh Day 1-5 | - |
| 100 | [Ujian akhir: 20 pertanyaan lintas topik](100-ujian-akhir-20-pertanyaan-lintas-topik.md) | Ujian | TEORI | Seluruh materi | - |

## Level 6 - Spesialis

| # | Use case | Area | Jenis | Sumber | Status |
|---|---|---|---|---|---|
| 101 | [Probabilitas marking ECN (RED)](101-probabilitas-marking-ecn-red.md) | Kongesti & lossless | CALC | Day 3 (QoS/RoCE), Day 1 U2 | lulus |
| 102 | [Kongesti tanpa ECN: paket terbuang](102-kongesti-tanpa-ecn-paket-terbuang.md) | Kongesti & lossless | RUN | Day 3 (QoS/RoCE), lab ECN | lulus |
| 103 | [ECN aktif: marking menggantikan drop](103-ecn-aktif-marking-menggantikan-drop.md) | Kongesti & lossless | RUN | Day 3 (QoS/RoCE), lab ECN | lulus |
| 104 | [Tuning ambang ECN: rendah vs tinggi](104-tuning-ambang-ecn-rendah-vs-tinggi.md) | Kongesti & lossless | RUN | Day 3 (QoS/RoCE), tuning | lulus |
| 105 | [Menghitung headroom PFC](105-menghitung-headroom-pfc.md) | Kongesti & lossless | CALC | Day 1 U2, Day 3 (PFC) | lulus |
| 106 | [Drill konfigurasi RoCE: PFC + ECN di Cumulus](106-drill-konfigurasi-roce-pfc-ecn-di-cumulus.md) | Kongesti & lossless | DRILL | Day 3 (QoS/RoCE) | - |
| 107 | [PFC: lossless vs lossy (model)](107-pfc-lossless-vs-lossy-model.md) | Kongesti & lossless | RUN | Day 3 (PFC), model | lulus |
| 108 | [Head-of-line blocking karena PFC (model)](108-head-of-line-blocking-karena-pfc-model.md) | Kongesti & lossless | RUN | Day 3 (PFC), model | lulus |
| 109 | [DCQCN konvergen ke pembagian adil (model)](109-dcqcn-konvergen-ke-pembagian-adil-model.md) | Kongesti & lossless | RUN | Day 3 (RoCE/DCQCN), model | lulus |
| 110 | [Ambang ECN menentukan kedalaman antrean (model)](110-ambang-ecn-menentukan-kedalaman-antrean-model.md) | Kongesti & lossless | RUN | Day 3 (RoCE/DCQCN), tuning | lulus |
| 111 | [Merancang jaringan lossless: ECN, PFC, atau routing adaptif?](111-merancang-jaringan-lossless-ecn-pfc-atau-routing.md) | Kongesti & lossless | TEORI | Day 3, Day 1 U2 | - |
| 112 | [All-reduce ring 4 node di atas fabric](112-all-reduce-ring-4-node-di-atas-fabric.md) | Komputasi terdistribusi | RUN | Day 1 U1-U2 (collective), lab compute | lulus |
| 113 | [Bottleneck satu link memperlambat seluruh all-reduce](113-bottleneck-satu-link-memperlambat-seluruh-all-re.md) | Komputasi terdistribusi | RUN | Day 1 U2 (collective), performa | lulus |
| 114 | [All-reduce selamat dari kegagalan uplink](114-all-reduce-selamat-dari-kegagalan-uplink.md) | Komputasi terdistribusi | RUN | Day 4 (BGP ECMP), UC1 | lulus |
| 115 | [algbw dan busbw all-reduce NCCL](115-algbw-dan-busbw-all-reduce-nccl.md) | Komputasi terdistribusi | CALC | Day 1 U1-U2 (NCCL) | lulus |
| 116 | [Drill benchmark compute: nccl-tests, ib_write_bw, dcgmi](116-drill-benchmark-compute-nccl-tests-ib-write-bw-d.md) | Komputasi terdistribusi | DRILL | Day 1 U1, Day 2 hands-on, performa | - |

## Per area

| Area | Use case |
|---|---|
| Arsitektur NCP | 001 |
| Fondasi GPU | 002 |
| Cumulus / NVUE | 003, 004, 005, 006, 007, 008, 009 |
| Routing | 010, 031 |
| InfiniBand | 011, 012, 013, 036, 037, 038, 039, 040, 064, 065, 066, 067, 068, 071, 072 |
| Storage | 014, 015 |
| MIG | 016, 041, 070 |
| BCM | 017, 043, 084, 085, 086 |
| Kubernetes | 018, 087, 088 |
| Control plane | 019 |
| Keamanan | 020, 073, 074 |
| Layer 2 | 021, 022, 023, 024, 025, 026, 027, 030 |
| Layer 2/3 | 028, 029 |
| BGP | 032, 033, 034, 035, 046, 047, 048, 049, 050, 051, 052 |
| GPU tools | 042 |
| Container | 044 |
| Performa | 045, 090 |
| VXLAN | 053, 058, 059 |
| EVPN | 054, 055, 056, 081, 082, 083 |
| Multi-tenant | 057, 080 |
| AI fabric | 060, 061, 062, 063, 076, 077, 078, 079 |
| Desain | 069, 075, 091, 092 |
| Slurm | 089 |
| Insiden | 093, 094, 095, 096 |
| Capstone | 097, 098, 099 |
| Ujian | 100 |
| Kongesti & lossless | 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111 |
| Komputasi terdistribusi | 112, 113, 114, 115, 116 |
