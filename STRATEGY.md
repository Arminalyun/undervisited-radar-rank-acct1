# STRATEGY — Undervisited Radar (acct1)

## Ringkas
Skor linear atas fitur ROBUST (median, bukan rata-rata) + deteksi jenis minggu
dari drift platform + kebijakan panjang list per jenis minggu. Dipilih karena
menang held-out melawan logistic regression dan regression ranker (lihat VALIDATION.md).

## Fitur per game (hanya game visits < 25.000)
- `r5` = median 5 hari terakhir (tahan spike 1–2 hari).
- `rprev` = median 5 hari sebelum itu (hari ke-6 s.d. ke-10 dari akhir).
- `growth` = log((r5+20)/(rprev+20)), di-clip [-1, 1].
- `lvl` = log1p(r5 / need_day), need_day = (100.000 − visits)/30, di-cap 2.
- `sess` = clip((avg_session_min − 13)/8, −1, 1,5).
- `jump` = max(3 hari terakhir) / median(hari-hari sebelum 3 hari terakhir).
- `spike_pen` = max(0, log(jump) − log(3)); game baru (<= 4 hari data) penaltinya
  di-cap 1,0 dan growth-nya di-cap 0,5 (sinyal 1–4 hari tidak bisa dipercaya penuh).
- `favshare` dan `young` diuji di grid — bobot optimalnya 0, jadi TIDAK dipakai
  di skor final (favshare dan umur sudah tercermin lewat growth/level).
- `fade` = hari terakhir / median hari-hari nonzero dalam 5 hari terakhir.
  Spike yang sudah lewat memompa median r5 sementara hari terakhirnya sudah
  jatuh (fade 0,3–0,6); game yang tumbuh mulus duduk di ~1,0–2,0. Di practice:
  fade < 0,9 hanya berisi 1 breakout dari 617 game. Untuk game 1–2 hari,
  median hari aktifnya adalah harinya sendiri, jadi fade netral (1,0).

## Skor final
```
score = 1.5 * growth + 2.5 * lvl + 0.25 * sess - 1.0 * spike_pen
        - 2.0 * max(0, log(0.9 / fade))            jika fade < 0.9
        + 1.0 * min(log(fade / 1.1), 1.0)          jika fade > 1.1
```
Penalti fade dan bonus rise (V2) adalah perbaikan utama atas V1: puncak-puncak
spike yang memudar selama ini menduduki peringkat teratas di p01/p04/p07/p09
(median r5 mereka mengandung ekor peluruhan spike, sementara hari terakhirnya
sudah runtuh — spike_pen lama tidak menangkapnya karena puncaknya 4–6 hari
lalu, di luar jendela 3 hari terakhir). Bonus rise di-cap log 1,0 supaya
game dengan baseline kecil tidak meledakkan skor (versi signed tanpa cap
runtuh ke 28 poin). Bobot level naik 2,0 -> 2,5 HANYA bersama fade/rise;
tanpa keduanya level 2,5 saja justru menurunkan dev ke 52.

## Deteksi jenis minggu (dari snapshot itu sendiri)
- `est_med` = median rasio last3/first3 atas game mapan (visits >= 25.000).
- `plat` = (rata-rata total harian platform 3 hari terakhir) /
  (rata-rata total harian platform 3 hari pertama).
- `est_med < 0,84 DAN plat < 1,08` -> minggu tanpa-breakout.
- `est_med > 1,20` -> viral.
- Selain itu -> quiet/normal (tidak dibedakan — datanya tumpang tindih).

## Kebijakan panjang list
- Tanpa-breakout -> `[]` (list kosong skor 1; pick apa pun skor 0).
- Viral -> 10 pick teratas (ada 11–18 breakout; pick salah di bawah murah karena
  penyebut ter-cap di 10; list kosong di minggu breakout skor 0).
- Quiet/normal -> 3 pick teratas (DCG: 1 pick benar di rank 1 saja sudah 0,61;
  pick ke-4+ yang salah menekan skor di bawah bar 0,4).
- Tanpa cutoff skor: di minggu breakout, pick salah sekalipun skornya 0 — sama
  seperti list kosong — jadi tidak ada alasan mengosongkan list.

## Yang TIDAK dipakai
- Nama, creator, id, tanggal snapshot (acak, tanpa sinyal).
- Rata-rata / max harian mentah (didominasi spike).
- Logistic regression / gradient boosting (overfit: 68 label positif).
- Game baru sebagai andalan (hanya lewat cap penalti; 25% breakout berumur <= 4
  hari diterima sebagai sebagian miss).
