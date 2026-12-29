# GPT / Codex Implementation Brief — `gameRblx` (Watch Car Battle PvP)

> **Tujuan Dokumen Ini:** Memberikan konteks arsitektur **Multi-Place Roblox (Hub Lobby + PvP Battle Arena + PvE Farming World)**, aturan desain wajib, kontrak kode yang sudah ada, skema data, dan panduan implementasi bertahap agar **GPT / Codex** menghasilkan kode **Roblox Luau (`--!strict`) + Rojo** dan integrasi arena 3D yang **100% sesuai visi game** tanpa merusak fondasi yang sudah dibangun.

---

## 0. Prompt Pembuka Siap Copy-Paste ke GPT

Salin blok di bawah ini sebagai **pesan pertama** saat memulai sesi coding dengan GPT (disarankan juga melampirkan `docs/GPT_IMPLEMENTATION_BRIEF.md`, `docs/gameRblx_Game_Design_Summary.pdf`, dan `docs/concepts/arena_anime/watchcar_arena_4view_sheet.png`):

```text
Kamu adalah Senior Roblox Studio & Luau Architect untuk proyek game "gameRblx" (Watch Car Battle PvP).
Baca dan patuhi seluruh spesifikasi di dokumen GPT_IMPLEMENTATION_BRIEF.md ini.

Aturan wajib sebelum menulis kode:
1. Gunakan Luau `--!strict` dan struktur Rojo (`default.project.json` TIDAK boleh menimpa Workspace).
2. Gunakan arsitektur Multi-Place Roblox (`ServerRole = "Hub" | "PvPArena" | "PvEFarming"` lewat `PlaceConfig.luau` + mode fallback single-place saat playtest di Studio): pemain mulai di Hub Lobby (Toko Gear/Part, Garasi, Gacha, Redeem Code, AFK Spot, Portal/Queue), lalu teleport ke PvP Battle Arena (`ReservedServer`) atau PvE Farming World (zona bertingkat terkunci Level Pemain).
3. Integrasikan ke modul yang SUDAH ADA di `src/shared`, `src/server`, dan `src/client` — gunakan nama elemen resmi `Rock` (Batu) dan `Leaf` (Daun) sesuai `Types.luau`, `CarCatalog.luau`, dan `PartCatalog.luau`.
4. Semua logika penting (damage, cooldown, teleport raycast, level-gate portal, gacha RNG & pity, redeem code, AFK reward, cross-place session-locked DataStore) WAJIB 100% server-authoritative.
5. Watch HUD WAJIB ringkas di pojok kiri atas (seukuran minimap ~110-130px PC / ~92-104px Mobile), TIDAK menutupi tengah layar; Skill CD/Ultimate di hotbar bawah; damage berupa floating BillboardGui.
6. Ikuti roadmap bertahap (kerjakan 1 Phase per iterasi, verifikasi rapi, jangan lompat semua sekaligus).

Konfirmasi dulu bahwa kamu sudah memahami arsitektur Multi-Place & kontrak existing, lalu kita mulai dari Phase 1 (atau tugas 3D Arena sesuai permintaan saya).
```

---

## 1. Arsitektur Server Multi-Place Roblox (Wajib!)

Game menggunakan pola **1 Roblox Experience (Universe) = 3 Tipe Place** yang berbagi **1 `DataStore` profil pemain** dan **1 codebase Rojo yang sama**. Jangan menumpuk semua fitur (belanja, Gacha, AFK, farming, dan PvP) ke dalam 1 server match tunggal!

### A. Pembagian 3 Role Server (`src/shared/PlaceConfig.luau`)
Buat `PlaceConfig.luau` yang memetakan `game.PlaceId` ke `ServerRole: "Hub" | "PvPArena" | "PvEFarming"` (dengan flag `StudioFallbackMode = true` saat `RunService:IsStudio()` dan PlaceId belum diisi, agar semua fitur tetap bisa di-playtest lokal di 1 file Roblox Studio!).

| `ServerRole` | Isi Map & Service Aktif | Kapasitas & Cara Masuk |
| --- | --- | --- |
| **`"Hub"`** *(Place Utama — Spawn Awal)* | **Zona aman (non-PvP):** Toko Gear/Part & Watch, Garasi & Fusion, Mesin Gacha (*Normal/Lucky Spin*), Terminal Redeem Code, NPC Quest, **AFK Watch Charging Spot**, Papan Leaderboard Ranked, serta **Portal / Menu Pilih Mode** ke PvP & Farming. | ~20–30 pemain/server. `MatchService` match loop **TIDAK** memaksa pemain Hub masuk match; pemain memilih antrean PvP atau portal PvE secara sukarela. |
| **`"PvPArena"`** *(Sub-Place Privat per Match)* | Arena *Watch Car Battle League* terisolasi untuk **PvP Casual (1v1/2v2)**, **PvP Ranked**, dan **Arena FFA (4–8 pemain)**. Selesai ronde → simpan hadiah koin/rating/Evolution Core → tampilkan tombol *Play Again* atau teleport kembali ke `"Hub"`. | Dibuat sebagai **`ReservedServer`** oleh `MatchmakingService` di Hub via `MemoryStoreService` + `TeleportService:TeleportToPrivateServer` / `TeleportAsync` (dengan `TeleportData`: mode, daftar `UserId`, rating). |
| **`"PvEFarming"`** *(Sub-Place Farming EXP & NPC Aura Jahat)* | Map PvE berisi **4 Tingkatan Zona Farming** terkunci **Level Pemain** (divalidasi server!) untuk memburu **NPC Mobil Aura Jahat** (EXP Akun, **Level per Skill**, koin, Part, *Evolution Core*):<br>• **Tier 1 (`Lv. 1+`):** *Street Outskirts* — NPC Minion<br>• **Tier 2 (`Lv. 10+`):** *Neon Industrial* — Elite + Mini-Boss *(selaras bonus Lucky Spin Lv.10)*<br>• **Tier 3 (`Lv. 25+`):** *Corrupted Highway* — Elite Elemental (EXP Skill besar + drop Rare/Epic)<br>• **Tier 4 (`Lv. 50+`):** *Abyssal Citadel* — Apex Boss (drop *Evolution Core* & Epic/Legendary) | ~8–12 pemain/server (plus tombol kembali ke `"Hub"`). Bisa 1 Place PvE besar ber-4 zona (gerbang level per zona) atau sub-place terpisah. **Server WAJIB mengecek `profile.AccountLevel >= zone.MinLevel`** baik saat pemain klik portal di Hub maupun di `PlayerAdded` / `ZoneBarrier` di PvE! |

### B. Aturan Cross-Place Data & Matchmaking (Anti-Dupe & Anti-Lag)
1. **Cross-Place Session-Locked `DataStore` (`ProfileStore`):**
   - Sebelum `TeleportService:TeleportAsync` dipanggil (baik `Hub → PvPArena`, `Hub → PvEFarming`, maupun kembali ke `Hub`), server asal **wajib menyimpan dan melepas session lock** (`profile:EndSession()` / `SaveAndRelease`) agar server tujuan langsung menerima data terbaru tanpa *rollback* atau duplikasi item/koin.
   - Jangan pernah percaya `TeleportData` untuk koin, inventory, atau level — server tujuan **selalu membaca data otoritatif dari `DataStore`**! (`TeleportData` hanya untuk metadata match seperti `Mode`, `TargetZoneTier`, `MatchId`.)
2. **Matchmaking Lintas-Server (`MemoryStoreService`):**
   - Antrean `Casual 1v1`, `Casual 2v2`, `Ranked`, dan `FFA (4–8)` memakai `MemoryStoreService` (`SortedMap` / `Queue`) sehingga pemain dari server Hub berbeda bisa digabungkan ke 1 `ReservedServer` `"PvPArena"`.
3. **Bootstrap Kondisional di `src/server/init.server.luau`:**
   - Ubah `init.server.luau` agar mengecek `local role = PlaceConfig.GetCurrentRole()`:
     - **Semua Role:** `Remotes`, `PlayerDataService`, `VehicleService`, `WatchService`, `ElementRegistry`.
     - **Khusus `"Hub"`:** `ShopService`, `GachaService`, `RedeemCodeService`, `QuestService`, `AfkSpotService`, `MatchmakingService`, `PortalTeleportService`.
     - **Khusus `"PvPArena"`:** `CombatService`, `ArenaZoneService`, `MatchService` (baca mode dari `TeleportData`, jalankan ronde, lalu kembalikan pemain ke Hub).
     - **Khusus `"PvEFarming"`:** `CombatService`, `ArenaZoneService`, `NpcEvilAuraService`, `SkillLevelService`, `FarmingZoneGateService`.

---

## 2. Konsep Inti Gameplay, Kontrol & Watch HUD

- **Premis:** Pemain adalah *Master* yang memanggil & mengendalikan mobil elemen lewat **Jam Tangan (Watch)**.
- **Identitas Elemen Bawaan:** Setiap mobil punya 1 **Elemen Bawaan** aktif yang **tidak hilang** saat part diganti. Part mengubah bentuk fisik & stat/sinergi, sedangkan warna energi/neon part otomatis menyatu dengan elemen mobil (*Adaptive Element Tint*).
- **Kontrol & Kamera (Gaya PvP Roblox):**
  - `W / A / S / D`: Kendali mobil RC. Saat **Shift-Lock** aktif: `W/S` mengatur jarak maju/mundur terhadap target terkunci, `A/D` melakukan *orbit/drift* menyamping, dan skill proyektil mengarah akurat ke target.
  - `V` (atau tombol UI): Toggle kamera **TPP** (default, *spring damping* halus di belakang mobil) ↔ **FPP** (sudut pandang kap/kokpit).
  - `Shift` (`LeftShift`): **Shift-Lock Target** (kunci musuh/NPC terdekat + reticle 3D).
  - `Space`: **Elemental Dodge / Gerak Khas**.
  - `F`: **Summon / Recall** mobil Watch Car.
  - `Q / E / R` + Hotbar bawah (plus tombol sentuh Mobile): Skill, Boost, Shield, & Ultimate.
- **Watch HUD (Pojok Kiri Atas — Simple & Clean):**
  - `AnchorPoint (0, 0)`, margin `14px`, diameter ringkas `110–130px` (PC) / `92–104px` (Mobile) — menggantikan posisi minimap, **tanpa panel besar di bawahnya**.
  - Isi dial bulat: Bezel luar (warna Rarity/Skin Jam), Arc kiri **HP** (hijau→kuning→merah), Arc kanan **Boost** (cyan), Ring dalam **Ultimate Gauge** (`0–100%`), tengah dial siluet top-down **4 bagian mobil** (`Armor`, `Engine`, `Core`, `Tires`) + angka HP & ikon elemen.
  - Skill CD, Level Skill, & Ultimate di **Hotbar bawah**. Damage & status efek sebagai *floating text* (`BillboardGui`). Peringatan kerusakan hanya muncul saat part `< 70%`.
  - Gunakan `UiAssetCatalog.luau` dengan fallback frame vektor/UIStroke saat `RobloxAssetId == ""`.

---

## 3. Audit Codebase Existing (Jangan Duplikasi / Jangan Rusak!)

Struktur Rojo aktif (`default.project.json`):
- `ReplicatedStorage.Shared` ← `src/shared`
- `ServerScriptService.Server` ← `src/server`
- `StarterPlayer.StarterPlayerScripts.Client` ← `src/client`
- **`Workspace` sengaja TIDAK dipetakan di Rojo** agar map 3D buatan Roblox Studio tidak tertimpa saat `rojo serve`.

### Daftar Modul Existing (18 File Luau `--!strict`)

| Path | Peran & Kontrak Existing | Catatan Penting untuk GPT |
| --- | --- | --- |
| `src/shared/Types.luau` | `ElementId` sudah resmi memakai **`"Rock"`** & **`"Leaf"`** (total 14: 13 Stage-1 + `"Ice"`). Juga berisi `MatchPhase`, `WatchCommandType`, `Rarity`, `ElementClass`, `PartSlot`, `CarBlueprint`, `PartBlueprint`, `CarModLoadout`, `CarPartIntegrity`, `CarRuntimeState`, `MatchSnapshot`, `WatchCommandPayload`, `CombatEventPayload` | Perluas tipe di sini secara *backwards-compatible* (`ServerRole`, `WatchRarity`, `PlayerProfile`, `SynergyResult`, `FarmingZoneDef`, `TeleportPayload`, dll.). |
| `src/shared/Config.luau` | Baseline `Match`, `Vehicle` (`BaseMaxHealth=100`, `BaseSpeed=65`, `BoostSpeedMultiplier=1.5`, `MaxBoostEnergy=100`, `BoostCost=35`, `BoostRegenPerSecond=12`, `ShieldDuration=4`, `WeaponBaseDamage=20`), `Watch.Cooldowns`, `RarityPower` (`12/16/22/30/44`), `RarityColors`, `DefaultLoadout`, `Map`, `Showroom` | Sumber kebenaran angka balance. Tambahkan tabel Watch Rarity, Gacha odds/pity, Synergy combo, & Farming Zone level gates. |
| `src/shared/Remotes.luau` | `Remotes.GetFolder()`, `Remotes.GetEvent(name)` + `RemoteNames` (`WatchCommand`, `CarStateUpdate`, `CombatEvent`, `MatchStateUpdate`) | Daftarkan semua RemoteEvent/RemoteFunction baru lewat modul ini. |
| `src/shared/Catalogs/CarCatalog.luau` | 13 mobil Stage-1 (`RockCar` & `LeafCar` sudah resmi!) + `IceCar` (`ElementClass="Evolve"`, `EvolvesFrom="Water"`). Catatan: `ModelAssetFile` tetap merujuk file 3D fisik `04_earth_crystal_geode.glb` & `07_nature_thornrunner.glb` | Gunakan `CarCatalog.Get(carId)` sebagai satu-satunya katalog mobil. |
| `src/shared/Catalogs/PartCatalog.luau` | 20 part modular lengkap (`4 Slot × 5 Rarity`) dengan `BasePower` & `Tags` (sudah memakai `"Rock"` & `"Leaf"`) | Gunakan `PartCatalog.Get(id)` & `PartCatalog.GetBySlot(slot)` untuk Shop, Garasi, & `SynergyCalculator`. |
| `src/shared/Catalogs/UiAssetCatalog.luau` | Registry 5 aset 2D GUI ForgeGUI (`WatchHudFrame`, `SkillSlotFrame`, `GachaPanelFrame`, `ActionButtonCyan`, `ActionButtonGold`) + `HasUploadedAsset(id)` | Baca `RobloxAssetId` dari sini; jika `""`, render fallback UI modern agar langsung jalan saat playtest! |
| `src/shared/Assets/*.luau` | `ArenaMapBuilder.luau`, `CarBlockoutBuilder.luau` (`RockCar`/`LeafCar`), `PartBlockoutBuilder.luau`, `AssetShowroomBuilder.luau`, `BlockoutPrimitives.luau` | Placeholder playable. Di arsitektur Multi-Place, `ArenaMapBuilder` hanya dipanggil saat `ServerRole == "PvPArena"` (atau Studio fallback). |
| `src/server/init.server.luau` | Saat ini masih single-place (memuat semua service & `ArenaMapBuilder` di 1 server) | **Refactor wajib di Phase 1:** Routing bootstrap berdasarkan `PlaceConfig.GetCurrentRole()` (`Hub` / `PvPArena` / `PvEFarming` + Studio fallback). |
| `src/server/Services/VehicleService.luau` | State mobil, spawn/recall di `Workspace.WatchCars`, `SetNetworkOwner(player)`, `SetLoadout`, `ActivateBoost`, `ToggleShield`, `ApplyDamage` (penalti `Armor` sudah ada; fallback `resolveElement` sudah `"Fire"`), regen boost | Tambah penalti `Engine`/`Tires`/`Core`, integrasi `SynergyCalculator` & Watch Rarity, serta dukungan loader model 3D dari `ReplicatedStorage.Models`. |
| `src/server/Services/WatchService.luau` | Validasi `WatchCommand`, cooldown server, dispatch ke `VehicleService`/`CombatService` | Tambah `Dodge`, `CastSkill`, `CastUltimate`, serta penalti CD saat `Parts.Core < 70%` / `< 30%`. |
| `src/server/Services/CombatService.luau` | Stub instant-hit by `targetUserId` | Upgrade di Phase 1 menjadi proyektil/raycast spasial tervalidasi server + deteksi `targetSlot` kerusakan (`Armor`/`Engine`/`Tires`/`Core`) + dukungan target **NPC PvE**! |
| `src/server/Services/MatchService.luau` | State machine 4 fase (`Lobby → Countdown → InProgress → Intermission`) untuk semua pemain di server | Jadikan khusus `ServerRole == "PvPArena"` (baca mode `Casual`/`Ranked`/`FFA` dari `TeleportData`, spawn ke 8 `LaunchSpawn`, simpan hasil, lalu teleport balik ke Hub). |
| `src/client/Controllers/WatchController.luau` | Input dasar `F`, `LeftShift`, `E`, `Q` + listener `CarStateUpdate` | **Fix Wajib di Phase 1:** Saat ini `LeftShift` masih terikat ke `ActivateBoost` (stub Phase 0). **Ubah agar `LeftShift` = Shift-Lock Target, `V` = Toggle FPP/TPP, `Space` = Elemental Dodge, `F` = Summon/Recall, dan Boost dipindah ke tombol lain (`R` / `B` / hotbar)!** |

---

## 4. Spesifikasi Mekanik Detail untuk Implementasi Kode

### A. Kerusakan 4 Bagian Mobil (`CarPartIntegrity`: `0–100`)
| Bagian | Kuning (`30–69%`) | Merah (`< 30%`) | Tempat Implementasi |
| --- | --- | --- | --- |
| **Armor** | Damage masuk `+20%` (`×1.20`) | Damage masuk `+40%` (`×1.40`) | Sudah ada di `VehicleService.ApplyDamage` |
| **Engine** | Top speed `-15%` (`×0.85`) | Top speed `-30%` (`×0.70`) | Client RC Physics + batas kecepatan server |
| **Tires** | Lateral grip berkurang (lebih licin) | Sangat licin saat belok tajam | Client RC Physics (*lateral friction*) |
| **Core** | Pemulihan CD skill `-20%` | Pemulihan CD skill `-35%` | `WatchService` (`effectiveCd = cd / 0.80` atau `cd / 0.65`) |

### B. Sistem 4 Kelas Elemen (13 Elemen Dasar + Evolusi `Water → Ice`)
Buat **`src/shared/Elements/ElementRegistry.luau`** berbasis data + handler:
1. **Kelas 1 — Starter (`Common/Uncommon`, pilih 1 gratis di Slot 1):**
   - `Fire` (*Oil Spill & Ignite*): Dodge jatuhkan minyak; Boost/Skill membakarnya jadi zona api DoT. (`Fire → Blaze/Blue Flame → Inferno`)
   - `Water` (*Hydro Surge*): Selancar gelombang dorong lawan + status `Wet`. (**`Water → Ice (Ice Slide) → Absolute Zero`**)
   - `Wind` (*Aero Glide*): Terbang sementara melewati jebakan darat (`maxAltitude` tervalidasi server). (`Wind → Cyclone → Skybreaker`)
   - `Rock` (*Submerge*): Menyelam bawah tanah (kebal serangan darat, anti-*void* floor) lalu meledak *Knockup*. (`Rock → Obsidian/Crystal → Tectonic`)
2. **Kelas 2 — Advanced (`Rare`):**
   - `Lightning` (*Volt Surge* + *Chain Shock*), `Metal` (*Iron Guard* + bonus ramming), `Leaf` (*Thorn Dash* akar *Root/Slow* + regen tipis), `Toxic` (*Venom Trail* DoT + kikis `Armor`).
3. **Kelas 3 — Eclipse (`Epic`):**
   - `Shadow` (*Phase Cloak* hitam + aura abu menyala + *Curse* ganggu Shift-Lock), `Light` (*Prism Dash* + *Flash* silau singkat).
4. **Kelas 4 — Cosmic / Apex (`Legendary/Mythic`):**
   - `Gravity` (*Zero-G / Gravity Well*), `Chrono` (*Time Rewind* 1,5–2 detik + *Time Slow*), `Void` (*Warp Teleport & Twin Portal* — **eksklusif Teleport sejati**).

> **Validasi Wajib Teleport (`Void` & `Chrono`):** Server wajib cek `distance <= maxRange`, lakukan `Workspace:Raycast` halangan dinding & `ArenaBoundary`, serta kirim **telegraph visual `0.25–0.35 detik`** sebelum perpindahan.

### C. Dual Combine System & Evolusi 3 Tier
- **6 Live Reactions (`ArenaZoneService`):** `Wet+Lightning=Electro-Shock`, `Wet+Ice=Deep Freeze`, `Fire+Wind=Firestorm`, `Fire+Water=Steam Cloud`, `Fire+Toxic=Toxic Blast`, `Leaf+Water=Overgrowth`.
- **13 Fusion Hybrid (Garasi/Watch):** `Fire+Rock=Magma`, `Ice+Wind=Blizzard`, `Fire+Wind=Plasma/Solar`, `Lightning+Metal=Electromagnet`, `Water+Rock=Quicksand`, `Ice+Lightning=Superconductor`, `Toxic+Wind=Venom Mist`, `Toxic+Leaf=Blightthorn`, `Fire+Shadow=Darkflame`, `Gravity+Void=Event Horizon`, `Void+Light=Flash Warp`, `Void+Chrono=Paradox/Spacetime`, `Chrono+Light=Chrono Nova`.
- **Evolusi 3 Tier (`Base → Ascended [Water → Ice] → Awakened`):** Syarat **Level Skill** (dari PvE Farming) + **Evolution Core** (Boss PvE / Ranked / AFK Spot). Bonus stat Evolve **capped** di PvP.

### D. Rarity Watch, Rarity Skill & Formula Sinergi Part (`SynergyCalculator.luau`)
- **Rarity Jam Tangan (*Watch*):** Warna bezel HUD + bonus utilitas ringan (*capped*): `Common (+0%)`, `Uncommon (+5% MaxBoost)`, `Rare (+8% MaxBoost, +5% UltCharge)`, `Epic (+10% MaxBoost, +8% UltCharge, buka slot Fusion)`, `Legendary (+12% MaxBoost, +10% UltCharge, +10% cepat Summon/Recall)`.
- **Rarity Skill vs Level Skill:** *Rarity Skill* menentukan variasi perilaku/pola serangan, sedangkan **Level Skill** (naik lewat PvE Farming) memberi *scaling* damage/CD yang di-cap pada mode Ranked.
- **Formula Sinergi 4 Part (`EffectivePower = BasePowerSum × Multiplier`):**
  - `BasePower`: `Common=12`, `Uncommon=16`, `Rare=22`, `Epic=30`, `Legendary=44`.
  - `Full Synergy` (`×1.30`) + aktifkan `ComboId` konkret:
    - `DriftFlow` (`≥3` tag `Drift`): stabilitas drift meningkat + isi Ultimate Gauge `+18%` saat drift.
    - `HeavyJuggernaut` (`≥3` tag `Heavy`): bonus knockback *ramming* `+20%` + reduksi knockback masuk.
    - `BurstOverdrive` (`≥3` tag `Burst`): regen energi Boost `+15%` + bonus *burst* skill pertama setelah Boost.
    - `ElementalResonance` (`≥2` part bertag elemen sama dengan mobil): durasi zona/efek elemen bawaan `+20%`.
  - `Neutral` (`×1.00`) vs `Conflict` (`×0.85`, tanpa combo).
  - **Uji Kasus Wajib:** `[Epic, Rare, Common, Common]` Full Synergy (`98.8 + Combo`) vs `[Epic×4]` Conflict (`102.0`) → bisa menang lewat combo & skill; `[Legendary, Epic, Epic, Rare]` Conflict (`107.1`) vs `[Rare, Uncommon, Common, Common]` Full Synergy (`80.6`) → tetap unggul `+33%`.

### E. Slot Elemen, Gacha (`Normal` vs `Lucky`), Redeem Code & `PolicyService`
- **Slot:** Slot 1 gratis (pilih 1 dari 4 Starter: `Fire`, `Water`, `Wind`, `Rock`), Slot 2 gratis via milestone Level/Misi, Slot 3+ Robux Gamepass. Tampilkan proteksi *Keep/Replace* sebelum menimpa elemen langka!
- **Normal Spin** (Koin / Token Misi): `Starter 68%`, `Advanced 24%`, `Eclipse 6.5%`, `Cosmic 1.5%`; Pity `10` (min. Advanced), `50` (min. Eclipse+).
- **Lucky Spin** (Level kelipatan 10, Misi Khusus/Boss, Robux DevProduct, Redeem Code): `Advanced 50%`, `Eclipse 35%`, `Cosmic 15%` (`0% Starter`); Pity `5` (min. Eclipse), `20` (garansi Cosmic).
- **Kepatuhan Roblox:** Tampilkan odds & pity terbuka di UI Gacha + cek `PolicyService:GetPolicyInfoForPlayerAsync(player).ArePaidRandomItemsRestricted` di server untuk menyembunyikan pembelian Lucky Spin via Robux di wilayah terbatas (jalur gratis tetap aktif). Redeem Code 100% server-validated & dicatat di `DataStore`.

---

## 5. Kontrak Integrasi Arena 3D & Hub/Farming (`CollectionService` Tags)

Saat GPT membuat atau mengimpor map 3D (termasuk **Arena Battle League Anime** dari `docs/concepts/arena_anime/watchcar_arena_4view_sheet.png`):
- **Skala Arena PvP:** Diameter lantai `~180 studs` (Watch-Dial tengah `~120 studs`, jalur luar `~28 studs`), Energy Barrier `~10–12 studs`, 4 Master Control Podium diagonal (elevasi `~16 studs`) dengan 4 terowongan keluar mobil, 4 Boost Pad diagonal, 4 Jump Ramp rendah (`~5–6 studs`, `~18°`) di N/S/E/W, 12 rusuk atap (`diameter luar ~300 studs`), Floating Ring Jumbotron di atas.
- **Aturan 8 Spawn untuk Mode FFA (4–8 Pemain):** Wajib menyediakan **8 titik `LaunchSpawn`** di Arena PvP — **4 titik primer** di mulut terowongan bawah Master Podium (diagonal) + **4 titik sekunder** di tepi lintasan luar (N/S/E/W) agar 8 mobil tidak bertumpuk saat start FFA!
- **Daftar `CollectionService` Tags Standar Lintas-Map:**
  - **Di `PvPArena`:** `LaunchSpawn` (atribut `SpawnIndex: 1..8`), `MasterPodium` (`1..4`), `BoostPad`, `JumpRamp`, `ArenaBoundary`.
  - **Di `Hub`:** `ShopTerminal`, `GarageTerminal`, `GachaMachine`, `RedeemTerminal`, `AfkZone`, `PvpQueuePortal` (atribut `Mode`), `FarmingPortal` (atribut `MinLevel`, `ZoneTier`).
  - **Di `PvEFarming`:** `FarmingZoneBarrier` (atribut `ZoneTier: 1..4`, `MinLevel`), `NpcSpawnPoint` (atribut `ZoneTier`, `NpcRank: "Minion" | "Elite" | "Boss"`), `ReturnHubPortal`.

---

## 6. Rencana Kerja Bertahap (Prompt Lanjutan untuk GPT)

### Phase 1 — Multi-Place Foundation, Core RC Physics, FPP/TPP, Shift-Lock, Watch HUD & 4 Elemen Starter
> *"Kerjakan Phase 1 untuk `gameRblx` sesuai `GPT_IMPLEMENTATION_BRIEF.md`: (1) Buat `PlaceConfig.luau` (`Hub` / `PvPArena` / `PvEFarming` + Studio single-place fallback) & refactor `src/server/init.server.luau` agar memuat service sesuai `ServerRole`; (2) Buat Custom Raycast + LinearVelocity RC Car Controller di client dengan auto-upright & penalti kerusakan `Engine`/`Tires`; (3) Perbaiki `WatchController.luau` agar `V` = toggle FPP/TPP, `Shift` = Shift-Lock Target + reticle 3D + orbit `A/D`, `Space` = Elemental Dodge, `F` = Summon/Recall; (4) Buat `WatchHudController.luau` bulat ringkas pojok kiri atas (`~120px`, integrasi `UiAssetCatalog` + fallback) + hotbar skill bawah + floating damage `BillboardGui`; (5) Buat `ElementRegistry.luau` + `ArenaZoneService.luau` untuk 4 elemen Starter (`Fire`, `Water`, `Wind`, `Rock`) & reaksi dasar, serta upgrade `CombatService.luau` dengan proyektil/raycast spasial yang mendeteksi kerusakan 4 bagian mobil."*

### Phase 2 — Hub Services (Shop, Garasi, Gacha, Redeem Code), `SynergyCalculator` & Cross-Place DataStore
> *"Kerjakan Phase 2: (1) Buat `PlayerDataService.luau` (session-locked DataStore aman lintas-Place dengan `SaveAndRelease` sebelum teleport + fallback Studio) untuk Slot Elemen, Watch Rarity, Level Akun (unlock Slot 2 & Lucky Spin kelipatan 10), Inventory Part, Koin, Pity Counter, & RedeemedCodes; (2) Buat `SynergyCalculator.luau` sesuai rumus Base Power Floor + Capped Synergy & 4 `ComboId` konkret (`DriftFlow`, `HeavyJuggernaut`, `BurstOverdrive`, `ElementalResonance`) lalu integrasikan ke `VehicleService.luau`; (3) Buat `ShopService.luau`, `GachaService.luau`, & `RedeemCodeService.luau` di Hub lengkap cek `PolicyService.ArePaidRandomItemsRestricted`; (4) Buat UI Toko/Garasi/Gacha memakai `UiAssetCatalog.luau` + tambahkan 4 elemen Kelas 2 (`Lightning`, `Metal`, `Leaf`, `Toxic`)."*

### Phase 3 — `PvEFarming` Place (Zona Level-Gated Tier 1–4), NPC Aura Jahat, Level per Skill, Evolusi & Fusion
> *"Kerjakan Phase 3: (1) Buat `PortalTeleportService.luau` (Hub ↔ PvEFarming) & `FarmingZoneGateService.luau` yang memvalidasi `AccountLevel >= MinLevel` di server untuk 4 tingkatan zona farming (`Lv.1+`, `Lv.10+`, `Lv.25+`, `Lv.50+`); (2) Buat `NpcEvilAuraService.luau` berbasis tag `NpcSpawnPoint` dengan AI `Minion`, `Elite`, dan `Boss`; (3) Implementasikan `SkillLevelService.luau` (EXP khusus per skill) & `QuestService.luau`; (4) Implementasikan Evolusi 3 Tier (termasuk `Water → Ice` dengan *Ice Slide* & capped stat) serta sistem Fusion 13 elemen Hybrid."*

### Phase 4 — `PvPArena` ReservedServer, `MemoryStoreService` Matchmaking, PvP Casual/Ranked & FFA (4–8)
> *"Kerjakan Phase 4: (1) Buat `MatchmakingService.luau` di Hub memakai `MemoryStoreService` + `TeleportService` untuk mencocokkan antrean lintas-server (`Casual 1v1/2v2`, `Ranked`, `FFA 4–8`) lalu teleport grup (setelah `SaveAndRelease` DataStore) ke `ReservedServer` Place `PvPArena`; (2) Upgrade `MatchService.luau` khusus `ServerRole == "PvPArena"` memakai 8 titik `LaunchSpawn` & 4 `MasterPodium`, scoreboard akhir, update rating Ranked, & tombol kembali ke Hub / Play Again."*

### Phase 5 — Kelas Eclipse & Cosmic, AFK Spot di Hub, Monetisasi Robux & Integrasi 3D Final
> *"Kerjakan Phase 5: (1) Tambahkan 5 elemen khusus (`Shadow`, `Light`, `Gravity`, `Chrono`, `Void`) di `ElementRegistry.luau` lengkap validasi server `maxRange` + raycast dinding + telegraph `0.3s`; (2) Buat `AfkSpotService.luau` di Hub berbasis tag `AfkZone` tervalidasi server; (3) Hubungkan `MarketplaceService` (Gamepass Slot 3+, DevProduct Lucky Spin patuh `PolicyService`, Watch/Car Skins) & loader otomatis model 3D dari `ReplicatedStorage.Models` sebagai pengganti blockout."*
