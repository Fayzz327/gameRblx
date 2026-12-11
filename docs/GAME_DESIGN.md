# Game Design Document (GDD) — Watch Car PvP (`gameRblx`)

Dokumen acuan resmi untuk pengembangan game Roblox **battle PvP mobil modifikasi yang dikendalikan melalui Jam Tangan (Watch Car)** menggunakan arsitektur Rojo + Luau.

---

## 1. Visi & Core Loop

- **Konsep Utama:** Pemain bertindak sebagai *Master* yang mengendalikan mobil modifikasi beraura elemen di arena PvP/PvE, dengan telemetri kendaraan ditampilkan melalui **HUD berbentuk Jam Tangan** di pojok kiri atas layar (menggantikan posisi minimap).
- **Loop Utama:**
  1. Pasang **Jam Tangan**, **4 Part Mobil**, **Skill**, dan **Skin** di Garasi.
  2. Bertarung di **PvP Casual / Ranked / Arena FFA (4–8 pemain)** atau berburu **NPC Mobil Aura Jahat (PvE)** untuk menaikkan **Level per Skill** & mencari material.
  3. Gunakan **AFK Spot** di lobby saat istirahat untuk peluang mendapatkan item langka secara berkala.
  4. Rakit kombinasi part bersinergi untuk memaksimalkan elemen bawaan mobil dan naik peringkat.

---

## 2. Kamera, Kontrol & Watch HUD (Simple & Clean)

### A. Kamera & Targeting (Gaya Roblox PvP)
- **Switch FPP / TPP (`V` / tombol toggle):**
  - **TPP (Default):** Kamera mengikuti dari belakang mobil secara halus (*spring damping*).
  - **FPP:** Sudut pandang kap depan/kokpit mobil.
- **Shift-Lock Target (`Shift` / tombol Lock):**
  - Mengunci target musuh/NPC terdekat dengan indikator reticle 3D.
  - Saat terkunci, kamera mengikuti target sehingga `W/S` dipakai untuk maju/mundur terhadap lawan, `A/D` untuk *orbit/drift* menyamping, dan skill tembakan mengarah akurat ke target.

### B. Desain Watch HUD Pojok Kiri Atas (Ringkas, Tidak Menutupi Layar)
- **Posisi & Ukuran:** Pojok kiri atas (`AnchorPoint (0, 0)`, margin `14px`), ukuran ringkas setara minimap (`~110–130px` di PC, `~92–104px` di Mobile) tanpa kotak panel besar di bawahnya.
- **Tampilan Bersih (Minimalist Circular Dial):**
  - **Bezel luar tipis:** Warna mengikuti **Rarity / Skin Jam Tangan**.
  - **Arc Kiri & Kanan:** HP Mobil (hijau → kuning → merah) dan Energi Boost (cyan).
  - **Ring Dalam Tipis:** Power Gauge Ultimate (`0–100%`, menyala saat penuh).
  - **Tengah Dial:** Siluet top-down 4 bagian mobil (`Armor`, `Engine`, `Core`, `Tires`) berwarna dinamis sesuai kerusakan + angka HP ringkas & ikon elemen.
- **Pemisahan Elemen UI agar Layar Lega:**
  - **Skill CD, Level Skill, & Ultimate:** Diletakkan pada **Hotbar PvP di bagian bawah layar** (ikon ringkas + angka CD).
  - **Damage & Status Efek:** Muncul sebagai *floating text* (`BillboardGui`) langsung di atas mobil target, bukan kotak log permanen.
  - **Notifikasi Kerusakan Part:** Hanya muncul ikon peringatan kecil saat ada part di bawah `70%`.

### C. Sistem Kerusakan Mobil (4 Bagian)
| Bagian | Kondisi Kuning (`30–69%`) | Kondisi Merah (`<30%`) | Efek Visual |
| --- | --- | --- | --- |
| **Armor** | Damage masuk `+20%` | Damage masuk `+40%` | Percikan benturan |
| **Engine** | Top speed `-15%` | Top speed `-30%` | Asap dari kap/knalpot |
| **Tires** | Grip berkurang (lebih licin) | Sangat licin saat belok | Gesekan/percikan roda |
| **Core** | Pemulihan CD skill `-20%` | Pemulihan CD skill `-35%` | Aura elemen berkedip |

---

## 3. Sistem 4 Elemen Bawaan Mobil

Setiap mobil memiliki **1 Elemen Bawaan permanen** yang selalu dipertahankan saat mengganti part. Kombinasi part berfungsi memperkuat atau memicu efek tambahan dari elemen tersebut.

| Elemen | Mekanik Dodge / Gerak Khas | Efek Pertarungan | Catatan Implementasi Roblox |
| --- | --- | --- | --- |
| **Es (Ice)** | *Ice Slide / Drift* | Meninggalkan zona es licin yang membuat lawan kehilangan traksi (*slip*) & melambat. | Kurangi gaya gesek lateral (*lateral damping*) mobil lawan saat berada di zona es. |
| **Api (Fire)** | *Oil Spill & Ignite* | Dodge menjatuhkan minyak; Boost/Skill Api membakar minyak menjadi zona api DoT / ledakan. | Transisi state zona `Oil -> Burning` divalidasi di server. |
| **Angin (Wind)** | *Aero Glide* (Terbang Sementara) | Melayang singkat di atas arena untuk melewati jebakan darat & tabrakan bawah. | Batasi durasi & `maxAltitude` agar tidak bisa keluar map. |
| **Batu (Earth)** | *Submerge* (Masuk Tanah) | Menyelam ke bawah permukaan (kebal serangan darat), lalu muncul dengan hentakan AoE (*knockback*). | Mesh ditenggelamkan secara visual + `CollisionGroup` khusus; collider tetap di lantai agar tidak jatuh ke *void*. |

---

## 4. Sistem Klasifikasi Rarity, Kombinasi Part & Balance

Klasifikasi rarity berlaku untuk **Jam Tangan**, **Part Mobil** (`Chassis/Armor`, `Engine`, `Tires`, `Core`), **Skill**, dan **Skin**:
`Common` → `Uncommon` → `Rare` → `Epic` → `Legendary`.

### Formula Keseimbangan (Base Power Floor + Capped Synergy)
Tujuan: **Build bersinergi + skill pemain bisa mengalahkan build 1 tier lebih tinggi yang asal pasang, tetapi build tier rendah tidak mungkin secara tidak wajar mengalahkan build Legendary + Epic.**

- **Bobot Power Dasar per Part:**
  - `Common = 12` | `Uncommon = 16` | `Rare = 22` | `Epic = 30` | `Legendary = 44`
- **Multiplier Sinergi & Efek Kombinasi (berbasis Tag Part):**
  - **Full Synergy (tag saling cocok & selaras elemen):** hingga **`+30%` (`×1.30`)** + mengaktifkan **Efek Combo Unik** (mis. *Drift + Cryo* memperluas jejak es & menambah *Freeze*).
  - **Neutral:** **`1.00×`**.
  - **Conflict / Asal Pasang:** **`-15%` (`×0.85`)**, tanpa efek combo.

### Uji Kasus Keseimbangan
1. **`[Epic, Rare, Common, Common]` (Full Synergy) vs `[Epic, Epic, Epic, Epic]` (Conflict):**
   - `76 × 1.30 = 98.8` (+ Efek Combo) vs `120 × 0.85 = 102.0` → selisih ~3%, **bisa menang lewat combo & skill pemain**.
2. **`[Legendary, Epic, Epic, Rare]` (Conflict) vs `[Rare, Uncommon, Common, Common]` (Full Synergy):**
   - `126 × 0.85 = 107.1` vs `62 × 1.30 = 80.6` → tetap unggul **~33%+**, **menjaga logika kelas rarity**.

---

## 5. Mode Permainan, PvE Evil Aura NPC, Skill Leveling & AFK Spot

1. **PvP Casual:** Duel cepat (1v1 / 2v2) untuk latihan & reward harian.
2. **PvP Ranked:** Sistem rating/tier kompetitif + matchmaking seimbang.
3. **Arena FFA (4–8 Pemain):** Pertarungan bebas di arena besar; pemenang ditentukan oleh last car standing / skor eliminasi.
4. **PvE — Mobil Aura Jahat (NPC) & Level per Skill:**
   - NPC mobil beraura jahat tersebar dalam beberapa tier level & kekuatan (Minion → Elite → Boss).
   - Mengalahkan NPC memberi **EXP khusus ke Skill yang dipakai/terpasang** (level terpisah per skill) serta peluang drop part/material.
   - Kenaikan level skill memberi peningkatan terukur (pengurangan CD kecil / bonus damage & durasi terbatas) dengan level cap yang seimbang.
5. **AFK Spot (Watch Charging Zone):**
   - Zona khusus di lobby; selama pemain berada di zona tersebut (divalidasi server), timer berjalan berkala untuk roll hadiah & peluang item langka.

---

## 6. Roadmap Implementasi Teknis (Rojo / Luau)

- [x] **Phase 0 — Perencanaan & Blueprint:** Finalisasi GDD (`docs/GAME_DESIGN.md`), desain Watch HUD compact, dan sinkronisasi roadmap.
- [ ] **Phase 1 — Core RC Physics, Kamera FPP/TPP, Shift-Lock & Watch HUD (Roblox):**
  - Custom Raycast/LinearVelocity RC car controller + auto-upright.
  - Sistem kamera FPP/TPP + Shift-Lock target di client.
  - Watch HUD pojok kiri atas (`ScreenGui` compact) + sistem kerusakan 4 bagian mobil.
  - Implementasi 4 elemen bawaan (*Ice*, *Fire*, *Wind*, *Earth*) di server & client.
- [ ] **Phase 2 — Sistem Rarity, Part Synergy Engine & DataStore:**
  - Data katalog part/watch/skill/skin + kalkulator sinergi & combo (`SynergyCalculator`).
  - UI Garasi & penyimpanan data aman berbasis *session-locking*.
- [ ] **Phase 3 — PvE Mobil Aura Jahat (NPC) & Level per Skill:**
  - AI mobil NPC bertingkat, spawner aura jahat, sistem EXP per skill, & drop tabel server.
- [ ] **Phase 4 — Mode PvP Casual, Ranked & Arena FFA (4–8 Pemain):**
  - Matchmaking, state ronde FFA/Duel, rating Ranked, & leaderboard.
- [ ] **Phase 5 — AFK Spot, Skin & Polish:**
  - Zona AFK server-validated, kosmetik skin jam/mobil, VFX/SFX, & integrasi model 3D Roblox Studio.
