# gameRblx

**Game Roblox battle PvP mobil modifikasi yang dikendalikan melalui Jam Tangan (Watch Car) — dengan kamera FPP/TPP, Shift-Lock, 14 elemen (9 Dasar + 5 Khusus) lengkap dengan Combine (Fusion & Reaction) & Evolve 3 Tier, sistem rarity & sinergi part, PvE mobil aura jahat, Ranked, FFA 4–8 pemain, dan AFK Spot.**

> Dokumentasi desain lengkap tersedia di [`docs/GAME_DESIGN.md`](docs/GAME_DESIGN.md).

---

## Konsep Visual (Approved Art Direction)

Acuan gaya visual final (*3D Mesh / Blender target*) terinspirasi **Watch Car** versi lebih tajam dan futuristik:

### Mobil Elemen — Batch 1 (`Ice`, `Fire`, `Wind`, `Void`)
![Watch Car Concept Art Sheet](docs/concepts/watch_car_concept_sheet.jpg)

### Mobil Elemen Dasar — Batch 2 (`Earth`, `Lightning`, `Water`, `Metal`, `Toxic`, `Nature`)
![Watch Car Standard Elements Concept Art Sheet](docs/concepts/watch_car_standard_cars_sheet.jpg)

### Mobil Elemen Khusus — Batch 3 (`Shadow`, `Light`, `Gravity`, `Chrono`)
![Watch Car Special Elements Concept Art Sheet](docs/concepts/watch_car_special_cars_sheet.jpg)

### 4 Slot Part Modular (`Armor`, `Engine`, `Tires`, `Core` — Rare → Epic → Legendary)
![Watch Car Modular Parts Concept Art Sheet](docs/concepts/watch_car_parts_concept_sheet.jpg)

---

## Preview Aset Kasar (Blockout 3D Playable Placeholder)

Model blockout Luau sementara yang otomatis terpasang ke soket modular untuk kebutuhan playtest sebelum aset `.fbx` / `MeshPart` final di-import ke Roblox Studio:

### 14 Mobil Elemen (9 Dasar + 5 Khusus)
![14 Watch Car Elemental Blockout Models](docs/previews/cars_14_preview.png)

### 20 Part Modular (4 Slot × 5 Rarity)
![20 Modular Car Parts Blockout](docs/previews/parts_20_preview.png)

---

## Progress & Roadmap

- [x] **Phase 0: Perencanaan & Fondasi Rojo**
  - Setup struktur proyek Rojo (`default.project.json`), `.gitignore`, & kerangka awal `src/`
  - Finalisasi dokumen desain [`docs/GAME_DESIGN.md`](docs/GAME_DESIGN.md)
- [x] **Phase 0.5: Aset Kasar (Blockout 3D) 14 Mobil & 20 Part Modular**
  - Katalog **14 Mobil Elemen** (9 Elemen Dasar + 5 Elemen Khusus) & **20 Part Modular** (4 slot: `Armor`, `Engine`, `Tires`, `Core` × 5 rarity: `Common`–`Legendary`)
  - Procedural 3D blockout builder (`CarBlockoutBuilder`, `PartBlockoutBuilder`, `BlockoutPrimitives`) lengkap dengan soket standar (`Socket_Armor`, `Socket_Engine`, `Socket_Core`, `Socket_Tires_FL/FR/RL/RR`, `Socket_FPP`, `Socket_TPP`, `Socket_Aura`)
  - **Asset Showroom (`AssetShowroomBuilder`)** untuk inspeksi langsung semua 14 mobil & 20 part di Roblox Studio + integrasi spawn 3D di `VehicleService`
- [ ] **Phase 1: Core RC Physics, FPP/TPP, Shift-Lock, ElementRegistry & Watch HUD**
  - Kendali mobil RC + penalti kerusakan 4 bagian (`Armor`, `Engine`, `Core`, `Tires`)
  - Kamera FPP/TPP (`V`) + Shift-Lock target (`Shift`)
  - Watch HUD bulat ringkas & clean di pojok kiri atas + hotbar skill bawah
  - Fondasi modular `ElementRegistry` + 4 elemen inti (*Es*, *Api*, *Angin*, *Batu*) & reaksi arena dasar
- [ ] **Phase 2: Sistem Rarity, Sinergi Part, Ekspansi Elemen & Garasi (+ DataStore)**
  - Klasifikasi rarity (`Common`–`Legendary`) + kalkulator sinergi & efek combo unik
  - Ekspansi 5 elemen dasar lainnya (*Petir*, *Air*, *Metal*, *Racun*, *Alam*) + sistem **Fusion & Reaction**
  - UI Garasi & penyimpanan data pemain (*session-locked DataStore*)
- [ ] **Phase 3: PvE Mobil Aura Jahat (NPC), Level per Skill & Evolusi Elemen**
  - NPC mobil aura jahat bertingkat + Boss NPC, sistem EXP per skill, & **Evolve Tier 2–3**
- [ ] **Phase 4: Mode PvP Casual, Ranked & Arena FFA (4–8 Pemain)**
  - Match loop, matchmaking Ranked, & Arena FFA 4–8 pemain
- [ ] **Phase 5: 5 Elemen Khusus, AFK Spot, Skin & Polish**
  - 5 Elemen Khusus (*Shadow*, *Light*, *Gravity*, *Chrono*, *Void*), zona AFK drop item & Evolution Core (validasi server), skin jam/mobil, VFX/SFX, & aset 3D final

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
