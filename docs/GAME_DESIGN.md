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

## 3. Sistem 4 Kelas Elemen, Combine (Fusion & Reaction) & Evolve

Setiap mobil memiliki **1 Elemen Bawaan** pada slot aktifnya yang selalu dipertahankan saat mengganti part. **Es (`Ice`)** merupakan **bentuk Evolusi dari Air (`Water`)**, sehingga total terdapat **13 Elemen Unik** yang dibagi ke dalam **4 Kelas Progresi**.

### A. Pembagian 4 Kelas Elemen

#### Kelas 1 — Starter (`Common / Uncommon` • 4 Elemen, Bebas Pilih 1 di Awal)
| Elemen | Mekanik Dodge / Gerak Khas | Efek Pertarungan | Jalur Evolusi (Tier 2 → Tier 3) |
| --- | --- | --- | --- |
| **Api (`Fire`)** | *Oil Spill & Ignite* | Dodge jatuhkan minyak; Boost/Skill membakar jadi zona api DoT. | `Fire → Blaze / Blue Flame → Inferno` |
| **Air (`Water`)** | *Hydro Surge* | Selancar gelombang cepat, dorong lawan, & beri status *Wet*. | **`Water → Ice (Ice Slide/Slow) → Absolute Zero`** |
| **Angin (`Wind`)** | *Aero Glide* | Terbang sementara melewati jebakan darat & tabrakan bawah (*capped altitude*). | `Wind → Cyclone → Skybreaker` |
| **Batu (`Earth`)** | *Submerge* | Menyelam bawah tanah (kebal serangan darat, anti-*void* collider), lalu meledak (*Knockup*). | `Earth → Obsidian / Crystal → Tectonic` |

#### Kelas 2 — Advanced (`Rare` • 4 Elemen Taktis)
| Elemen | Mekanik Dodge / Gerak Khas | Efek Pertarungan |
| --- | --- | --- |
| **Petir (`Lightning`)** | *Volt Surge* | Dash zig-zag berkecepatan tinggi di permukaan + *Chain Shock* (ganggu CD lawan). |
| **Metal (`Metal`)** | *Iron Guard* | Mode baja berat: anti-knockback + bonus damage *ramming*. |
| **Alam (`Nature`)** | *Thorn Dash* | Menebar akar berduri (*Root/Slow*) + regenerasi tipis kondisi part/HP. |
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
   - `Fire + Earth` → **Magma** (bawah tanah + kolam lava cair)
   - `Ice (Evolved Water) + Wind` → **Blizzard** (terbang sambil menyebar badai es licin)
   - `Fire + Wind` → **Plasma / Solar** (boost super cepat berapi + tembakan energi panas)
   - `Lightning + Metal` → **Electromagnet** (tarikan magnet + setrum area)
   - `Water + Earth` → **Quicksand** (zona lumpur pengunci gerak & drift)
   - `Ice (Evolved Water) + Lightning` → **Superconductor** (drift super cepat + *Stun* singkat)
   - `Toxic + Wind` → **Venom Mist** (awan racun luas yang bergerak)
   - `Toxic + Nature` → **Blightthorn** (akar beracun yang mengikis HP + *Root*)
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
   - `Nature + Water` → **Overgrowth** (akar membesar & memperpanjang *Root*)

### C. Sistem Evolusi Elemen (3 Tier)
- **Alur Tier:** **Tier 1 (Base)** → **Tier 2 (Ascended)** *(termasuk `Water → Ice`)* → **Tier 3 (Awakened)**.
- **Syarat Evolve:**
  1. **Level Skill elemen** mencapai syarat tertentu (EXP dari mengalahkan **NPC Mobil Aura Jahat**).
  2. **Evolution Core / Essence** (drop dari **Boss NPC PvE**, hadiah **Ranked**, atau drop langka dari **AFK Spot**).
- **Aturan Balance PvP:** Kenaikan stat dari *Evolve* dibatasi (*capped*) agar elemen **Starter yang sudah Evolve** mampu bersaing sehat melawan Kelas 2–4 melalui kombinasi part bersinergi & skill pemain.

---

## 4. Sistem Klasifikasi Rarity, Kombinasi Part & Balance

Klasifikasi rarity berlaku untuk **Jam Tangan**, **Part Mobil** (`Armor`, `Engine`, `Tires`, `Core`), **Skill**, dan **Skin**:
`Common` → `Uncommon` → `Rare` → `Epic` → `Legendary`.

### Formula Keseimbangan (Base Power Floor + Capped Synergy)
Tujuan: **Build bersinergi + skill pemain bisa mengalahkan build 1 tier lebih tinggi yang asal pasang, tetapi build tier rendah tidak mungkin secara tidak wajar mengalahkan build Legendary + Epic.**

- **Bobot Power Dasar per Part:**
  - `Common = 12` | `Uncommon = 16` | `Rare = 22` | `Epic = 30` | `Legendary = 44`
- **Multiplier Sinergi & Efek Kombinasi (berbasis Tag Part):**
  - **Full Synergy (tag saling cocok & selaras elemen):** hingga **`+30%` (`×1.30`)** + mengaktifkan **Efek Combo Unik**.
  - **Neutral:** **`1.00×`**.
  - **Conflict / Asal Pasang:** **`-15%` (`×0.85`)**, tanpa efek combo.
- **Visual Part Modular:** Bentuk 3D mobil berubah mengikuti model part yang dipasang, sedangkan **warna cahaya energi/neon part otomatis menyatu dengan elemen bawaan mobil** (*Adaptive Element Tint*, dengan opsi override di sistem Skin).

### Uji Kasus Keseimbangan
1. **`[Epic, Rare, Common, Common]` (Full Synergy) vs `[Epic, Epic, Epic, Epic]` (Conflict):**
   - `76 × 1.30 = 98.8` (+ Efek Combo) vs `120 × 0.85 = 102.0` → selisih ~3%, **bisa menang lewat combo & skill pemain**.
2. **`[Legendary, Epic, Epic, Rare]` (Conflict) vs `[Rare, Uncommon, Common, Common]` (Full Synergy):**
   - `126 × 0.85 = 107.1` vs `62 × 1.30 = 80.6` → tetap unggul **~33%+**, **menjaga logika kelas rarity**.

---

## 5. Sistem Slot Elemen, Gacha (Normal & Lucky Spin) & Redeem Code

### A. Sistem Slot Elemen
- **Slot 1 (Gratis di Awal):** Pemain baru bebas memilih **1 dari 4 Elemen Starter** (`Fire`, `Water`, `Wind`, `Earth`). Elemen di slot aktif bisa diganti kapan saja lewat **Gacha (Spin)**.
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

1. **PvP Casual:** Duel cepat (1v1 / 2v2) untuk latihan, misi harian, & koin.
2. **PvP Ranked:** Sistem rating/tier kompetitif + matchmaking seimbang.
3. **Arena FFA (4–8 Pemain):** Pertarungan bebas di arena besar; pemenang ditentukan oleh *last car standing* / skor eliminasi.
4. **PvE — Mobil Aura Jahat (NPC) & Level per Skill:**
   - NPC mobil beraura jahat bertingkat (Minion → Elite → Boss).
   - Mengalahkan NPC memberi **EXP Akun** (untuk buka Slot 2 & Lucky Spin kelipatan level 10), **EXP per Skill**, koin gacha, serta peluang drop part/Evolution Core.
5. **AFK Spot (Watch Charging Zone):**
   - Zona khusus di lobby (validasi posisi di server) yang memberi roll berkala untuk koin, material evolusi, dan peluang item langka.

---

## 7. Roadmap Implementasi Teknis (Rojo / Luau)

- [x] **Phase 0 — Perencanaan & Blueprint:** Finalisasi GDD (`docs/GAME_DESIGN.md`), sistem 4 kelas elemen, Slot & Gacha, serta acuan konsep visual (`docs/concepts/`).
- [x] **Phase 0.5 — Aset Kasar (Blockout 3D) & Asset Showroom:** Katalog mobil/part & procedural blockout builder siap playtest.
- [ ] **Phase 1 — Core RC Physics, FPP/TPP, Shift-Lock, `ElementRegistry` & Watch HUD (Roblox):**
  - Custom Raycast/LinearVelocity RC car controller + auto-upright.
  - Sistem kamera FPP/TPP (`V`) + Shift-Lock target (`Shift`) di client.
  - Watch HUD pojok kiri atas (`ScreenGui` compact) + sistem kerusakan 4 bagian mobil.
  - Fondasi `ElementRegistry` + **4 Elemen Starter** (`Fire`, `Water`, `Wind`, `Earth`) & reaksi arena dasar.
- [ ] **Phase 2 — Sistem Slot, Gacha (Normal/Lucky Spin), Redeem Code, Rarity, Part Synergy & DataStore:**
  - `ProfileStore` / *session-locked DataStore* untuk Slot, Inventory, Level Akun (bonus Lucky Spin tiap kelipatan 10), Koin, & Redeem Code.
  - UI Gacha (dengan *odds* transparan + cek `PolicyService`), Garasi + `SynergyCalculator`, serta **Kelas 2 Advanced** (`Lightning`, `Metal`, `Nature`, `Toxic`).
- [ ] **Phase 3 — PvE Mobil Aura Jahat (NPC), Level per Skill, Misi & Evolusi Elemen (`Water → Ice` dll.):**
  - AI mobil NPC bertingkat + Boss NPC, sistem Misi/Daily Quest, EXP per skill, & **Evolusi Tier 2–3** + sistem **Fusion**.
- [ ] **Phase 4 — Mode PvP Casual, Ranked & Arena FFA (4–8 Pemain):**
  - Matchmaking, state ronde FFA/Duel, rating Ranked, & leaderboard.
- [ ] **Phase 5 — Kelas 3–4 (`Eclipse` & `Cosmic`), AFK Spot, Skin & Polish:**
  - `Shadow`, `Light`, `Gravity`, `Chrono`, `Void`, zona AFK server-validated, Robux Gamepass/DevProduct (`MarketplaceService`), VFX/SFX, & integrasi 3D Mesh final.
