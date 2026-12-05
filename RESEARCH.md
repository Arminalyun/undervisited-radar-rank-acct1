# RESEARCH — Undervisited Radar (acct1)

## 1. Board: BLIND — top 1-2-3 tidak bisa dipelajari
Bounty ini blind. Leaderboard API mengembalikan `entries: []`, `/rounds/board` = `"hidden"`,
round 1 sudah dinilai dengan field 6.338 entri tapi skor/handle/repo pemenang TIDAK terlihat
(verifikasi parent: quota + rounds, 5 Des 18:50 WIB). **Tidak ada klaim tentang top 3.**
Sebagai gantinya dipakai "mock-judge" internal: baseline yang RULES.txt sebut sebagai
"programs written to be wrong" — lihat VALIDATION.md.

## 2. Data: 12 practice snapshot (p01–p12) + ex1
Tiap snapshot 269–337 game, ~2/3 eligible (visits < 25.000). Breakout = eligible yang
mencapai 100.000 total visits dalam 30 hari sesudah snapshot. Total eligible 2.325 game,
68 breakout (base rate 2,9%). Jenis minggu di practice: quiet p01(2), p02(2), p03(3),
p05(4); normal p04(5), p06(7); viral p07(15), p08(14), p09(16); tanpa-breakout p10–p12(0).

## 3. Pendekatan terkait yang ditemukan (IDE saja — TIDAK ada code yang dicopy)
- **MARPLA Analytics Signal 0–100** (marpla-analytics.com/en/guide/scouting/opportunity):
  skor dari blok pertumbuhan 1h/24h/7d + densitas CCU/visits + peak/age + gain
  favorites/votes, dengan **PENALTI SPIKE eksplisit** (kalau spike, blok 15 poin pertama
  nol + dikurangi 15 lagi). Adaptasi: penalti spike kami pakai `max(0, log(jump)-log(3))`
  dengan jump = max(3 hari terakhir) / median(hari-hari sebelumnya); spike hanya
  dihitung kalau ada baseline nyata (game punya >= 7 hari data dan median baseline >= 50).
  Tidak ada CCU di snapshot ini — diganti level kunjungan robust (median 5 hari terakhir).
- **roblox-hit-evaluator (kennyzir)**: pisahkan FAKTA dari FORECAST, audit jejak.
  Adaptasi: skor kami hanya memakai sinyal yang terukur di snapshot (lintasan, level,
  favorites share, lama sesi, umur) dan TIDAK memakai nama/creator/id/tanggal
  (RULES: ketiganya acak, tanpa sinyal). Setiap klaim diuji di held-out, bukan di narasi.
- **Paper IJAIM 2025**: Gradient Boosting terbaik untuk prediksi popularitas Roblox;
  fitur kunci likes, game age, visits. Adaptasi: kami TIDAK memakai GBM — dengan hanya
  68 label positif, GBM/logistic regression overfit (diuji: logistic regression held-out
  B->A hanya 8 poin vs 24 poin untuk skor linear hand-tuned). Fitur kuncinya dipakai
  dalam bentuk sederhana: favorites share, umur rilis, level visits.

## 4. Temuan kunci dari data (semua diverifikasi di 12 practice snapshot)
- **Spike 1–2 hari adalah jebakan utama.** Game spike punya slope log-linear 0,25–0,40
  dan level ribuan/hari tapi fut 30 hari cuma 4–16 ribu. Ciri spike: satu hari
  >> tetangganya (mis. [~400/hari × 12, 10853, 4178]); breakout sejati naik MULUS
  (mis. [625 … 1634] tanpa satu hari dominan). Median 5 hari terakhir (bukan rata-rata)
  adalah estimator level yang tahan spike.
- **Level mentah (last3) menyesatkan; pertumbuhan RELATIF yang bicara.** Top-5
  berdasarkan last3 hampir tidak pernah berisi breakout (0–1 per minggu). Median
  slope3 breakout 0,43 vs non-breakout −0,01; slope log-linear median 0,16 vs 0,00.
- **Breakout butuh slope di sweet spot + level cukup.** Rate breakout tertinggi di
  slope log-linear [0,15, 0,25) & last3 >= 500/hari: 22%; slope [0,08, 0,15) &
  last3 >= 500: 17%. Slope negatif hampir tidak pernah breakout (0,3–0,6%).
- **Game baru (umur <= 4 hari) berisiko tinggi.** 25% breakout berumur <= 4 hari,
  tapi sinyal dari 1–4 hari data sangat noisy; penalti spike tanpa baseline justru
  mengeluarkan mereka dari top rank — dan itu TERBUKTI lebih baik (v4 = 60 poin dev
  vs v5 yang memasukkan mereka = 28 poin). Game baru hanya masuk lewat cap penalti 1,0.
- **16/68 breakout "datar" di snapshot** (last3/hari < 10% dari kebutuhan/hari) —
  tidak terprediksi dari data apa pun; diterima sebagai miss.
- **Deteksi jenis minggu BERSIH lewat median established games** (visits >= 25.000,
  rasio last3/first3): tanpa-breakout 0,755–0,792; quiet/normal 0,888–1,023;
  viral 1,331–1,345. Ambang 0,84 ( + syarat plat < 1,08) dan 1,20 punya margin lebar
  di kedua sisi. Ini yang memutuskan list KOSONG vs 10 vs 3.
- **Nama, creator, id, tanggal = tanpa sinyal** (acak, per RULES).
