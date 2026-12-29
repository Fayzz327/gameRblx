# Game Design Document (GDD) — Watch Car PvP (`gameRblx`)

Dokumen acuan resmi untuk pengembangan game Roblox **battle PvP mobil modifikasi yang dikendalikan melalui Jam Tangan (Watch Car)** menggunakan arsitektur **Multi-Place Roblox (Hub Lobby + PvP Battle Arena + PvE Farming World)** berbasis Rojo + Luau (`--!strict`).

---

## 1. Visi, Core Loop & Arsitektur Multi-Place Server Roblox

- **Konsep Utama:** Pemain bertindak sebagai *Master* yang mengendalikan mobil modifikasi beraura elemen di arena PvP/PvE, dengan telemetri kendaraan ditampilkan melalui **HUD berbentuk Jam Tangan** di pojok kiri atas layar (menggantikan posisi minimap).
- **Loop Utama:**
  1. Mulai di **Hub / Main Lobby** (zona aman): beli gear/part, kelola Garasi & Fusion, putar Gacha (*Normal/Lucky Spin*), klaim Redeem Code, ambil Quest, atau istirahat di **AFK Spot**.
  2. Pilih portal/menu ke **PvP Battle Arena** (*Casual 1v1/2v2*, *Ranked*, *FFA 4–8*) **atau** masuk **PvE Farming World** sesuai tingkatan level untuk berburu **NPC Mobil Aura Jahat** (menaikkan **Level per Skill** & **Level Akun**).
  3. Rakit kombinasi part bersinergi + evolusikan elemen (`Water → Ice`, dll.) untuk naik peringkat Ranked dan membuka zona Farming tier lebih tinggi.

### Arsitektur Server Roblox (Multi-Place Experience / Universe)
1 Experience terdiri dari **3 peran Place** yang berbagi **1 `DataStore` (Profil Pemain)** dan **1 codebase Rojo** (`PlaceConfig.luau` mendeteksi `ServerRole = "Hub" | "PvPArena" | "PvEFarming"` lewat `game.PlaceId`, lengkap dengan *fallback* single-place untuk playtest lokal di Roblox Studio):

| Place / Server Role | Fungsi & Isi Map | Kapasitas & Akses |
| --- | --- | --- |
| **1. Hub / Main Lobby** *(Spawn Awal)* | Zona aman non-PvP: Toko Gear/Part, Garasi & Fusion, Mesin Gacha, Terminal Redeem Code, NPC Quest, **AFK Watch Charging Spot**, Leaderboard Ranked, & Portal/UI pilihan Mode. | ~20–30 pemain/server; spawn otomatis saat klik *Play*. |
| **2. PvP Battle Arena** *(Instanced `ReservedServer`)* | Arena *Watch Car Battle League* terisolasi untuk **PvP Casual**, **Ranked**, dan **Arena FFA (4–8 pemain)** agar fisika mobil bebas lag dari pemain Hub. Selesai match → simpan hadiah/rating → kembali ke Hub atau *Play Again*. | Antrean lintas-server via `MemoryStoreService` → teleport grup ke `ReservedServer` via `TeleportService`. |
| **3. PvE Farming World** *(Zona Bertingkat Level)* | Map khusus berburu **NPC Mobil Aura Jahat** (EXP Akun, **Level per Skill**, koin, *Evolution Core*) dengan 4 tingkatan zona terkunci **Level Pemain** (divalidasi 100% di server):<br>• **Tier 1 (Lv. 1+):** *Street Outskirts* — Minion Aura Jahat<br>• **Tier 2 (Lv. 10+):** *Neon Industrial* — Elite + Mini-Boss *(bareng milestone Lucky Spin Lv.10)*<br>• **Tier 3 (Lv. 25+):** *Corrupted Highway* — Elite Elemental (EXP Skill besar + drop Rare/Epic)<br>• **Tier 4 (Lv. 50+):** *Abyssal Citadel* — Apex Boss NPC (drop *Evolution Core* & Part Epic/Legendary) | ~8–12 pemain/server; portal/teleport wajib validasi level di server Hub maupun saat `PlayerAdded` di Place tujuan. |

> **Keamanan Data Lintas-Server:** `PlayerDataService` wajib memakai *session-locked DataStore* (`ProfileStore`) dan menyimpan + melepas lock sesi sebelum `TeleportService:TeleportAsync` agar tidak terjadi duplikasi item atau *rollback*.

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

## 3. Sistem 4 Kelas Elemen, Combine (Fusion & Reaction) & Evolve

Setiap mobil memiliki **1 Elemen Bawaan** pada slot aktifnya yang selalu dipertahankan saat mengganti part. **Es (`Ice`)** merupakan **bentuk Evolusi dari Air (`Water`)**, sehingga total terdapat **13 Elemen Unik** yang dibagi ke dalam **4 Kelas Progresi** (penamaan resmi: **`Rock`** untuk Batu, **`Leaf`** untuk Daun).

### A. Pembagian 4 Kelas Elemen

#### Kelas 1 — Starter (`Common / Uncommon` • 4 Elemen, Bebas Pilih 1 di Awal)
| Elemen | Mekanik Dodge / Gerak Khas | Efek Pertarungan | Jalur Evolusi (Tier 2 → Tier 3) |
| --- | --- | --- | --- |
| **Api (`Fire`)** | *Oil Spill & Ignite* | Dodge jatuhkan minyak; Boost/Skill membakar jadi zona api DoT. | `Fire → Blaze / Blue Flame → Inferno` |
| **Air (`Water`)** | *Hydro Surge* | Selancar gelombang cepat, dorong lawan, & beri status *Wet*. | **`Water → Ice (Ice Slide/Slow) → Absolute Zero`** |
| **Angin (`Wind`)** | *Aero Glide* | Terbang sementara melewati jebakan darat & tabrakan bawah (*capped altitude*). | `Wind → Cyclone → Skybreaker` |
| **Batu (`Rock`)** | *Submerge* | Menyelam bawah tanah (kebal serangan darat, anti-*void* collider), lalu meledak (*Knockup*). | `Rock → Obsidian / Crystal → Tectonic` |

#### Kelas 2 — Advanced (`Rare` • 4 Elemen Taktis)
| Elemen | Mekanik Dodge / Gerak Khas | Efek Pertarungan |
| --- | --- | --- |
| **Petir (`Lightning`)** | *Volt Surge* | Dash zig-zag berkecepatan tinggi di permukaan + *Chain Shock* (ganggu CD lawan). |
| **Metal (`Metal`)** | *Iron Guard* | Mode baja berat: anti-knockback + bonus damage *ramming*. |
| **Daun (`Leaf`)** | *Thorn Dash* | Menebar akar berduri (*Root/Slow*) + regenerasi tipis kondisi part/HP. |
| **Racun (`Toxic`)** | *Venom Trail* | Jejak kabut/cairan korosif yang mengikis HP (DoT) & durability *Armor*. |

#### Kelas 3 — Eclipse (`Epic` • 2 Elemen Kontras)
| Elemen | Mekanik Dodge / Gerak Khas | Efek Pertarungan |
| --- | --- | --- |
| **Bayangan (`Shadow`)** | *Phase Cloak* | Semi-transparan singkat (hitam pekat + aura abu menyala) + *Curse* (mengganggu *Shift-Lock* lawan). |
| **Cahaya (`Light`)** | *Prism Dash* | *Light-Speed Dash* lurus super cepat dengan jejak sinar + efek *Flash* (silau singkat). |

#### Kelas 4 — Cosmic / Apex (`Legendary / Mythic` • 3 Elemen Pengendali Ruang-Waktu)
| Elemen | Mekanik Dodge / Gerak Khas | Efek Pertarungan |
| --- | --- | --- |
| **Gravitasi (`Gravity`)** | *Zero-G / Gravity Well* | Mengubah bobot mobil & menarik/mengangkat lawan atau membelokkan proyektil. |
| **Waktu (`Chrono`)** | *Time Rewind* | Teleport balik ke posisi (& sebagian HP) 1,5–2 detik lalu; zona *Time Slow* melambatkan gerak & CD lawan. |
| **Dimensi (`Void`)** | *Warp Teleport* & *Twin Portal* | **Eksklusif Teleport sejati:** berpindah instan ke arah gerak/samping target *Shift-Lock* + pasang 2 portal & *Dimensional Tear*. |

> **Aturan Balance Teleport (`Void` & `Chrono`):** Wajib validasi `maxRange` + *raycast* halangan di server (anti-tembus dinding/keluar arena) serta *telegraph* visual singkat `0,25–0,35 detik` di titik muncul agar lawan tetap memiliki ruang reaksi di PvP/Ranked.

### B. Sistem Combine Elemen (Dual System)
1. **Fusion di Garasi / Jam Tangan (Hybrid Element):**
   Menggabungkan **Elemen Bawaan Mobil + Element Core ke-2** (atau elemen hasil evolusi seperti `Ice` dari `Water`) di Watch untuk membentuk elemen *Hybrid*:
   - `Fire + Rock` → **Magma** (bawah tanah + kolam lava cair)
   - `Ice (Evolved Water) + Wind` → **Blizzard** (terbang sambil menyebar badai es licin)
   - `Fire + Wind` → **Plasma / Solar** (boost super cepat berapi + tembakan energi panas)
   - `Lightning + Metal` → **Electromagnet** (tarikan magnet + setrum area)
   - `Water + Rock` → **Quicksand** (zona lumpur pengunci gerak & drift)
   - `Ice (Evolved Water) + Lightning` → **Superconductor** (drift super cepat + *Stun* singkat)
   - `Toxic + Wind` → **Venom Mist** (awan racun luas yang bergerak)
   - `Toxic + Leaf` → **Blightthorn** (akar beracun yang mengikis HP + *Root*)
   - `Fire + Shadow` → **Darkflame** (api gelap penghambat pemulihan *Core*/CD)
   - `Gravity + Void` → **Event Horizon** (tarikan vakum + ledakan dimensi)
   - `Void + Light` → **Flash Warp** (teleport instan + ledakan cahaya silau di titik muncul)
   - `Void + Chrono` → **Paradox / Spacetime** (jangkar bayangan & *swap/teleport* posisi)
   - `Chrono + Light` → **Chrono Nova** (*light-speed dash* + *Time Freeze* singkat)
2. **Elemental Reaction Live di Arena (Saat Battle):**
   Terpicu otomatis saat 2 efek/zona elemen bertemu di arena:
   - `Water (Wet) + Lightning` → **Electro-Shock** (sambaran area + stun singkat)
   - `Water (Wet) + Ice` → **Deep Freeze** (membeku lebih lama)
   - `Fire + Wind` → **Firestorm** (memperluas & mendorong zona api)
   - `Fire + Water` → **Steam Cloud** (kabut uap pemutus pandangan/*Shift-Lock*)
   - `Fire + Toxic` → **Toxic Blast** (ledakan gas beracun instan)
   - `Leaf + Water` → **Overgrowth** (akar membesar & memperpanjang *Root*)

### C. Sistem Evolusi Elemen (3 Tier)
- **Alur Tier:** **Tier 1 (Base)** → **Tier 2 (Ascended)** *(termasuk `Water → Ice`)* → **Tier 3 (Awakened)**.
- **Syarat Evolve:**
  1. **Level Skill elemen** mencapai syarat tertentu (EXP dari mengalahkan **NPC Mobil Aura Jahat** di PvE Farming World).
  2. **Evolution Core / Essence** (drop dari **Boss NPC PvE**, hadiah **Ranked**, atau drop langka dari **AFK Spot**).
- **Aturan Balance PvP:** Kenaikan stat dari *Evolve* dibatasi (*capped*) agar elemen **Starter yang sudah Evolve** mampu bersaing sehat melawan Kelas 2–4 melalui kombinasi part bersinergi & skill pemain.

---

## 4. Sistem Klasifikasi Rarity (Watch, Part, Skill, Skin), Kombinasi Part & Balance

Klasifikasi rarity berlaku untuk **Jam Tangan (Watch)**, **Part Mobil** (`Armor`, `Engine`, `Tires`, `Core`), **Skill**, dan **Skin**:
`Common` → `Uncommon` → `Rare` → `Epic` → `Legendary`.

### A. Peran Rarity Jam Tangan (*Watch*) & *Skill* (Terkontrol & Non-P2W)
- **Rarity Jam Tangan (*Watch*):** Mengubah desain & warna bezel Watch HUD + memberi bonus utilitas ringan (*capped*) tanpa merusak *Base Power Floor* part: `Common (+0%)`, `Uncommon (+5% Max Boost)`, `Rare (+8% Max Boost, +5% Ultimate Charge)`, `Epic (+10% Max Boost, +8% Ultimate Charge, buka slot Fusion)`, `Legendary (+12% Max Boost, +10% Ultimate Charge, +10% cepat Summon/Recall, efek aura bezel)`.
- **Rarity Skill vs Level Skill:** *Rarity Skill* menentukan jenis variasi efek/taktik (misal *Common* proyektil tunggal → *Epic/Legendary* proyektil bercabang/efek zona khusus), sedangkan **Level Skill** (naik dari PvE NPC Aura Jahat) meningkatkan *scaling* efektivitas hingga batas atas (*capped* di PvP Ranked agar skill pemain tetap utama).

### B. Formula Keseimbangan Part (Base Power Floor + Capped Synergy)
Tujuan: **Build bersinergi + skill pemain bisa mengalahkan build 1 tier lebih tinggi yang asal pasang, tetapi build tier rendah tidak mungkin secara tidak wajar mengalahkan build Legendary + Epic.**

- **Bobot Power Dasar per Part:**
  - `Common = 12` | `Uncommon = 16` | `Rare = 22` | `Epic = 30` | `Legendary = 44`
- **Multiplier Sinergi & Efek Kombinasi (berbasis Tag Part):**
  - **Full Synergy (tag saling cocok & selaras elemen):** hingga **`+30%` (`×1.30`)** + mengaktifkan **Efek Combo Unik** (`ComboId`):
    - `DriftFlow` *(≥3 part bertag `Drift`)*: sudut drift lebih stabil + pengisian Ultimate Gauge `+18%` saat drift.
    - `HeavyJuggernaut` *(≥3 part bertag `Heavy`)*: bonus *ramming* knockback `+20%` + tahan dorongan lawan.
    - `BurstOverdrive` *(≥3 part bertag `Burst`)*: regen energi Boost `+15%` + bonus *burst* skill pertama setelah Boost.
    - `ElementalResonance` *(≥2 part punya tag elemen sama dengan mobil)*: durasi efek/zona elemen bawaan `+20%`.
  - **Neutral:** **`1.00×`**.
  - **Conflict / Asal Pasang:** **`-15%` (`×0.85`)**, tanpa efek combo.
- **Visual Part Modular:** Bentuk 3D mobil berubah mengikuti model part yang dipasang, sedangkan **warna cahaya energi/neon part otomatis menyatu dengan elemen bawaan mobil** (*Adaptive Element Tint*, dengan opsi override di sistem Skin).

### C. Uji Kasus Keseimbangan
1. **`[Epic, Rare, Common, Common]` (Full Synergy) vs `[Epic, Epic, Epic, Epic]` (Conflict):**
   - `76 × 1.30 = 98.8` (+ Efek Combo) vs `120 × 0.85 = 102.0` → selisih ~3%, **bisa menang lewat combo & skill pemain**.
2. **`[Legendary, Epic, Epic, Rare]` (Conflict) vs `[Rare, Uncommon, Common, Common]` (Full Synergy):**
   - `126 × 0.85 = 107.1` vs `62 × 1.30 = 80.6` → tetap unggul **~33%+**, **menjaga logika kelas rarity**.

---

## 5. Sistem Slot Elemen, Gacha (Normal & Lucky Spin) & Redeem Code

### A. Sistem Slot Elemen
- **Slot 1 (Gratis di Awal):** Pemain baru bebas memilih **1 dari 4 Elemen Starter** (`Fire`, `Water`, `Wind`, `Rock`). Elemen di slot aktif bisa diganti kapan saja lewat **Gacha (Spin)**.
- **Slot 2 (Gratis via Progresi):** Terbuka gratis saat pemain mencapai **milestone Level / Misi Progresi** (memberi jalur F2P agar bisa menyimpan 2 elemen untuk ganti taktik atau *Fusion*).
- **Slot 3, 4, dst. (Robux Gamepass):** Slot penyimpanan tambahan dibeli lewat **Robux** (`MarketplaceService`).

### B. Sistem Gacha: Normal Spin vs Lucky Spin
| Jenis Spin | Cara Mendapatkan | Target Peluang (Contoh Awal) | Pity System |
| --- | --- | --- | --- |
| **Normal Spin** | Beli pakai **Koin Game** (hasil misi, PvE NPC, match PvP/FFA) & **Token Spin dari Misi/Daily** | Kelas 1 Starter `68%` • Kelas 2 Advanced `24%` • Kelas 3 Eclipse `6,5%` • Kelas 4 Cosmic `1,5%` | Garansi minimal Kelas 2 per 10 spin; garansi Kelas 3+ per 50 spin |
| **Lucky Spin** *(Boosted Odds)* | 1. **Naik Level kelipatan 10** (`Lv.10, 20, 30...`)<br>2. **Misi Khusus / Boss Achievement**<br>3. **Beli pakai Robux** (*Developer Product*)<br>4. **Redeem Code** | Kelas 2 Advanced `50%` • Kelas 3 Eclipse `35%` • Kelas 4 Cosmic `15%` *(tanpa Starter)* | Garansi minimal Kelas 3 per 5 Lucky Spin; garansi Kelas 4 per 20 Lucky Spin |

### C. Sistem Redeem Code & Kepatuhan Kebijakan Roblox
- **Redeem Code:** Kode promo/event (hadiah Lucky Spin, Koin, atau Skin terbatas) divalidasi 100% di server dan dicatat per pemain di `DataStore` agar tidak bisa diklaim ganda.
- **Kepatuhan *Paid Random Items* Roblox:**
  1. Persentase *drop rate* Normal Spin & Lucky Spin wajib ditampilkan secara terbuka di UI Gacha.
  2. Server wajib mengecek `PolicyService:GetPolicyInfoForPlayerAsync(player).ArePaidRandomItemsRestricted` untuk otomatis menyembunyikan pembelian Lucky Spin via Robux di wilayah yang dibatasi (spin gratis dari koin, misi, level, dan redeem code tetap aktif).

---

## 6. Mode Permainan, PvE Evil Aura NPC, Skill Leveling & AFK Spot

1. **PvP Casual (`PvPArena` ReservedServer):** Duel cepat (1v1 / 2v2) untuk latihan, misi harian, & koin.
2. **PvP Ranked (`PvPArena` ReservedServer):** Sistem rating/tier kompetitif + matchmaking lintas-server (`MemoryStoreService`).
3. **Arena FFA (4–8 Pemain, `PvPArena` ReservedServer):** Pertarungan bebas di arena *Battle League* (mendukung **8 titik `LaunchSpawn`** — 4 terowongan utama + 4 titik sekunder lintasan luar); pemenang adalah *last car standing* / skor eliminasi.
4. **PvE — Mobil Aura Jahat (`PvEFarming` Place, 4 Tingkatan Level):**
   - Zona bertingkat terbuka otomatis sesuai **Level Pemain** (`Tier 1 Lv.1+`, `Tier 2 Lv.10+`, `Tier 3 Lv.25+`, `Tier 4 Lv.50+`) berisi NPC bertingkat (`Minion → Elite → Boss`).
   - Mengalahkan NPC memberi **EXP Akun** (membuka Zona Farming baru, Slot 2, & Lucky Spin kelipatan level 10), **EXP per Skill**, koin gacha, serta drop Part/Evolution Core.
5. **AFK Spot (Watch Charging Zone di `Hub` Place):**
   - Zona khusus di lobby (validasi posisi di server) yang memberi roll berkala untuk koin, material evolusi, dan peluang item langka.

---

## 7. Roadmap Implementasi Teknis (Rojo / Luau Multi-Place)

- [x] **Phase 0 & 0.5 — Perencanaan, Konsep Visual, Katalog & Blockout 3D:** GDD, katalog 13 mobil Stage-1 (`Rock` & `Leaf`) + 20 part modular, serta procedural blockout & Asset Showroom.
- [x] **Phase 0.75 — Aset 3D Stage-1, Referensi Arena Anime 4 Sudut & UI Kit:** 13 `.glb` Sculta V4, map Blender + referensi 4 sudut anime Watch Car, & 5 aset GUI transparan ForgeGUI.
- [ ] **Phase 1 — Multi-Place Foundation (`PlaceConfig` / `ServerRole`), Core RC Physics, FPP/TPP, Shift-Lock, `ElementRegistry` & Watch HUD:**
  - `PlaceConfig.luau` (`Hub` / `PvPArena` / `PvEFarming` + Studio single-place fallback).
  - Custom Raycast/LinearVelocity RC car controller + auto-upright + penalti `Engine`/`Tires`/`Core`.
  - Kamera FPP/TPP (`V`) + Shift-Lock target (`Shift`) + Watch HUD bulat ringkas pojok kiri atas.
  - Fondasi `ElementRegistry` + **4 Elemen Starter** (`Fire`, `Water`, `Wind`, `Rock`) & reaksi arena dasar.
- [ ] **Phase 2 — Hub Lobby Services, Slot, Gacha (Normal/Lucky), Redeem Code, `SynergyCalculator` & Cross-Place DataStore:**
  - *Session-locked DataStore* (`ProfileStore`) aman lintas-Place untuk Slot, Inventory, Watch Rarity, Level Akun (bonus Lucky Spin kelipatan 10), Koin, & Redeem Code.
  - Toko Gear/Part, Garasi + `SynergyCalculator` (4 `ComboId`), UI Gacha + `PolicyService`, serta **Kelas 2 Advanced** (`Lightning`, `Metal`, `Leaf`, `Toxic`).
- [ ] **Phase 3 — `PvEFarming` Place (Zona Level-Gated Tier 1–4), PvE NPC Aura Jahat, Level per Skill, Misi & Evolusi (`Water → Ice`):**
  - Portal teleport Hub ↔ PvE Farming dengan validasi level server, AI NPC `Minion/Elite/Boss`, EXP per Skill, Misi, Evolusi Tier 2–3, & Fusion 13 Hybrid.
- [ ] **Phase 4 — `PvPArena` ReservedServer, `MemoryStoreService` Matchmaking, PvP Casual/Ranked & FFA (4–8 Pemain):**
  - Antrean lintas-server dari Hub, teleport grup ke `ReservedServer` (8 `LaunchSpawn`), siklus ronde, rating Ranked, & return-to-Hub.
- [ ] **Phase 5 — Kelas 3–4 (`Eclipse` & `Cosmic`), AFK Spot di Hub, Monetisasi Robux, Skin & Integrasi 3D Final:**
  - `Shadow`, `Light`, `Gravity`, `Chrono`, `Void` (server raycast + telegraph teleport), AFK Spot server-validated di Hub, `MarketplaceService`, & integrasi mesh 3D Arena Anime + Mobil final.
