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

## 3. Sistem Elemen Bawaan, Combine (Fusion & Reaction) & Evolve

Setiap mobil memiliki **1 Elemen Bawaan permanen** yang selalu dipertahankan saat mengganti part. Part mobil, *Element Core*, dan *Power Coin* berfungsi memperkuat, menggabungkan (*combine*), atau mengevolusikan elemen tersebut.

### A. 9 Elemen Dasar (Standard Elements)
| Elemen | Mekanik Dodge / Gerak Khas | Efek Pertarungan | Catatan Implementasi Roblox |
| --- | --- | --- | --- |
| **Es (Ice)** | *Ice Slide* | Jejak es licin (*Slow / Slip* pada ban lawan). | Kurangi gaya gesek lateral mobil lawan di zona es. |
| **Api (Fire)** | *Oil Spill & Ignite* | Dodge jatuhkan minyak; Boost/Skill Api membakar jadi zona api DoT. | Transisi zona `Oil -> Burning` divalidasi di server. |
| **Angin (Wind)** | *Aero Glide* | Terbang sementara melewati jebakan darat & tabrakan bawah. | Batasi durasi & `maxAltitude` agar tidak keluar map. |
| **Batu (Earth)** | *Submerge* | Menyelam bawah tanah (kebal serangan darat), lalu meledak ke atas (*Knockup*). | Mesh ditenggelamkan + `CollisionGroup`; collider tetap di lantai (anti-*void*). |
| **Petir (Lightning)** | *Volt Surge* | Dash zig-zag berkecepatan tinggi + *Chain Shock* (ganggu CD lawan). | Gerakan dash cepat di permukaan (bukan teleport) agar tidak tumpang tindih dengan *Void*. |
| **Air (Water)** | *Hydro Surge* | Selancar gelombang cepat, dorong lawan, & beri status *Wet*. | Status *Wet* memicu reaksi ekstra dengan Es/Petir. |
| **Metal (Steel)** | *Iron Guard* | Mode baja berat: anti-knockback + bonus damage *ramming*. | Tambah massa efektif sementara & reduksi impulse masuk. |
| **Racun (Toxic)** | *Venom Trail* | Jejak kabut/cairan korosif yang mengikis HP (DoT) & durability *Armor*. | Tick damage berkala di server (maks stack dibatasi). |
| **Alam (Nature)** | *Vine Grapple / Thorn Dash* | Menebar akar berduri (*Root/Slow*) + regenerasi tipis kondisi part/HP. | Area akar mengikat kecepatan lawan singkat. |

### B. 5 Elemen Khusus (Special Elements — Rare / Boss / Event Unlock)
| Elemen Khusus | Mekanik Dodge / Gerak Khas | Efek Pertarungan |
| --- | --- | --- |
| **Bayangan (Shadow)** | *Phase Cloak* | Semi-transparan singkat + efek *Curse* (memutus/mengganggu *Shift-Lock* lawan). |
| **Cahaya (Light)** | *Prism Dash* | *Light-Speed Dash* lurus super cepat dengan jejak sinar + efek *Flash* (silau singkat). |
| **Gravitasi (Gravity)** | *Zero-G / Gravity Well* | Mengubah bobot mobil & menarik/mengangkat lawan atau membelokkan proyektil. |
| **Waktu (Chrono)** | *Time Rewind* | Teleport balik ke posisi (& sebagian HP) 1,5–2 detik lalu; zona *Time Slow* melambatkan gerak & CD lawan. |
| **Dimensi (Void)** | *Warp Teleport* & *Twin Portal* | **Eksklusif Teleport sejati:** berpindah instan ke arah gerak/samping target *Shift-Lock* + pasang 2 portal di arena & *Dimensional Tear* (merusak *Armor*). |

> **Aturan Balance Teleport (`Void` & `Chrono`):** Wajib validasi `maxRange` + *raycast* halangan di server (anti-tembus dinding/keluar arena) serta *telegraph* visual singkat `0,25–0,35 detik` di titik muncul agar lawan tetap memiliki ruang reaksi di PvP/Ranked.

### C. Sistem Combine Elemen (Dual System)
1. **Fusion di Garasi / Jam Tangan (Hybrid Element):**
   Menggabungkan **Elemen Bawaan Mobil + Element Core ke-2** di Watch untuk membentuk elemen *Hybrid* (butuh material fusion dari PvE/Ranked/AFK Spot agar balance rarity terjaga):
   - `Api + Batu` → **Magma** (bawah tanah + kolam lava cair)
   - `Es + Angin` → **Blizzard** (terbang sambil menyebar badai es licin)
   - `Api + Angin` → **Plasma / Solar** (boost super cepat berapi + tembakan energi panas)
   - `Petir + Metal` → **Electromagnet** (tarikan magnet + setrum area)
   - `Air + Batu` → **Quicksand** (zona lumpur pengunci gerak & drift)
   - `Es + Petir` → **Superconductor** (drift super cepat + *Stun* singkat)
   - `Racun + Angin` → **Venom Mist** (awan racun luas yang bergerak)
   - `Racun + Alam` → **Blightthorn** (akar beracun yang mengikis HP + *Root*)
   - `Api + Bayangan` → **Darkflame** (api ungu yang menghambat pemulihan *Core*/CD)
   - `Gravitasi + Dimensi` → **Event Horizon** (tarikan vakum + ledakan dimensi)
   - `Dimensi + Cahaya` → **Flash Warp** (teleport instan + ledakan cahaya silau di titik muncul)
   - `Dimensi + Waktu` → **Paradox / Spacetime** (menaruh jangkar bayangan & bisa *swap/teleport* posisi)
   - `Waktu + Cahaya` → **Chrono Nova** (*light-speed dash* + *Time Freeze* singkat)
2. **Elemental Reaction Live di Arena (Saat Battle):**
   Terpicu otomatis saat 2 efek/zona elemen bertemu di arena (dari 1 pemain maupun antar pemain di FFA/2v2):
   - `Air (Wet) + Petir` → **Electro-Shock** (sambaran area + stun singkat)
   - `Air (Wet) + Es` → **Deep Freeze** (membeku lebih lama)
   - `Api + Angin` → **Firestorm** (memperluas & mendorong zona api)
   - `Api + Air` → **Steam Cloud** (kabut uap pemutus pandangan/*Shift-Lock*)
   - `Api + Racun` → **Toxic Blast** (ledakan gas beracun instan)
   - `Alam + Air` → **Overgrowth** (akar membesar & memperpanjang *Root*)

### D. Sistem Evolusi Elemen (3 Tier)
- **Alur Tier:** **Tier 1 (Base)** → **Tier 2 (Ascended)** → **Tier 3 (Awakened)** (contoh: `Api → Blaze → Inferno`, `Es → Frost → Absolute Zero`, `Petir → Volt → Railstorm`).
- **Syarat Evolve:**
  1. **Level Skill elemen** mencapai syarat tertentu (diperoleh dari mengalahkan **NPC Mobil Aura Jahat**).
  2. **Evolution Core / Essence** (drop dari **Boss NPC PvE**, hadiah **Ranked**, atau drop langka dari **AFK Spot**).
- **Aturan Balance PvP:** Kenaikan stat dari *Evolve* dibatasi (*capped*)—keunggulan utama berupa variasi mekanik taktis baru, **Awakened Power Coin (Ultimate)**, dan upgrade visual aura/layar jam tangan agar tetap adil terhadap sistem rarity & skill pemain.

### E. Arsitektur Data-Driven & Rilis Bertahap
- Seluruh elemen dikelola lewat **`ElementRegistry`** modular (komponen reusable: *Movement/Dodge*, *HazardZone*, *Projectile*, *StatusEffect*, *ReactionTable*, *FusionRecipes*, *EvolutionTree*).
- **Gelombang 1 (Phase 1):** Fondasi `ElementRegistry` + 4 elemen inti (`Es`, `Api`, `Angin`, `Batu`) + reaksi arena dasar.
- **Gelombang 2 (Phase 2–3):** Tambah 5 elemen dasar lainnya (`Petir`, `Air`, `Metal`, `Racun`, `Alam`) + sistem **Fusion & Reaction** lengkap.
- **Gelombang 3 (Phase 3–5):** Tambah 5 **Elemen Khusus** (`Shadow`, `Light`, `Gravity`, `Chrono`, `Void`) + **Evolusi Tier 2–3** terhubung ke Boss NPC & AFK Spot.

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
- [ ] **Phase 1 — Core RC Physics, FPP/TPP, Shift-Lock, `ElementRegistry` & Watch HUD (Roblox):**
  - Custom Raycast/LinearVelocity RC car controller + auto-upright.
  - Sistem kamera FPP/TPP (`V`) + Shift-Lock target (`Shift`) di client.
  - Watch HUD pojok kiri atas (`ScreenGui` compact) + sistem kerusakan 4 bagian mobil.
  - Fondasi modular `ElementRegistry` + 4 elemen inti (*Es*, *Api*, *Angin*, *Batu*) & reaksi arena dasar.
- [ ] **Phase 2 — Sistem Rarity, Part Synergy Engine, Ekspansi Elemen & DataStore:**
  - Data katalog part/watch/skill/skin + kalkulator sinergi & combo (`SynergyCalculator`).
  - Ekspansi 5 elemen dasar lainnya (*Petir*, *Air*, *Metal*, *Racun*, *Alam*) + sistem **Fusion & Reaction**.
  - UI Garasi & penyimpanan data aman berbasis *session-locking*.
- [ ] **Phase 3 — PvE Mobil Aura Jahat (NPC), Level per Skill & Evolusi Elemen:**
  - AI mobil NPC bertingkat + Boss NPC, sistem EXP per skill, drop tabel server, & **Evolusi Tier 2–3**.
- [ ] **Phase 4 — Mode PvP Casual, Ranked & Arena FFA (4–8 Pemain):**
  - Matchmaking, state ronde FFA/Duel, rating Ranked, & leaderboard.
- [ ] **Phase 5 — 5 Elemen Khusus, AFK Spot, Skin & Polish:**
  - 5 Elemen Khusus (*Shadow*, *Light*, *Gravity*, *Chrono*, *Void*), zona AFK server-validated (drop item langka & Evolution Core), kosmetik skin jam/mobil, VFX/SFX, & integrasi model 3D Roblox Studio.
