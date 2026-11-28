# Lab InfiniBand: simulator subnet manager

**Materi:** Day 2 Unit 1-5 dan hands-on (Practice 1-5). Simulator ini menjalankan **ibsim** (fabric palsu) + **OpenSM** + `infiniband-diags` dengan topologi fat-tree rail-optimized ala NCP: 4 server `dgx01-04` masing-masing 4 HCA (`mlx5_0..3`, satu HCA per rail ke satu leaf), 4 leaf, 2 spine, dan `ufm01` yang menjalankan SM.

```bash
make ib-up                       # tunggu ~10 detik
make ib-shell                    # shell sebagai "dgx01 mlx5_0"
make ib-shell NODE="dgx02 mlx5_1"
make verify P=ib
```
Di dalam shell, tool berjalan seolah-olah di node itu. Tanpa shell: `docker exec ncp-ibsim ibhost "dgx01 mlx5_0" ibstat`.

## Latihan (setara hands-on materi)
1. **Identifikasi** (P1): `ibstat` (LID, SM lid, state), `ibhosts`, `ibswitches`.
2. **Physical/link** (P2): `iblinkinfo | head -20`, `ibportstate 2 1`, lalu `perfquery 2 1` (counter port 1 leaf01, LID 2).
3. **Subnet manager** (P4): `sminfo`, `saquery -s`, `ibroute 2` (Linear Forwarding Table leaf01).
4. **Routing dan topologi** (P5): `ibtracert 5 8` (jalur LID 5 ke LID 8: leaf -> spine -> leaf karena beda rail), bandingkan `ibtracert 5 12` (dgx02 mlx5_0 ada di leaf yang sama, tanpa spine; LID bisa dicek dengan `iblinkinfo`).
5. **Routing engine:** `docker rm -f ncp-ibsim; docker run -d --name ncp-ibsim -e IB_ROUTING=updn ncp-lab/ibsim`, lalu bandingkan `ibroute`. Default: `ftree,updn`.
6. **Partisi (PKEY):** edit `/etc/opensm/partitions.conf` di container (contoh tenant: `tenant_a=0x0002, ipoib : <portguid>=full, ...;`) lalu `pkill -HUP opensm`. Pelajari formatnya; penegakan PKEY **tidak** disimulasikan.

## Batasan simulator (jujur)
- Ada: discovery, LID/GUID, forwarding table, counter dasar, failover logika SM.
- Tidak ada: RDMA (`ib_write_bw/lat`), `ibping` antar-host (butuh server ping di HCA), `smpquery pkey`, kueri PKey tabel ke SA, `ibdiagnet`, UFM, kecepatan link nyata (ditampilkan 2.5 Gbps).
- Kecepatan 100% simulasi; jangan gunakan hasil untuk sizing.
