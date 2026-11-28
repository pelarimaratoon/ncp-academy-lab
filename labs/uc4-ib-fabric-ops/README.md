# UC4: Operasi fabric InfiniBand (failover SM dan troubleshooting)

**Skenario:** satu uplink leaf-spine putus. Apakah SM mengalihkan rute? Bagaimana menemukan link bermasalah dari counter? Memakai simulator `ibsim` + OpenSM ([labs/ib-sim](../ib-sim/README.md)).

## Jalankan (butuh `make ib-up`)
```bash
make uc UC=4 A=run       # distribusi LFT leaf01: berapa tujuan per port uplink
make uc UC=4 A=break     # Unlink leaf01[21] + sweep SM; tampilkan jalur baru
make uc UC=4 A=restore   # ReLink dan sweep
make verify P=uc4        # seluruh skenario otomatis
```

## Eksperimen
1. **Sebelum:** `A=run` -> sekitar `{21: 7, 22: 10, ...}` (tujuan remote terbagi ke dua uplink).
2. **Putus:** `A=break` -> port 21 hilang, semua 17 tujuan lewat port 22; `ibtracert 5 8` kini melewati `spine02`.
3. **Cari link bermasalah (drill):**
   ```bash
   docker exec ncp-ibsim ibsim-cmd PerformanceSet '"leaf01"[1]' PortCounters.SymbolErrorCounter=5000
   make ib-shell          # lalu: perfquery 2 1   (SymbolErrorCounter naik)
   ```
   Di cluster nyata counter seperti SymbolError, LinkDowned, dan XmitDiscards adalah petunjuk pertama kabel/transceiver buruk.
4. **Routing engine:** jalankan ulang simulator dengan `docker rm -f ncp-ibsim; docker run -d --name ncp-ibsim -e IB_ROUTING=updn ncp-lab/ibsim` lalu bandingkan distribusi LFT dengan `ftree`.
5. SM disapu ulang dengan `pkill -HUP opensm` di lab ini (sweep periodik dimatikan); di cluster nyata SM menerima trap dan menyapu otomatis.

## Batas
Simulasi subnet management saja: tidak ada RDMA, penegakan PKEY, ibdiagnet, atau UFM.
