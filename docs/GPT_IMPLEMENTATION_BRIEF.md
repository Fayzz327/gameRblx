# GPT / Codex Implementation Brief — `gameRblx` (Watch Car Battle PvP)

> **Tujuan Dokumen Ini:** Memberikan konteks arsitektur, aturan desain wajib, kontrak kode yang sudah ada, skema data, dan panduan implementasi bertahap agar **GPT / Codex** menghasilkan kode **Roblox Luau (`--!strict`) + Rojo** dan integrasi arena 3D yang **100% sesuai visi game** tanpa merusak fondasi yang sudah dibangun.

---

## 0. Prompt Pembuka Siap Copy-Paste ke GPT

Salin blok di bawah ini sebagai **pesan pertama** saat memulai sesi coding dengan GPT (disarankan juga melampirkan file `docs/GPT_IMPLEMENTATION_BRIEF.md`, `docs/gameRblx_Game_Design_Summary.pdf`, dan `docs/concepts/arena_anime/watchcar_arena_4view_sheet.png`):

```text
Kamu adalah Senior Roblox Studio & Luau Architect untuk proyek game "gameRblx" (Watch Car Battle PvP).
Baca dan patuhi seluruh spesifikasi di dokumen GPT_IMPLEMENTATION_BRIEF.md ini.

Aturan wajib sebelum menulis kode:
1. Gunakan Luau `--!strict` dan struktur Rojo (`default.project.json` TIDAK boleh menimpa Workspace).
2. Integrasikan ke modul yang SUDAH ADA di `src/shared`, `src/server`, dan `src/client` — jangan duplikasi sistem atau mematahkan tipe di `Types.luau` / `CarCatalog.luau` / `PartCatalog.luau` / `UiAssetCatalog.luau`.
3. Semua logika penting (damage, cooldown, teleport raycast, gacha RNG & pity, redeem code, AFK reward, DataStore) WAJIB 100% server-authoritative.
4. Watch HUD WAJIB ringkas di pojok kiri atas (seukuran minimap ~110-130px PC / ~92-104px Mobile), TIDAK menutupi tengah layar; Skill CD/Ultimate di hotbar bawah; damage berupa floating BillboardGui.
5. Ikuti roadmap bertahap (kerjakan 1 Phase per iterasi, verifikasi rapi, jangan lompat semua sekaligus).

Konfirmasi dulu bahwa kamu sudah memahami arsitektur & kontrak existing, lalu kita mulai dari Phase 1 (atau tugas 3D Arena sesuai permintaan saya).
```

---

## 1. Konsep Inti Game (Yang Wajib Dipahami GPT)

- **Premis:** Game Roblox battle PvP mobil RC modifikasi ala anime *Power Battle Watch Car*. Pemain adalah *Master* yang memanggil & mengendalikan mobil elemen lewat **Jam Tangan (Watch)**.
- **Identitas Elemen Bawaan:** Setiap mobil punya 1 **Elemen Bawaan** aktif yang **tidak hilang** saat part diganti. Part mengubah bentuk fisik & stat/sinergi, sedangkan warna energi/neon part otomatis menyatu dengan elemen mobil (*Adaptive Element Tint*).
- **Kontrol & Kamera (Gaya PvP Roblox):**
  - `W / A / S / D`: Kendali mobil RC. Saat **Shift-Lock** aktif: `W/S` mengatur jarak maju/mundur terhadap target terkunci, `A/D` melakukan *orbit/drift* menyamping mengitari target, dan skill proyektil mengarah akurat ke target.
  - `V` (atau tombol UI): Toggle kamera **TPP** (default, *spring damping* halus di belakang mobil) ↔ **FPP** (sudut pandang kap/kokpit).
  - `Shift` (`LeftShift`): **Shift-Lock Target** (kunci musuh/NPC terdekat + tampilkan reticle 3D).
  - `Space`: **Elemental Dodge / Gerak Khas** (tiap elemen punya gerakan unik).
  - `F`: **Summon / Recall** mobil Watch Car.
  - `Q / E / R` + Hotbar bawah (dan tombol sentuh Mobile): Skill, Boost, Shield, & Ultimate.
- **Watch HUD (Pojok Kiri Atas — Simple & Clean):**
  - `AnchorPoint (0, 0)`, margin `14px`, diameter ringkas `110–130px` (PC) / `92–104px` (Mobile) — menggantikan posisi minimap, **tanpa panel besar di bawahnya**.
  - Isi dial bulat: Bezel luar (warna Rarity/Skin Jam), Arc kiri **HP** (hijau→kuning→merah), Arc kanan **Boost** (cyan), Ring dalam **Ultimate Gauge** (`0–100%`), tengah dial siluet top-down **4 bagian mobil** (`Armor`, `Engine`, `Core`, `Tires`) + angka HP & ikon elemen.
  - Skill CD, Level Skill, & Ultimate ditaruh di **Hotbar bawah**. Damage & status efek muncul sebagai *floating text* (`BillboardGui`) di atas target. Ikon peringatan kerusakan hanya muncul jika ada part `< 70%`.
  - Gunakan gambar dari `UiAssetCatalog.luau` (`WatchHudFrame`, `SkillSlotFrame`, `GachaPanelFrame`, `ActionButtonCyan`, `ActionButtonGold`) dengan fallback frame vektor/UIStroke yang bersih apabila `RobloxAssetId == ""`.

---

## 2. Audit Codebase Existing (Jangan Duplikasi / Jangan Rusak!)

Struktur Rojo aktif (`default.project.json`):
- `ReplicatedStorage.Shared` ← `src/shared`
- `ServerScriptService.Server` ← `src/server`
- `StarterPlayer.StarterPlayerScripts.Client` ← `src/client`
- **`Workspace` sengaja TIDAK dipetakan di Rojo** agar map 3D buatan Roblox Studio tidak tertimpa saat `rojo serve`.

### Daftar Modul yang Sudah Ada (18 File Luau `--!strict`)

| Path | Peran & Kontrak Existing | Catatan Penting untuk GPT |
|---|---|---|
| `src/shared/Types.luau` | Tipe `MatchPhase`, `WatchCommandType`, `Rarity`, `ElementClass`, `ElementId`, `PartSlot`, `CarBlueprint`, `PartBlueprint`, `CarModLoadout`, `CarPartIntegrity`, `CarRuntimeState`, `MatchSnapshot`, `WatchCommandPayload`, `CombatEventPayload` | Perluas tipe di sini secara *backwards-compatible* (tambahkan `Dodge`, `UseSkill`, `UseUltimate`, `PlayerProfile`, `SynergyResult`, dll.). |
| `src/shared/Config.luau` | Baseline `Match`, `Vehicle` (`BaseMaxHealth=100`, `BaseSpeed=65`, `BoostSpeedMultiplier=1.5`, `MaxBoostEnergy=100`, `BoostCost=35`, `BoostRegenPerSecond=12`, `ShieldDuration=4`, `WeaponBaseDamage=20`), `Watch.Cooldowns`, `RarityPower` (`12/16/22/30/44`), `RarityColors`, `DefaultLoadout`, `Map`, `Showroom` | Sumber kebenaran angka balance. Tambahkan tabel Gacha odds, Pity, dan Synergy multiplier di sini. |
| `src/shared/Remotes.luau` | `Remotes.GetFolder()`, `Remotes.GetEvent(name)` + `RemoteNames` (`WatchCommand`, `CarStateUpdate`, `CombatEvent`, `MatchStateUpdate`) | Daftarkan semua RemoteEvent/RemoteFunction baru lewat modul ini. |
| `src/shared/Catalogs/CarCatalog.luau` | 13 mobil Stage-1 (4 Kelas: `Starter`, `Advanced`, `Eclipse`, `Cosmic`) + `IceCar` (`ElementClass="Evolve"`, `EvolvesFrom="Water"`). Setiap entry punya `Id`, `DisplayName`, `Element`, `ElementClass`, `DodgeName`, warna, `ModelAssetFile` | Gunakan `CarCatalog.Get(carId)` sebagai satu-satunya katalog mobil. |
| `src/shared/Catalogs/PartCatalog.luau` | 20 part modular lengkap (`4 Slot × 5 Rarity`) dengan `BasePower`, `Tags` (`Balanced`, `Heavy`, `Drift`, `Burst`, & tag elemen), warna, `VisualStyle` | Gunakan `PartCatalog.Get(id)` & `PartCatalog.GetBySlot(slot)` untuk Garasi & `SynergyCalculator`. |
| `src/shared/Catalogs/UiAssetCatalog.luau` | Registry 5 aset 2D GUI ForgeGUI (`WatchHudFrame`, `SkillSlotFrame`, `GachaPanelFrame`, `ActionButtonCyan`, `ActionButtonGold`) + helper `HasUploadedAsset(id)` | Baca `RobloxAssetId` dari sini; jika masih `""`, render fallback UI modern agar langsung jalan saat playtest! |
| `src/shared/Assets/*.luau` | `ArenaMapBuilder.luau`, `CarBlockoutBuilder.luau`, `PartBlockoutBuilder.luau`, `AssetShowroomBuilder.luau`, `BlockoutPrimitives.luau` | Placeholder playable saat ini. `VehicleService` memanggil `CarBlockoutBuilder.AssembleCar(loadout, { Anchored=false, UseElementAccentOnParts=true, OwnerUserId=userId })`. |
| `src/server/init.server.luau` | Inisialisasi `Remotes`, `VehicleService`, `CombatService`, `WatchService`, `MatchService`; opsional spawn `ArenaMapBuilder` & `AssetShowroomBuilder`; `Heartbeat` loop panggil `VehicleService.Step(dt)` | Hubungkan service baru (Data, Gacha, Element, NPC, AFK) dari bootstrap ini. |
| `src/server/Services/VehicleService.luau` | Mengelola `CarRuntimeState`, spawn/recall model di `Workspace.WatchCars`, `SetNetworkOwner(player)`, `SetLoadout`, `ActivateBoost`, `ToggleShield`, `ApplyDamage` (penalti `Armor` `<70% = ×1.2`, `<30% = ×1.4` sudah ada!), dan regen boost | **Yang masih perlu ditambah:** penalti `Engine`/`Tires`/`Core`, dukungan swap ke model `.glb`/`MeshPart` di `ReplicatedStorage.Models` jika ada (fallback ke `CarBlockoutBuilder`), dan integrasi `SynergyCalculator`. Perbaiki fallback `resolveElement` dari `"Ice"` menjadi `"Fire"`. |
| `src/server/Services/WatchService.luau` | Validasi payload `WatchCommand`, cooldown per command di server, lalu dispatch ke `VehicleService` / `CombatService` | Perluas untuk `Dodge`, `CastSkill`, `CastUltimate`, serta terapkan penalti recovery CD ketika `Parts.Core < 70%` (`-20%`) / `< 30%` (`-35%`). |
| `src/server/Services/CombatService.luau` | Masih stub instant-hit by `targetUserId` (belum ada raycast/proyektil spasial) | Upgrade di Phase 1 menjadi proyektil / raycast tervalidasi jarak & line-of-sight di server + tentukan `targetSlot` kerusakan (`Armor`/`Engine`/`Tires`/`Core`) berdasarkan titik tumbukan! |
| `src/server/Services/MatchService.luau` | State machine 4 fase (`Lobby → Countdown → InProgress → Intermission`) | Upgrade di Phase 4 untuk mode `Casual`, `Ranked`, dan `FFA (4–8)` beserta spawn point arena & kondisi menang. |
| `src/client/Controllers/WatchController.luau` | Input dasar `F`, `LeftShift`, `E`, `Q` + listener `CarStateUpdate` | **PERHATIAN (Fix Wajib di Phase 1):** Saat ini `LeftShift` masih terikat ke `ActivateBoost` (stub Phase 0). **Ubah agar `LeftShift` = Shift-Lock Target, `V` = Toggle FPP/TPP, `Space` = Elemental Dodge, `F` = Summon/Recall, dan Boost dipindah ke tombol lain (misal `B` / `R` / `LMB` / hotbar)!** |

---

## 3. Spesifikasi Mekanik Detail untuk Implementasi Kode

### A. Kerusakan 4 Bagian Mobil (`CarPartIntegrity`: `0–100`)
| Bagian | Kuning (`30–69%`) | Merah (`< 30%`) | Tempat Implementasi |
|---|---|---|---|
| **Armor** | Damage masuk `+20%` (`×1.20`) | Damage masuk `+40%` (`×1.40`) | Sudah ada di `VehicleService.ApplyDamage` |
| **Engine** | Top speed `-15%` (`×0.85`) | Top speed `-30%` (`×0.70`) | Client RC Physics Controller + validasi batas kecepatan server |
| **Tires** | Lateral grip berkurang (drift lebih licin) | Sangat licin saat belok tajam | Client RC Physics Controller (koefisien *lateral friction*) |
| **Core** | Kecepatan pemulihan CD skill `-20%` | Pemulihan CD skill `-35%` | `WatchService` (skala efektif cooldown `cd / 0.80` atau `cd / 0.65`) |

### B. Sistem 4 Kelas Elemen (13 Elemen Dasar + Evolusi `Water → Ice`)
Buat modul **`src/shared/Elements/ElementRegistry.luau`** berbasis data + handler agar semua elemen seragam:

1. **Kelas 1 — Starter (`Common/Uncommon`, pilih 1 gratis di Slot 1):**
   - `Fire` (*Oil Spill & Ignite*): Dodge menjatuhkan zona minyak; Boost/Skill membakarnya menjadi zona api DoT. Evolve: `Fire → Blaze/Blue Flame → Inferno`.
   - `Water` (*Hydro Surge*): Selancar gelombang dorong lawan + status `Wet`. Evolve: **`Water → Ice (Ice Slide / permukaan licin) → Absolute Zero`**.
   - `Wind` (*Aero Glide*): Terbang sementara melewati jebakan darat (wajib `maxAltitude` tervalidasi). Evolve: `Wind → Cyclone → Skybreaker`.
   - `Earth` (*Submerge*): Menyelam bawah tanah (kebal serangan darat, tetap di atas *anti-void floor*, tidak menembus lantai arena) lalu meledak *Knockup*. Evolve: `Earth → Obsidian/Crystal → Tectonic`.
2. **Kelas 2 — Advanced (`Rare`):**
   - `Lightning` (*Volt Surge* — dash zig-zag + *Chain Shock* ganggu CD), `Metal` (*Iron Guard* — anti-knockback + bonus ramming), `Nature` (*Thorn Dash* — akar *Root/Slow* + regen tipis), `Toxic` (*Venom Trail* — kabut korosif DoT + kikis `Armor`).
3. **Kelas 3 — Eclipse (`Epic`):**
   - `Shadow` (*Phase Cloak* — semi-transparan hitam + aura abu menyala + *Curse* memutus/mengganggu Shift-Lock lawan), `Light` (*Prism Dash* — *light-speed dash* lurus + efek *Flash* silau singkat).
4. **Kelas 4 — Cosmic / Apex (`Legendary/Mythic`):**
   - `Gravity` (*Zero-G / Gravity Well* — ubah bobot, tarik/angkat lawan, belokkan proyektil).
   - `Chrono` (*Time Rewind* — simpan snapshot posisi & HP tiap `0.2s` di server selama `2s`, rewind ke posisi 1,5–2 detik lalu + zona *Time Slow*).
   - `Void` (*Warp Teleport & Twin Portal* — **eksklusif Teleport sejati** ke arah gerak/samping target Shift-Lock + 2 portal & *Dimensional Tear*).

> **Validasi Wajib Teleport (`Void` & `Chrono`):** Server WAJIB mengecek `distance <= maxRange`, lakukan `Workspace:Raycast` halangan dinding & `ArenaBoundary` (anti keluar arena/tembus dinding), serta kirim event **telegraph visual `0.25–0.35 detik`** di titik tujuan sebelum perpindahan terjadi.

### C. Dual Combine System & Evolusi 3 Tier
- **Live Elemental Reactions di Arena (`ArenaZoneService`):** Saat 2 zona/efek bertemu di server:
  - `Wet + Lightning` → **Electro-Shock** (area stun singkat)
  - `Wet + Ice` → **Deep Freeze** (freeze lebih lama)
  - `Fire + Wind` → **Firestorm** (perluas & dorong zona api)
  - `Fire + Water` → **Steam Cloud** (kabut uap pemutus pandangan & Shift-Lock)
  - `Fire + Toxic` → **Toxic Blast** (ledakan gas burst instan)
  - `Nature + Water` → **Overgrowth** (perbesar akar & durasi *Root*)
- **Fusion di Garasi / Watch (13 Hybrid):** `Fire+Earth=Magma`, `Ice+Wind=Blizzard`, `Fire+Wind=Plasma/Solar`, `Lightning+Metal=Electromagnet`, `Water+Earth=Quicksand`, `Ice+Lightning=Superconductor`, `Toxic+Wind=Venom Mist`, `Toxic+Nature=Blightthorn`, `Fire+Shadow=Darkflame`, `Gravity+Void=Event Horizon`, `Void+Light=Flash Warp`, `Void+Chrono=Paradox/Spacetime`, `Chrono+Light=Chrono Nova`.
- **Evolusi 3 Tier (`Tier 1 Base → Tier 2 Ascended [incl. Water → Ice] → Tier 3 Awakened`):** Butuh syarat **Level Skill elemen** (EXP dari PvE NPC Aura Jahat) + **Evolution Core** (Boss NPC / Ranked / AFK Spot). Bonus stat Evolve **wajib di-cap** agar Starter Evolved kompetitif tanpa merusak balance PvP.

### D. Formula Sinergi Part Modular (`src/shared/Systems/SynergyCalculator.luau`)
Gunakan formula deterministik murni (*shared* agar Client UI Garasi & Server combat selalu identik):
- Bobot `BasePower`: `Common=12`, `Uncommon=16`, `Rare=22`, `Epic=30`, `Legendary=44`.
- Analisis `Tags` dari 4 part (`Armor`, `Engine`, `Tires`, `Core`) terhadap elemen mobil:
  - **Full Synergy:** Mayoritas tag gaya main (`Drift` / `Heavy` / `Burst`) cocok & selaras dengan elemen mobil → **`Multiplier = 1.30`** + aktifkan **Efek Combo Unik** (`ComboId`).
  - **Neutral:** Campuran netral / `Balanced` → **`Multiplier = 1.00`**.
  - **Conflict (Asal Pasang):** Tag bertabrakan (misal `Heavy` vs `Drift` tidak selaras elemen) → **`Multiplier = 0.85`**, tanpa combo.
- **Unit Test Wajib (`SynergyCalculator`):**
  1. `[Epic, Rare, Common, Common]` Full Synergy (`76 × 1.30 = 98.8 + Combo`) vs `[Epic×4]` Conflict (`120 × 0.85 = 102.0`) → selisih ~3%, bisa menang via combo & skill.
  2. `[Legendary, Epic, Epic, Rare]` Conflict (`126 × 0.85 = 107.1`) vs `[Rare, Uncommon, Common, Common]` Full Synergy (`62 × 1.30 = 80.6`) → tetap unggul ~33%+.

### E. Sistem Slot, Gacha (`Normal` vs `Lucky`), Redeem Code & `PolicyService`
- **Slot Elemen:**
  - Slot 1: Gratis di awal (modal pilih 1 dari 4 Starter: `Fire`, `Water`, `Wind`, `Earth`). Bisa di-roll ganti via Gacha (tampilkan proteksi *Keep/Replace* jika mengganti elemen langka!).
  - Slot 2: Gratis terbuka otomatis saat mencapai milestone Level Akun / Misi Progresi.
  - Slot 3, 4+: Robux Gamepass (`MarketplaceService`).
- **Gacha Odds & Pity (100% Server-Side RNG):**
  - **Normal Spin** (Koin Game / Token Misi): `Starter 68%`, `Advanced 24%`, `Eclipse 6.5%`, `Cosmic 1.5%`. **Pity:** min. `Advanced` tiap `10` spin; min. `Eclipse+` tiap `50` spin.
  - **Lucky Spin** (Naik Level kelipatan 10, Misi Khusus/Boss, Robux DevProduct, Redeem Code): `Advanced 50%`, `Eclipse 35%`, `Cosmic 15%` (`0% Starter`). **Pity:** min. `Eclipse` tiap `5` Lucky Spin; garansi `Cosmic` tiap `20` Lucky Spin.
- **Kepatuhan Roblox:**
  - Tampilkan seluruh persentase peluang & *Pity Counter* di UI Gacha.
  - Cek `PolicyService:GetPolicyInfoForPlayerAsync(player).ArePaidRandomItemsRestricted` di server → kirim flag `CanBuyPaidSpins` ke client untuk menyembunyikan tombol beli Lucky Spin via Robux di wilayah terbatas (semua jalur gratis tetap aktif!).
  - **Redeem Code:** Validasi tanggal/kode di server + simpan daftar kode terpakai di `DataStore` (`RedeemedCodes: { [string]: boolean }`) agar anti-klaim ganda.

### F. Mode Permainan, PvE NPC Aura Jahat & AFK Spot
- **Mode:** `PvP Casual` (1v1/2v2), `PvP Ranked` (rating/tier + matchmaking), `Arena FFA` (4–8 pemain, *last car standing* / eliminasi).
- **PvE Mobil Aura Jahat (NPC):** AI mobil bertingkat (`Minion → Elite → Boss`) dengan HP, damage, dan reward berbeda. Mengalahkan NPC memberi **EXP per Skill** (naikkan level skill spesifik yang dipakai), **EXP Akun** (buka Slot 2 & bonus Lucky Spin tiap kelipatan level 10), koin, & drop Part/Evolution Core.
- **AFK Spot (*Watch Charging Zone*):** Server memverifikasi posisi pemain berada dalam part ber-tag `AfkZone` setiap interval (misal `60s`), lalu melakukan roll hadiah (koin, material evolusi, peluang item langka) secara server-authoritative.

---

## 4. Kontrak Integrasi Arena 3D (Referensi 4 Sudut Anime Watch Car)

Saat GPT membuat atau mengimpor **Arena 3D Battle League** dari referensi `docs/concepts/arena_anime/watchcar_arena_4view_sheet.png`:
- **Skala & Proporsi:** Diameter lantai arena `~180 studs` (Watch-Dial tengah `~120 studs`, jalur balap luar `~28 studs`), tinggi Energy Barrier `~10–12 studs`, 4 Master Control Podium diagonal (elevasi `~16 studs`) dengan terowongan keluar mobil tepat di bawahnya, 4 Boost Pad diagonal, 4 Jump Ramp rendah (`~5–6 studs`, sudut `~18°`) di N/S/E/W, 12 rusuk atap putih-perak (`diameter luar ~300 studs`), dan Floating Ring Jumbotron melayang tinggi di tengah.
- **Wajib Pakai `CollectionService` Tags** pada part fungsional arena agar skrip gameplay otomatis mengenali map 3D mana pun (baik blockout maupun map 3D final):
  - `BoostPad` — pad chevron penambah kecepatan & energi boost
  - `JumpRamp` — ramp peluncur vertikal
  - `LaunchSpawn` — 4 titik spawn mobil (di mulut terowongan bawah Master Podium)
  - `MasterPodium` — 4 titik berdiri karakter *Master* saat match berlangsung
  - `AfkZone` — zona deteksi server untuk AFK Spot
  - `ArenaBoundary` — collider batas luar/langit-langit (dipakai raycast anti-tembus teleport/terbang)

---

## 5. Rencana Kerja Bertahap (Prompt Lanjutan untuk GPT)

Gunakan urutan ini agar setiap fase bisa langsung di-playtest di Roblox Studio via `rojo serve`:

### Phase 1 — Core RC Physics, Kamera FPP/TPP, Shift-Lock, Watch HUD & 4 Elemen Starter
> **Prompt ke GPT:** *"Kerjakan Phase 1 untuk `gameRblx` sesuai `GPT_IMPLEMENTATION_BRIEF.md`: (1) Buat Custom Raycast + LinearVelocity RC Car Controller di client dengan auto-upright & penalti kerusakan `Engine` dan `Tires`; (2) Perbaiki `WatchController.luau` agar `V` = toggle FPP/TPP, `Shift` = Shift-Lock Target dengan 3D reticle + orbit `A/D`, `Space` = Elemental Dodge, `F` = Summon/Recall; (3) Buat `WatchHudController.luau` ScreenGui ringkas pojok kiri atas (`~120px`, integrasi `UiAssetCatalog` + fallback) + hotbar skill bawah + floating damage `BillboardGui`; (4) Buat `ElementRegistry.luau` + `ArenaZoneService.luau` untuk 4 elemen Starter (`Fire`, `Water`, `Wind`, `Earth`) & reaksi dasar, serta upgrade `CombatService.luau` memakai proyektil/raycast spasial yang menentukan kerusakan 4 bagian mobil."*

### Phase 2 — Slot Elemen, Gacha (Normal/Lucky), Redeem Code, `SynergyCalculator` & DataStore
> **Prompt ke GPT:** *"Kerjakan Phase 2: (1) Buat `PlayerDataService.luau` (session-locked DataStore + fallback aman di Studio saat API off) untuk menyimpan Slot Elemen, Level Akun (auto-unlock Slot 2 & bonus Lucky Spin tiap kelipatan level 10), Inventory Part, Koin, Pity Counter, & RedeemedCodes; (2) Buat `SynergyCalculator.luau` di `src/shared/Systems/` sesuai rumus Base Power Floor + Capped Synergy & integrasikan ke `VehicleService.luau`; (3) Buat `GachaService.luau` & `RedeemCodeService.luau` dengan odds/pity sesuai brief + cek `PolicyService.ArePaidRandomItemsRestricted`; (4) Buat UI Garasi & Gacha memakai `GachaPanelFrame` / `ActionButtonCyan` / `ActionButtonGold` dari `UiAssetCatalog.luau` + tambahkan 4 elemen Kelas 2 (`Lightning`, `Metal`, `Nature`, `Toxic`)."*

### Phase 3 — PvE Mobil Aura Jahat (NPC), Level per Skill, Misi, Evolusi & Fusion
> **Prompt ke GPT:** *"Kerjakan Phase 3: (1) Buat `NpcEvilAuraService.luau` dengan 3 tier NPC (`Minion`, `Elite`, `Boss`) berkemampuan patroli, kejar, & serang; (2) Implementasikan sistem EXP per Skill (`SkillLevelService.luau`) & Misi Harian/Khusus (`QuestService.luau`); (3) Tambahkan sistem Evolusi 3 Tier (termasuk `Water → Ice` dengan mekanik *Ice Slide* & *capped stat*) serta sistem Fusion 13 elemen Hybrid di Watch/Garasi."*

### Phase 4 — Mode PvP Casual, Ranked & Arena FFA (4–8 Pemain)
> **Prompt ke GPT:** *"Kerjakan Phase 4: Upgrade `MatchService.luau` menjadi antrean & ronde multi-mode (`Casual 1v1/2v2`, `Ranked` dengan rating & tier, serta `Arena FFA 4–8 pemain`), hubungkan spawn ke tag `LaunchSpawn` & `MasterPodium` di arena, tambahkan kondisi eliminasi/menang, scoreboard akhir ronde, & hadiah koin/Evolution Core."*

### Phase 5 — Kelas Eclipse & Cosmic, AFK Spot, Skin & Polish Final
> **Prompt ke GPT:** *"Kerjakan Phase 5: (1) Tambahkan 5 elemen khusus (`Shadow`, `Light`, `Gravity`, `Chrono`, `Void`) di `ElementRegistry.luau` dengan validasi server `maxRange` + raycast dinding + telegraph `0.3s` untuk teleport; (2) Buat `AfkSpotService.luau` berbasis tag `AfkZone` tervalidasi server; (3) Hubungkan `MarketplaceService` (Gamepass Slot 3+, DevProduct Lucky Spin sesuai `PolicyService`, Skin kosmetik) & loader otomatis model 3D `.glb`/`MeshPart` dari `ReplicatedStorage.Models` sebagai pengganti blockout."*
