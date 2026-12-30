# GPT / Codex Implementation Brief — `gameRblx` (Watch Car Battle PvP)

> **Tujuan Dokumen Ini:** Memberikan kontrak kode **Roblox Luau (`--!strict`) + Rojo** yang 100% selaras dengan arsitektur **Multi-Place Roblox (`Hub` + `PvPArena` + `PvEFarming`)** dan **seluruh map yang SUDAH dibangun** di repo ini, sehingga **GPT / Codex fokus penuh pada kode gameplay** (fisika RC, kamera FPP/TPP, Shift-Lock, Watch HUD, sistem elemen, sinergi part, DataStore, Gacha/Shop, NPC PvE, & Matchmaking) **TANPA mengarang ulang atau merusak geometri map 3D**.

---

## 0. Prompt Pembuka Siap Copy-Paste ke GPT (Fokus Kode Gameplay)

Salin blok di bawah ini sebagai **pesan pertama** saat memulai sesi coding dengan GPT (lampirkan `docs/GPT_IMPLEMENTATION_BRIEF.md` dan `docs/gameRblx_Game_Design_Summary.pdf`):

```text
Kamu adalah Senior Roblox Studio & Luau Architect untuk proyek game "gameRblx" (Watch Car Battle PvP).
Baca dan patuhi seluruh spesifikasi di dokumen GPT_IMPLEMENTATION_BRIEF.md ini.

ATURAN WAJIB (SANGAT PENTING):
1. JANGAN membuat ulang, menghapus, atau mengarang geometri map 3D! Ketiga map (Hub Lobby, PvP Battle League Arena gaya anime + model 3D watch_car_arena.glb, dan PvE Farming World 4 Tier) SUDAH ADA di repo (`HubMapBuilder.luau`, `ArenaMapBuilder.luau`, `PvEFarmingMapBuilder.luau`) lengkap dengan tag `CollectionService` dan `PlaceConfig.luau`. Tugasmu HANYA menulis kode gameplay Luau yang menempel ke tag-tag tersebut!
2. Gunakan Luau `--!strict` dan struktur Rojo (`default.project.json` TIDAK boleh menimpa Workspace).
3. Patuhi arsitektur Multi-Place yang SUDAH aktif di `src/shared/PlaceConfig.luau` & `src/server/init.server.luau` (`ServerRole = "Hub" | "PvPArena" | "PvEFarming"`).
4. Integrasikan ke modul yang SUDAH ADA di `src/shared`, `src/server`, dan `src/client` — gunakan nama elemen resmi `Rock` (Batu) dan `Leaf` (Daun) sesuai `Types.luau`, `CarCatalog.luau`, dan `PartCatalog.luau`.
5. Semua logika penting (damage, cooldown, teleport raycast, level-gate portal, gacha RNG & pity, redeem code, AFK reward, cross-place session-locked DataStore) WAJIB 100% server-authoritative.
6. Watch HUD WAJIB ringkas di pojok kiri atas (seukuran minimap ~110-130px PC / ~92-104px Mobile), TIDAK menutupi tengah layar; Skill CD/Ultimate di hotbar bawah; damage berupa floating BillboardGui.
7. Kerjakan 1 Phase per iterasi, verifikasi rapi, jangan lompat semua sekaligus.

Konfirmasi bahwa kamu memahami aturan di atas (termasuk TIDAK mengarang ulang map 3D), lalu kita mulai dari Phase 1.
```

---

## 1. Arsitektur Server Multi-Place & 3 Map yang SUDAH TERSEDIA di Repo

Repo ini sudah menerapkan pola **1 Roblox Experience = 3 Tipe Place** menggunakan router **`src/shared/PlaceConfig.luau`** dan bootstrap kondisional **`src/server/init.server.luau`** (`Workspace:GetAttribute("ServerRole")`).

### A. 3 Role Server & Map Bawaan (Sudah Dibangun & Siap Pakai!)

| `ServerRole` | Map & Aset Visual yang SUDAH Ada di Repo | Isi & Tag `CollectionService` yang Sudah Terpasang |
| --- | --- | --- |
| **`"Hub"`** *(Spawn Awal — Safe Zone)* | • Konsep: `docs/concepts/maps/hub_lobby_concept.jpg`<br>• Luau Builder: `src/shared/Assets/HubMapBuilder.luau` (`Workspace.HubLobbyMap`) | Pusat plaza melingkar dengan **AFK Watch Charging Plaza** di tengah (`AfkZone`), 4 paviliun (`ShopTerminal`, `GarageTerminal`, `GachaMachine`, `RedeemTerminal` + `QuestBoard`), `LeaderboardWall`, `PvpQueuePortal`, & `FarmingPortal` (semua sudah punya `ProximityPrompt`!). `MatchService` TIDAK berjalan di Hub. |
| **`"PvPArena"`** *(Sub-Place Privat per Match)* | • Konsep 4 sudut anime: `docs/concepts/arena_anime/01..04`<br>• Model 3D Blender siap import: **`assets/3d/map/watch_car_arena.glb`** (73 mesh modular, max part `<7.000` tris!)<br>• Luau Builder: `src/shared/Assets/ArenaMapBuilder.luau` (`Workspace.PvPArenaMap`) | Stadion kubah bundar terang-futuristik ala anime *Watch Car*: Watch-Dial cyan, trek luar bergaris putus-putus, 4 **Master Podium** diagonal (`MasterPodium` 1..4) di atas 4 terowongan keluar, **8 titik `LaunchSpawn`** (`SpawnIndex 1..8`, `IsPrimary`) untuk Duel & FFA 4–8, 4 `BoostPad`, 4 `JumpRamp`, & `ArenaBoundary`. (Tanpa AFK Plaza!) |
| **`"PvEFarming"`** *(Sub-Place Berburu NPC Aura Jahat)* | • Konsep: `docs/concepts/maps/pve_farming_concept.jpg`<br>• Luau Builder: `src/shared/Assets/PvEFarmingMapBuilder.luau` (`Workspace.PvEFarmingMap`) | 4 Tingkatan Zona Farming terhubung jalan layang & gerbang energi terkunci Level (`FarmingZoneBarrier` dengan atribut `ZoneTier` & `MinLevel`), pad spawn NPC (`NpcSpawnPoint` dengan `ZoneTier` & `NpcRank`), dan `ReturnHubPortal`:<br>• **Tier 1 (`Lv. 1+`):** *Street Outskirts* (`Minion`)<br>• **Tier 2 (`Lv. 10+`):** *Neon Industrial* (`Elite`, `Boss`)<br>• **Tier 3 (`Lv. 25+`):** *Corrupted Highway* (`Elite`, `Boss`)<br>• **Tier 4 (`Lv. 50+`):** *Abyssal Citadel* (`Elite`, `ApexBoss`) |

> **Catatan Testing di Roblox Studio:** Cukup ubah `PlaceConfig.StudioRole = "Hub" | "PvPArena" | "PvEFarming"` (atau `PlaceConfig.StudioBuildAllMaps = true`) di `src/shared/PlaceConfig.luau` untuk langsung melihat dan mengetes tiap Place di Roblox Studio. Jika developer sudah meng-import `watch_car_arena.glb` ke `Workspace.PvPArenaMap`, `init.server.luau` otomatis menghormati map `.glb` tersebut tanpa menimpanya!

### B. Aturan Cross-Place Data & Matchmaking (Anti-Dupe & Anti-Lag)
1. **Cross-Place Session-Locked `DataStore` (`ProfileStore`):**
   - Sebelum `TeleportService:TeleportAsync` dipanggil (`Hub → PvPArena`, `Hub → PvEFarming`, atau kembali ke `Hub`), server asal **wajib menyimpan & melepas session lock** (`SaveAndRelease`) agar tidak terjadi *rollback* atau duplikasi item/koin.
   - Jangan pernah percaya `TeleportData` untuk koin, inventory, atau level — server tujuan selalu membaca data otoritatif dari `DataStore`. (`TeleportData` hanya untuk metadata seperti `Mode`, `TargetZoneTier`, `MatchId`.)
2. **Validasi Gerbang Level Ganda (`PlaceConfig.CanEnterFarmingZone`):**
   - Validasi `accountLevel >= zone.MinLevel` wajib dicek di server Hub saat memilih portal **DAN** dicek ulang oleh `FarmingZoneGateService` di server `PvEFarming` terhadap tag `FarmingZoneBarrier`.
3. **Matchmaking Lintas-Server (`MemoryStoreService`):**
   - Antrean `Casual1v1`, `Casual2v2`, `Ranked`, dan `FFA` (4–8 pemain) dari berbagai server Hub dipasangkan lewat `MemoryStoreService`, lalu dikirim ke `ReservedServer` `"PvPArena"`.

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

## 3. Audit Codebase Existing (21 File Luau `--!strict` — Jangan Duplikasi!)

Struktur Rojo aktif (`default.project.json`):
- `ReplicatedStorage.Shared` ← `src/shared`
- `ServerScriptService.Server` ← `src/server`
- `StarterPlayer.StarterPlayerScripts.Client` ← `src/client`
- **`Workspace` sengaja TIDAK dipetakan di Rojo** agar map 3D buatan Roblox Studio tetap aman.

| Path | Status & Kontrak Existing | Tugas GPT Selanjutnya |
| --- | --- | --- |
| `src/shared/Types.luau` | Sudah berisi `ServerRole`, `PvpMode`, `NpcRank`, `FarmingZoneDef`, `ElementId` (**`"Rock"`** & **`"Leaf"`**), `Rarity`, `ElementClass`, `CarModLoadout`, `CarPartIntegrity`, `CarRuntimeState`, dll. | Perluas tipe tambahan secara *backwards-compatible* (`PlayerProfile`, `SynergyResult`, `WatchRarity`, dll.). |
| `src/shared/PlaceConfig.luau` | **SUDAH ADA:** Pemetaan `PlaceIds`, `StudioRole`, `FarmingZones` (Tier 1–4), `GetCurrentRole()`, & `CanEnterFarmingZone(level, tier)`. | Gunakan langsung di seluruh service server & portal! |
| `src/shared/Config.luau` | Baseline `Match`, `Vehicle`, `Watch.Cooldowns`, `RarityPower` (`12/16/22/30/44`), `RarityColors`, `DefaultLoadout`, `Map`, `Showroom`. | Tambahkan tabel Watch Rarity, Gacha odds/pity, & Synergy combo di sini. |
| `src/shared/Remotes.luau` | `Remotes.GetFolder()`, `Remotes.GetEvent(name)` + `RemoteNames`. | Daftarkan semua RemoteEvent/RemoteFunction baru lewat modul ini. |
| `src/shared/Catalogs/CarCatalog.luau` | 13 mobil Stage-1 (`RockCar` & `LeafCar`) + `IceCar` (`EvolvesFrom="Water"`). | Gunakan `CarCatalog.Get(carId)` sebagai satu-satunya katalog mobil. |
| `src/shared/Catalogs/PartCatalog.luau` | 20 part modular (`4 Slot × 5 Rarity`) lengkap dengan `BasePower` & `Tags` (`"Rock"`, `"Leaf"`). | Gunakan untuk Shop, Garasi, & `SynergyCalculator`. |
| `src/shared/Catalogs/UiAssetCatalog.luau` | Registry 5 aset 2D GUI ForgeGUI + `HasUploadedAsset(id)`. | Baca `RobloxAssetId`; jika `""`, tampilkan fallback UI vektor rapi. |
| `src/shared/Assets/HubMapBuilder.luau` | **SUDAH ADA:** Map Hub Lobby lengkap tag `AfkZone`, `ShopTerminal`, `GarageTerminal`, `GachaMachine`, `RedeemTerminal`, `QuestBoard`, `PvpQueuePortal`, `FarmingPortal`. | **JANGAN ubah geometri** — tempelkan listener `ProximityPrompt` / `CollectionService:GetTagged(...)` dari service Hub! |
| `src/shared/Assets/ArenaMapBuilder.luau` | **SUDAH ADA:** Map Arena Anime bundar (sesuai `watch_car_arena.glb` & 4 konsep anime) lengkap 8 `LaunchSpawn`, 4 `MasterPodium`, 4 `BoostPad`, 4 `JumpRamp`, `ArenaBoundary`. | **JANGAN ubah geometri** — baca tag `LaunchSpawn`, `BoostPad`, `JumpRamp`, `ArenaBoundary` dari kode gameplay! |
| `src/shared/Assets/PvEFarmingMapBuilder.luau` | **SUDAH ADA:** Map 4-Tier PvE Farming lengkap `FarmingZoneBarrier` (`ZoneTier`, `MinLevel`), `NpcSpawnPoint` (`ZoneTier`, `NpcRank`), `ReturnHubPortal`. | **JANGAN ubah geometri** — baca tag tersebut dari `FarmingZoneGateService` & `NpcEvilAuraService`! |
| `src/server/init.server.luau` | **SUDAH ADA:** Routing Multi-Place berdasarkan `PlaceConfig.GetCurrentRole()`, membangun map sesuai role, & `MatchService` hanya aktif di `"PvPArena"`. | Tinggal daftarkan service baru (Hub/PvP/PvE) di blok `if serverRole == ...` yang sudah tersedia. |
| `src/server/Services/VehicleService.luau` | State mobil, spawn/recall, `SetLoadout`, `ActivateBoost`, `ToggleShield`, `ApplyDamage` (penalti `Armor` sudah ada; fallback `"Fire"`). | Tambah penalti `Engine`/`Tires`/`Core`, `SynergyCalculator`, Watch Rarity, & loader `ReplicatedStorage.Models`. |
| `src/server/Services/WatchService.luau` | Validasi `WatchCommand`, cooldown server. | Tambah `Dodge`, `CastSkill`, `CastUltimate`, serta penalti CD saat `Parts.Core < 70%` / `< 30%`. |
| `src/server/Services/CombatService.luau` | Stub instant-hit by `targetUserId`. | Upgrade menjadi proyektil/raycast spasial tervalidasi server + deteksi 4 slot kerusakan + target NPC PvE. |
| `src/server/Services/MatchService.luau` | State machine 4 fase (hanya dipanggil saat `ServerRole == "PvPArena"`). | Hubungkan ke 8 `LaunchSpawn` & 4 `MasterPodium`, baca `TeleportData` mode, simpan hadiah, lalu kembalikan ke Hub. |
| `src/client/Controllers/WatchController.luau` | Input stub `F`, `LeftShift` (masih Boost!), `E`, `Q`. | **Fix Wajib di Phase 1:** Remap `LeftShift` → Shift-Lock Target, `V` → FPP/TPP, `Space` → Elemental Dodge, `F` → Summon/Recall, Boost → `R`/`B`/hotbar! |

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

## 5. Rencana Kerja Bertahap (Prompt Lanjutan untuk GPT — Murni Kode Gameplay)

### Phase 1 — Core RC Physics, FPP/TPP, Shift-Lock, Watch HUD & 4 Elemen Starter
> *"Kerjakan Phase 1 untuk `gameRblx` sesuai `GPT_IMPLEMENTATION_BRIEF.md` (JANGAN ubah map builder yang sudah ada): (1) Buat Custom Raycast + LinearVelocity RC Car Controller di client dengan auto-upright, interaksi tag `BoostPad`/`JumpRamp`, & penalti kerusakan `Engine`/`Tires`; (2) Perbaiki `WatchController.luau` agar `V` = toggle FPP/TPP, `Shift` = Shift-Lock Target + reticle 3D + orbit `A/D`, `Space` = Elemental Dodge, `F` = Summon/Recall, Boost di `R`/hotbar; (3) Buat `WatchHudController.luau` bulat ringkas pojok kiri atas (`~120px`, integrasi `UiAssetCatalog` + fallback) + hotbar skill bawah + floating damage `BillboardGui`; (4) Buat `ElementRegistry.luau` + `ArenaZoneService.luau` untuk 4 elemen Starter (`Fire`, `Water`, `Wind`, `Rock`) & reaksi dasar, serta upgrade `CombatService.luau` dengan proyektil/raycast spasial yang mendeteksi kerusakan 4 bagian mobil."*

### Phase 2 — Hub Services (Shop, Garasi, Gacha, Redeem Code), `SynergyCalculator` & Cross-Place DataStore
> *"Kerjakan Phase 2 (tempelkan ke tag `ShopTerminal`, `GarageTerminal`, `GachaMachine`, `RedeemTerminal` yang sudah ada di `HubMapBuilder.luau`): (1) Buat `PlayerDataService.luau` (session-locked DataStore aman lintas-Place dengan `SaveAndRelease` sebelum teleport + fallback Studio) untuk Slot Elemen, Watch Rarity, Level Akun (unlock Slot 2 & Lucky Spin kelipatan 10), Inventory Part, Koin, Pity Counter, & RedeemedCodes; (2) Buat `SynergyCalculator.luau` sesuai rumus Base Power Floor + Capped Synergy & 4 `ComboId` konkret (`DriftFlow`, `HeavyJuggernaut`, `BurstOverdrive`, `ElementalResonance`) lalu integrasikan ke `VehicleService.luau`; (3) Buat `ShopService.luau`, `GachaService.luau`, & `RedeemCodeService.luau` (aktif saat `ServerRole == "Hub"`) lengkap cek `PolicyService.ArePaidRandomItemsRestricted`; (4) Buat UI Toko/Garasi/Gacha memakai `UiAssetCatalog.luau` + tambahkan 4 elemen Kelas 2 (`Lightning`, `Metal`, `Leaf`, `Toxic`)."*

### Phase 3 — `PvEFarming` Services (Gerbang Level Tier 1–4), NPC Aura Jahat, Level per Skill, Evolusi & Fusion
> *"Kerjakan Phase 3 (tempelkan ke tag `FarmingPortal` di Hub serta `FarmingZoneBarrier`, `NpcSpawnPoint`, `ReturnHubPortal` yang sudah ada di `PvEFarmingMapBuilder.luau`): (1) Buat `PortalTeleportService.luau` (Hub ↔ PvEFarming dengan `SaveAndRelease`) & `FarmingZoneGateService.luau` yang memvalidasi `PlaceConfig.CanEnterFarmingZone(accountLevel, tier)` di server untuk 4 zona (`Lv.1+`, `Lv.10+`, `Lv.25+`, `Lv.50+`); (2) Buat `NpcEvilAuraService.luau` dengan AI `Minion`, `Elite`, `Boss`, dan `ApexBoss`; (3) Implementasikan `SkillLevelService.luau` (EXP khusus per skill) & `QuestService.luau` (tag `QuestBoard`); (4) Implementasikan Evolusi 3 Tier (termasuk `Water → Ice` dengan *Ice Slide* & capped stat) serta sistem Fusion 13 elemen Hybrid."*

### Phase 4 — `PvPArena` ReservedServer, `MemoryStoreService` Matchmaking, PvP Casual/Ranked & FFA (4–8)
> *"Kerjakan Phase 4 (tempelkan ke `PvpQueuePortal` di Hub dan 8 `LaunchSpawn` + 4 `MasterPodium` yang sudah ada di `ArenaMapBuilder.luau`): (1) Buat `MatchmakingService.luau` di Hub memakai `MemoryStoreService` + `TeleportService` untuk antrean lintas-server (`Casual1v1`, `Casual2v2`, `Ranked`, `FFA`) lalu teleport grup (setelah `SaveAndRelease`) ke `ReservedServer` Place `PvPArena`; (2) Upgrade `MatchService.luau` khusus `ServerRole == "PvPArena"` memakai 8 titik `LaunchSpawn`, scoreboard akhir, update rating Ranked (`LeaderboardWall` di Hub), & tombol kembali ke Hub / Play Again."*

### Phase 5 — Kelas Eclipse & Cosmic, AFK Spot di Hub, Monetisasi Robux & Integrasi 3D Final
> *"Kerjakan Phase 5: (1) Tambahkan 5 elemen khusus (`Shadow`, `Light`, `Gravity`, `Chrono`, `Void`) di `ElementRegistry.luau` lengkap validasi server `maxRange` + raycast dinding + telegraph `0.3s`; (2) Buat `AfkSpotService.luau` di Hub yang membaca tag `AfkZone` (validasi jarak server); (3) Hubungkan `MarketplaceService` (Gamepass Slot 3+, DevProduct Lucky Spin patuh `PolicyService`, Watch/Car Skins) & loader otomatis model 3D mobil dari `ReplicatedStorage.Models` sebagai pengganti blockout."*
