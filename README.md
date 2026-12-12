# gameRblx

**Game Roblox battle PvP mobil modifikasi yang dikendalikan melalui Jam Tangan (Watch Car) — dengan kamera FPP/TPP, Shift-Lock, 4 Kelas Elemen (`Water → Evolve: Ice`), Sistem Slot & Gacha (`Normal Spin` & `Lucky Spin`), Redeem Code, Combine (Fusion & Reaction) & Evolve 3 Tier, Rarity & Sinergi Part, PvE Mobil Aura Jahat, Ranked, FFA 4–8 Pemain, dan AFK Spot.**

> Dokumentasi desain lengkap tersedia di [`docs/GAME_DESIGN.md`](docs/GAME_DESIGN.md).

---

## Konsep Visual (Approved Art Direction)

Acuan gaya visual final (*3D Mesh / Blender target*) terinspirasi **Watch Car** versi lebih tajam dan futuristik:

### Roster Lengkap 14 Mobil Elemen (4 Kelas + Bentuk Evolusi `Water → Ice`)
![All 14 Watch Car Roster](docs/concepts/watch_car_all_14_roster.jpg)

*(Eksplorasi 6 alternatif desain per elemen: [`docs/CONCEPT_ALTERNATIVES.md`](docs/CONCEPT_ALTERNATIVES.md) • Close-up batch awal: [Batch 1](docs/concepts/watch_car_concept_sheet.jpg) • [Batch 2](docs/concepts/watch_car_standard_cars_sheet.jpg) • [Batch 3](docs/concepts/watch_car_special_cars_sheet.jpg))*

### 4 Slot Part Modular (`Armor`, `Engine`, `Tires`, `Core` — Rare → Epic → Legendary)
![Watch Car Modular Parts Concept Art Sheet](docs/concepts/watch_car_parts_concept_sheet.jpg)

---

## Preview Aset Kasar (Blockout 3D Playable Placeholder)

Model blockout Luau sementara yang otomatis terpasang ke soket modular untuk kebutuhan playtest sebelum aset `.fbx` / `MeshPart` final di-import ke Roblox Studio:

### 14 Mobil Elemen (Base + Evolve `Ice`)
![14 Watch Car Elemental Blockout Models](docs/previews/cars_14_preview.png)

### 20 Part Modular (4 Slot × 5 Rarity)
![20 Modular Car Parts Blockout](docs/previews/parts_20_preview.png)

---

## Progress & Roadmap

- [x] **Phase 0: Perencanaan & Fondasi Rojo**
  - Setup struktur proyek Rojo (`default.project.json`), `.gitignore`, & kerangka awal `src/`
  - Finalisasi dokumen desain [`docs/GAME_DESIGN.md`](docs/GAME_DESIGN.md) (4 Kelas Elemen, `Water → Evolve: Ice`, Slot & Gacha Normal/Lucky Spin, Redeem Code, FPP/TPP, Shift-Lock, Watch HUD ringkas)
- [x] **Phase 0.5: Aset Kasar (Blockout 3D) & Acuan Konsep Visual**
  - Katalog mobil & **20 Part Modular** (`Armor`, `Engine`, `Tires`, `Core` × 5 rarity) + procedural 3D blockout builder & **Asset Showroom**
  - Konsep visual resmi (`docs/concepts/`) & eksplorasi 6 alternatif/elemen ([`docs/CONCEPT_ALTERNATIVES.md`](docs/CONCEPT_ALTERNATIVES.md))
- [ ] **Phase 1: Core RC Physics, FPP/TPP, Shift-Lock, `ElementRegistry` & Watch HUD**
  - Kendali mobil RC + penalti kerusakan 4 bagian (`Armor`, `Engine`, `Core`, `Tires`)
  - Kamera FPP/TPP (`V`) + Shift-Lock target (`Shift`)
  - Watch HUD bulat ringkas & clean di pojok kiri atas + hotbar skill bawah
  - Fondasi `ElementRegistry` + **4 Elemen Starter** (*Fire*, *Water*, *Wind*, *Earth*) & reaksi arena dasar
- [ ] **Phase 2: Sistem Slot, Gacha (Normal/Lucky Spin), Redeem Code, Sinergi Part & DataStore**
  - Slot 1 gratis (pilih 1 dari 4 Starter), Slot 2 gratis via level/progresi, Slot 3+ via Robux Gamepass
  - Gacha Normal Spin (koin/misi) & Lucky Spin (level kelipatan 10, misi khusus, Robux DevProduct, Redeem Code) + kepatuhan `PolicyService`
  - Kalkulator Rarity & Sinergi Part, Kelas 2 Advanced (*Lightning*, *Metal*, *Nature*, *Toxic*), Garasi, & *session-locked DataStore*
- [ ] **Phase 3: PvE Mobil Aura Jahat (NPC), Level per Skill, Misi & Evolusi Elemen**
  - NPC mobil aura jahat bertingkat + Boss NPC, sistem Misi/Daily Quest, EXP per skill, **Evolve Tier 2–3 (`Water → Ice`, dll.)**, & **Fusion**
- [ ] **Phase 4: Mode PvP Casual, Ranked & Arena FFA (4–8 Pemain)**
  - Match loop, matchmaking Ranked, & Arena FFA 4–8 pemain
- [ ] **Phase 5: Kelas 3–4 (`Eclipse` & `Cosmic`), AFK Spot, Skin & Polish**
  - `Shadow`, `Light`, `Gravity`, `Chrono`, `Void`, zona AFK server-validated, Robux monetisasi (`MarketplaceService`), skin jam/mobil, VFX/SFX, & aset 3D final

---

## Arsitektur Folder

```text
gameRblx/
├── default.project.json                 # Mapping Rojo ke ReplicatedStorage, ServerScriptService, StarterPlayerScripts
├── docs/
│   └── GAME_DESIGN.md                   # Blueprint lengkap mekanik, rumus balance, & arsitektur fitur
├── src/
│   ├── shared/                          # ReplicatedStorage.Shared
│   │   ├── Types.luau                   # Tipe data Luau (--!strict)
│   │   ├── Config.luau                  # Konfigurasi match, rarity power/color, default loadout, showroom
│   │   ├── Remotes.luau                 # Helper inisialisasi & akses RemoteEvent
│   │   ├── Catalogs/
│   │   │   ├── CarCatalog.luau          # Katalog 14 mobil elemen (9 Dasar + 5 Khusus)
│   │   │   └── PartCatalog.luau         # Katalog 20 part modular (4 slot × 5 rarity)
│   │   └── Assets/
│   │       ├── BlockoutPrimitives.luau  # Helper Part/Wedge/Socket/WeldConstraint/BillboardGui
│   │       ├── PartBlockoutBuilder.luau # Builder model 3D kasar untuk 20 part modular
│   │       ├── CarBlockoutBuilder.luau  # Builder 14 chasis mobil elemen + assembler 4 part
│   │       └── AssetShowroomBuilder.luau# Generator showroom inspeksi 14 mobil & 20 part di Workspace
│   ├── server/                          # ServerScriptService.Server
│   │   ├── init.server.luau             # Bootstrap server + spawn AssetShowroom otomatis
│   │   └── Services/
│   │       ├── VehicleService.luau      # State mobil, kerusakan 4 part, & spawn/rakit model 3D
│   │       ├── CombatService.luau       # Validasi serangan & broadcast event combat
│   │       ├── WatchService.luau        # Penerima perintah jam tangan & cooldown server
│   │       └── MatchService.luau        # Siklus fase match
│   └── client/                          # StarterPlayer.StarterPlayerScripts.Client
│       ├── init.client.luau             # Bootstrap client
│       └── Controllers/
│           └── WatchController.luau     # Input jam tangan & sinkronisasi state mobil
├── .gitignore
└── README.md
```

> **Catatan:** `default.project.json` tidak menimpa `Workspace` agar map 3D dan model buatanmu di Roblox Studio tetap aman saat sinkronisasi Rojo.

---

## Cara Melihat Aset Kasar Mobil & Part di Roblox Studio

1. Jalankan sinkronisasi Rojo dari root proyek:
   ```bash
   rojo serve
   ```
   Lalu klik **Connect** pada plugin Rojo di Roblox Studio.
2. **Opsi A — Play Mode (Otomatis):** Tekan **Play / Run** di Roblox Studio. Server otomatis memunculkan **`Workspace.AssetShowroom`** (di koordinat `0, 0.5, -75`) berisi seluruh **14 Mobil Elemen** dan **20 Part Modular**, serta menekan **`F`** akan memanggil mobil modifikasimu tepat di depan karakter.
3. **Opsi B — Edit Mode (Command Bar):** Tempel baris ini di **Command Bar** Roblox Studio untuk langsung memunculkan dan mengedit model di Viewport tanpa menekan Play:
   ```lua
   require(game.ReplicatedStorage.Shared.Assets.AssetShowroomBuilder).BuildShowroom(Vector3.new(0, 0.5, 0))
   ```
   Untuk menghapus showroom sementara:
   ```lua
   require(game.ReplicatedStorage.Shared.Assets.AssetShowroomBuilder).ClearShowroom()
   ```
