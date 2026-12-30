# gameRblx

**Game Roblox battle PvP mobil modifikasi yang dikendalikan melalui Jam Tangan (Watch Car) — dengan arsitektur server Multi-Place (`Hub Lobby` + `PvP Battle Arena` + `PvE Farming World` bertingkat level), kamera FPP/TPP, Shift-Lock, 4 Kelas Elemen (`Rock` & `Leaf`, `Water → Evolve: Ice`), Sistem Slot & Gacha (`Normal Spin` & `Lucky Spin`), Redeem Code, Combine & Evolve 3 Tier, Rarity & Sinergi Part, Ranked, FFA 4–8 Pemain, dan AFK Spot.**

> Dokumentasi desain lengkap: [`docs/GAME_DESIGN.md`](docs/GAME_DESIGN.md) • Rangkuman perencanaan PDF (7 halaman): [`docs/gameRblx_Game_Design_Summary.pdf`](docs/gameRblx_Game_Design_Summary.pdf) • Panduan Handoff Implementasi untuk GPT/Codex: [`docs/GPT_IMPLEMENTATION_BRIEF.md`](docs/GPT_IMPLEMENTATION_BRIEF.md).

---

## Studio 3D Cloud — Google Colab **G4 GPU** (`Blender 4.5 LTS` + `Hunyuan3D-2` + `Forge UI`)

[![Open In Colab (G4 GPU)](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Fayzz327/gameRblx/blob/main/tools/colab/watchcar_3d_g4_gpu.ipynb)

Untuk menghasilkan **model 3D `.glb` 13 mobil Stage-1 yang 100% presisi mengikuti gambar konsep** sekaligus merender **Map Stadium & mobil dengan Blender Cycles OptiX GPU (tanpa membebani laptop!)**, klik badge di atas lalu pilih **Runtime → Change runtime type → `G4 GPU`** *(NVIDIA RTX PRO 6000 Blackwell 96 GB VRAM — juga kompatibel dengan `L4` / `A100` / `T4`)*:

1. **Map 3D Grand Battle Stadium Arena — Native Blender 4.5 LTS (`tools/blender/build_arena_blender.py`):** Membangun stadion 3-tier, 4 *curved roof arch* + *floodlight*, *Holographic Jumbotron*, 3 *Master Podium*, 4 *Jump Ramp*, 4 *Boost Pad*, 4 *Crystal Power Orb*, *Gateway Arch*, *Bridge*, & *Giant Chronometer AFK Plaza* → export `.glb` modular + render **2K/4K OptiX GPU** dalam hitungan detik!
2. **13 Mobil Stage-1 Presisi Gambar Konsep (`Hunyuan3D-2` → `Blender 4.5 LTS`):** Membaca 13 input bersih tanpa teks di `docs/concepts/selected_13_input/` → generate 3D mesh & tekstur PBR (`<= 9.500` tris lolos limit Roblox `MeshPart`) → *auto-finish* di Blender (*clearcoat automotive*, *weighted normals*, panjang `4.10m`, ban menapak `Y=0`) + render *Front-Left & Rear-Right* OptiX GPU!
3. **Opsional `Forge UI` (`Stable Diffusion WebUI Forge`) + Auto PBR Converter (`tools/blender/make_pbr_maps.py`):** 1-klik luncurkan **WebUI Forge** (`gradio.live`) untuk **4x Upscale** gambar konsep sebelum masuk Hunyuan3D-2, generate **tekstur seamless (`Tiling` ON)** lalu otomatis jadi **PBR Pack (`Albedo + Normal + Roughness + Metalness`)** untuk Blender & Roblox `SurfaceAppearance`, serta eksplorasi tampak belakang / skin Legendary!

---

## Model 3D Stage-1 & 3 Map Multi-Place (Anime Battle Arena + Hub Lobby + PvE Farming)

### 1. Map 3D `PvPArena`: Anime Watch Car Battle League Dome Arena (Native Blender 4.x — Sesuai Konsep!)
![Watch Car Anime Battle League Dome Arena — 3D Aerial Hero](docs/renders/sculta_arena_pbr.png)

![Watch Car Anime Battle League Dome Arena — 3D Track POV](docs/renders/blender_arena_track_pov.png)

![Watch Car Anime Battle League Dome Arena — Concept vs 3D 4-View Comparison](docs/renders/arena_3d_vs_concept.png)

*(4 Render 3D Lengkap: [Aerial Hero](docs/renders/sculta_arena_pbr.png) • [Track POV](docs/renders/blender_arena_track_pov.png) • [Top-Down 90°](docs/renders/blender_arena_topdown.png) • [Exterior Side](docs/renders/blender_arena_exterior.png) • Mesh `.glb` 73 part modular siap import: [`assets/3d/map/watch_car_arena.glb`](assets/3d/map/watch_car_arena.glb) • Builder Blender: [`tools/blender/build_arena_blender.py`](tools/blender/build_arena_blender.py) • Builder Luau Playable: [`src/shared/Assets/ArenaMapBuilder.luau`](src/shared/Assets/ArenaMapBuilder.luau))*

### 2. Map `Hub` Lobby & `PvEFarming` World (Tier 1–4 Terkunci Level)
![Watch Car Hub Lobby City Plaza — Concept Art](docs/concepts/maps/hub_lobby_concept.jpg)

![Watch Car 4-Tier Level-Gated PvE Farming World — Concept Art](docs/concepts/maps/pve_farming_concept.jpg)

*(Builder Luau Playable lengkap tag `CollectionService`: [`HubMapBuilder.luau`](src/shared/Assets/HubMapBuilder.luau) dengan AFK Watch Charging Plaza, Shop, Garage, Gacha, Redeem/Quest & Portal • [`PvEFarmingMapBuilder.luau`](src/shared/Assets/PvEFarmingMapBuilder.luau) dengan 4 zona bertingkat level `Lv.1+`, `Lv.10+`, `Lv.25+`, `Lv.50+` • Router Multi-Place: [`PlaceConfig.luau`](src/shared/PlaceConfig.luau))*

### 13 Mobil Watch Car Stage-1 (Sculta V4 Class-A CAD — Sesuai Gambar Konsep)
![All 13 Stage-1 Watch Cars via Sculta V4](docs/renders/sculta_cars_stage1_sheet.png)

#### Perbandingan Side-by-Side: Konsep 2D vs Model 3D Sculta V4
![Concept Art vs Sculta V4 3D Comparison](docs/renders/sculta_v4_vs_concept.png)

> **Roster Tahap Awal (13 Mobil):** `Class 1 Starter` (Fire C, Water D, Wind A, **Rock** [Earth E]) · `Class 2 Advanced` (Lightning A, **Metal B — Chrome Valkyrie**, **Leaf** [Nature A], Toxic B) · `Class 3 Eclipse` (Shadow F, Light F) · `Class 4 Cosmic` (Gravity F, Chrono B, Void E). Seluruhnya sudah di-upgrade ke **Sculta V4** (4 arketipe bodi Catmull-Rom & faceted, panel/lampu/pilar NURBS *surface-projected* tanpa celah, 6 desain pelek *deep-dish*, `WT=ok NM=0 B=0`, ban menapak presisi di `Z = 0.000`). Bentuk **Evolve** (termasuk `Water → Ice`) ditunda untuk tahap berikutnya.
> *(Close-up Hero: [Metal B Studio](docs/renders/sculta_cars/06_metal_chrome_valkyrie_studio.png) · [Metal B 4-View](docs/renders/sculta_cars/06_metal_chrome_valkyrie_quad.png) · [Fire C Studio](docs/renders/sculta_cars/01_fire_phoenix_aero_studio.png) · [Chrono B Studio](docs/renders/sculta_cars/12_chrono_hourglass_hyper_studio.png) · [Void E Studio](docs/renders/sculta_cars/13_void_tesseract_warp_studio.png))*

### Aset 2D GUI Roblox — Watch Car Tactical UI Kit (Generated via ForgeGUI MCP)
![Watch Car Roblox GUI Kit via ForgeGUI](docs/renders/forgegui_roblox_assets_sheet.png)

> Seluruh 5 aset GUI inti (*Watch HUD Frame* pojok kiri atas, *Skill/Ultimate Slot Frame*, *Garage & Gacha Modal Panel*, *Primary Cyan Button*, & *Gold Watch-Crown Lucky Spin Button*) telah di-generate langsung lewat **ForgeGUI Production MCP** (`assets/gui/*.png`, RGBA transparan bersih tanpa *green halo*) dan terdaftar di [`src/shared/Catalogs/UiAssetCatalog.luau`](src/shared/Catalogs/UiAssetCatalog.luau).

---

## Konsep Visual (Approved Art Direction)

Acuan gaya visual (*concept art*) terinspirasi **Watch Car** versi lebih tajam dan futuristik:

### Roster Lengkap 14 Mobil Elemen (4 Kelas + Bentuk Evolusi `Water → Ice`)
![All 14 Watch Car Roster](docs/concepts/watch_car_all_14_roster.jpg)

*(Eksplorasi 6 alternatif desain per elemen: [`docs/CONCEPT_ALTERNATIVES.md`](docs/CONCEPT_ALTERNATIVES.md) • Close-up batch awal: [Batch 1](docs/concepts/watch_car_concept_sheet.jpg) • [Batch 2](docs/concepts/watch_car_standard_cars_sheet.jpg) • [Batch 3](docs/concepts/watch_car_special_cars_sheet.jpg))*

### 4 Slot Part Modular (`Armor`, `Engine`, `Tires`, `Core` — Rare → Epic → Legendary)
![Watch Car Modular Parts Concept Art Sheet](docs/concepts/watch_car_parts_concept_sheet.jpg)

### Prototype Arena Battle League — Gaya Anime *Watch Car* (Referensi 4 Sudut untuk 3D)
![Watch Car Anime Battle League Arena — 4-View Reference Sheet](docs/concepts/arena_anime/watchcar_arena_4view_sheet.png)

*(Gambar resolusi penuh bebas teks/mobil siap untuk referensi 3D: [Aerial 3/4](docs/concepts/arena_anime/01_arena_hero_iso.jpg) • [Track POV](docs/concepts/arena_anime/02_arena_track_pov.jpg) • [Top-Down 90°](docs/concepts/arena_anime/03_arena_topdown_layout.jpg) • [Exterior Shell](docs/concepts/arena_anime/04_arena_exterior_side.jpg))*

---

## Preview Aset Kasar (Blockout 3D Playable Placeholder)

Model blockout Luau sementara yang otomatis terpasang ke soket modular untuk kebutuhan playtest sebelum aset `.glb` / `MeshPart` final di-import ke Roblox Studio:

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
- [x] **Phase 0.75: Model 3D Stage-1 Lengkap (13 Mobil Sculta V4), Map Arena (Blender) & UI Kit (ForgeGUI)**
  - **13 model 3D mobil Stage-1** di-upgrade ke **Sculta V4 Class-A CAD** (`tools/sculta/build_all_stage1_cars_v4.py` → `assets/sculta/cars/*.sculta` → `assets/3d/cars/*.glb`, strict manifold `WT=ok NM=0 B=0`, 116–159 part modular/mobil) + render PBR studio `docs/renders/sculta_cars_stage1_sheet.png` & perbandingan `docs/renders/sculta_v4_vs_concept.png`
  - Map 3D **Watch Car PvP Battle Stadium Arena** (Oktagon, 3 Master Podium, 4 Boost Pad, 4 Power Orb, 4 Jump Ramp, Gateway Arch, Bridge & **AFK Watch Charging Zone**) (`assets/3d/map/watch_car_arena.glb` + render PBR `docs/renders/sculta_arena_pbr.png` + playable `src/shared/Assets/ArenaMapBuilder.luau`)
  - 5 aset **2D GUI Roblox** RGBA transparan via ForgeGUI MCP (`assets/gui/*.png`, terdaftar di `src/shared/Catalogs/UiAssetCatalog.luau`)
  - Sinkronisasi `CarCatalog.luau` & `Types.luau` untuk seluruh 13 mobil Stage-1 (4 Kelas)
- [ ] **Phase 1: Multi-Place Foundation, Core RC Physics, FPP/TPP, Shift-Lock, `ElementRegistry` & Watch HUD**
  - Router `PlaceConfig` (`Hub` / `PvPArena` / `PvEFarming` + Studio single-place fallback)
  - Kendali mobil RC + penalti kerusakan 4 bagian (`Armor`, `Engine`, `Core`, `Tires`)
  - Kamera FPP/TPP (`V`) + Shift-Lock target (`Shift`) + Watch HUD bulat ringkas di pojok kiri atas + hotbar skill bawah
  - Fondasi `ElementRegistry` + **4 Elemen Starter** (*Fire*, *Water*, *Wind*, *Rock*) & reaksi arena dasar
- [ ] **Phase 2: Hub Lobby Services (Shop, Garasi, Slot, Gacha, Redeem Code), Sinergi Part & Cross-Place DataStore**
  - Slot 1 gratis (pilih 1 dari 4 Starter), Slot 2 gratis via level/progresi, Slot 3+ via Robux Gamepass
  - Gacha Normal Spin (koin/misi) & Lucky Spin (level kelipatan 10, misi khusus, Robux DevProduct, Redeem Code) + kepatuhan `PolicyService`
  - Kalkulator Rarity & Sinergi Part (4 efek Combo konkret), Watch/Skill Rarity, Kelas 2 Advanced (*Lightning*, *Metal*, *Leaf*, *Toxic*), Garasi, & *session-locked DataStore* lintas-Place (`SaveAndRelease`)
- [ ] **Phase 3: `PvEFarming` World (Zona Terkunci Level Tier 1–4), NPC Aura Jahat, Level per Skill, Misi & Evolusi**
  - Portal Hub ↔ `PvEFarming` dengan 4 zona bertingkat level (`Lv.1+`, `Lv.10+`, `Lv.25+`, `Lv.50+`, validasi server) + NPC Minion/Elite/Boss/Apex Boss, Misi/Daily Quest, EXP per skill, **Evolve Tier 2–3 (`Water → Ice`, dll.)**, & **Fusion**
- [ ] **Phase 4: `PvPArena` ReservedServer, `MemoryStoreService` Matchmaking, Ranked & Arena FFA (4–8 Pemain)**
  - Antrean lintas-server Hub via `MemoryStoreService` → teleport `ReservedServer` arena (8 titik `LaunchSpawn`), matchmaking Ranked, & Arena FFA 4–8 pemain
- [ ] **Phase 5: Kelas 3–4 (`Eclipse` & `Cosmic`), AFK Spot di Hub, Skin & Polish**
  - `Shadow`, `Light`, `Gravity`, `Chrono`, `Void`, zona AFK server-validated di Hub Lobby, Robux monetisasi (`MarketplaceService`), skin jam/mobil, VFX/SFX, & aset 3D final

---

## Arsitektur Folder

```text
gameRblx/
├── default.project.json                 # Mapping Rojo ke ReplicatedStorage, ServerScriptService, StarterPlayerScripts
├── assets/
│   ├── gui/                             # 5 aset 2D GUI Roblox RGBA transparan (hasil ForgeGUI MCP)
│   ├── forgegui/                        # Durable ledger job & upload ForgeGUI MCP
│   ├── sculta/
│   │   ├── cars/                        # 13 resep parametrik 3D Sculta V4 (.sculta) Stage-1
│   │   └── map/                         # Resep Sculta Battle Stadium Arena & AFK Watch Zone
│   └── 3d/
│       ├── cars/                        # 13 mesh PBR .glb Sculta V4 siap import Roblox Studio
│       └── map/                         # Mesh PBR watch_car_arena.glb (Native Blender Grand Stadium + AFK Plaza)
├── tools/
│   ├── forgegui/                        # Klien Streamable-HTTP ForgeGUI MCP + batch generator & alpha cleaner
│   ├── colab/
│   │   └── watchcar_3d_g4_gpu.ipynb     # Notebook 1-klik Colab G4 GPU (Blender 4.5 + Hunyuan3D-2 + Forge UI)
│   ├── blender/
│   │   ├── build_arena_blender.py       # Builder Map 3D Grand Stadium Arena + AFK Watch Plaza (.glb + OptiX)
│   │   ├── postprocess_car_blender.py   # Automotive clearcoat, normal polish & OptiX turnaround renderer
│   │   └── make_pbr_maps.py             # Konverter tekstur seamless -> Albedo/Normal/Roughness/Metalness
│   └── sculta/
│       ├── build_all_stage1_cars_v4.py  # Generator Sculta V4 Class-A CAD untuk semua 13 mobil Stage-1
│       ├── render_glb_studio.py         # Cycles PBR Studio Photographer (.glb -> PNG)
│       ├── make_v4_showcase_sheets.py   # Composer sheet 13 mobil V4 & perbandingan Concept vs 3D
│       └── build_arena_map.py           # Generator Sculta arena awal
├── docs/
│   ├── GAME_DESIGN.md                   # Blueprint lengkap mekanik, rumus balance, & arsitektur Multi-Place
│   ├── GPT_IMPLEMENTATION_BRIEF.md      # Handoff coding Luau untuk GPT/Codex (fokus gameplay, map sudah jadi)
│   ├── gameRblx_Game_Design_Summary.pdf # Rangkuman perencanaan game 7 halaman bebas aset
│   ├── CONCEPT_ALTERNATIVES.md          # Katalog 6 alternatif konsep art per elemen
│   ├── concepts/
│   │   ├── arena_anime/                 # 4 sudut konsep resmi Arena Anime Watch Car Battle League
│   │   ├── maps/                        # Konsep resmi Hub Lobby & PvE Farming World (Tier 1-4)
│   │   └── selected_13_input/           # 13 gambar konsep bersih high-res (acuan V4 & Image-to-3D)
│   ├── previews/                        # Render blockout 3D Luau
│   └── renders/                         # Render 4-sudut 3D Arena Anime, 13 Mobil V4, & ForgeGUI UI Kit
├── src/
│   ├── shared/                          # ReplicatedStorage.Shared
│   │   ├── Types.luau                   # Tipe data Luau (--!strict) + ServerRole, FarmingZoneDef, ElementId (Rock/Leaf)
│   │   ├── PlaceConfig.luau             # Router Multi-Place (Hub / PvPArena / PvEFarming) + 4 Zona PvE Level-Gated
│   │   ├── Config.luau                  # Konfigurasi match, rarity, Map & Showroom origin
│   │   ├── Remotes.luau                 # Helper inisialisasi & akses RemoteEvent
│   │   ├── Catalogs/
│   │   │   ├── CarCatalog.luau          # Katalog 13 mobil Stage-1 terpilih (RockCar, LeafCar, Metal B, dll.)
│   │   │   ├── PartCatalog.luau         # Katalog 20 part modular (4 slot × 5 rarity)
│   │   │   └── UiAssetCatalog.luau      # Katalog aset GUI Roblox hasil ForgeGUI MCP (HUD, Slot, Panel, Button)
│   │   └── Assets/
│   │       ├── BlockoutPrimitives.luau  # Helper Part/Wedge/Socket/WeldConstraint/BillboardGui
│   │       ├── HubMapBuilder.luau       # Map Hub Lobby (AFK Plaza, Shop, Garage, Gacha, Redeem, Portal PvP/PvE)
│   │       ├── ArenaMapBuilder.luau     # Map Anime Battle League Dome Arena (4 Podium, 8 LaunchSpawn FFA, Boost/Ramp)
│   │       ├── PvEFarmingMapBuilder.luau# Map 4-Tier Level-Gated PvE Farming World (Lv.1+, 10+, 25+, 50+)
│   │       ├── PartBlockoutBuilder.luau # Builder model 3D kasar untuk 20 part modular
│   │       ├── CarBlockoutBuilder.luau  # Builder chasis mobil elemen + assembler 4 part
│   │       └── AssetShowroomBuilder.luau# Generator showroom inspeksi mobil & 20 part di Workspace
│   ├── server/                          # ServerScriptService.Server
│   │   ├── init.server.luau             # Bootstrap Multi-Place otomatis berdasarkan PlaceConfig.GetCurrentRole()
│   │   └── Services/
│   │       ├── VehicleService.luau      # State mobil, kerusakan 4 part, & spawn/rakit model 3D
│   │       ├── CombatService.luau       # Validasi serangan & broadcast event combat
│   │       ├── WatchService.luau        # Penerima perintah jam tangan & cooldown server
│   │       └── MatchService.luau        # Siklus fase match (aktif khusus di ServerRole == "PvPArena")
│   └── client/                          # StarterPlayer.StarterPlayerScripts.Client
│       ├── init.client.luau             # Bootstrap client
│       └── Controllers/
│           └── WatchController.luau     # Input jam tangan & sinkronisasi state mobil
├── .gitignore
└── README.md
```

> **Catatan:** `default.project.json` tidak menimpa `Workspace` agar map 3D dan model buatanmu di Roblox Studio tetap aman saat sinkronisasi Rojo.

---

## Cara Menggunakan Aset 3D & 3 Map Multi-Place di Roblox Studio

### 1. Import Model 3D Arena Anime & 13 Mobil (`.glb`) ke Roblox Studio
1. Buka proyek di **Roblox Studio** → klik menu **File → Import 3D** (atau tombol **Import 3D** di tab *Home / Avatar*).
2. Pilih file `.glb` dari:
   - **Map Anime Battle League Dome Arena (73 mesh modular):** `assets/3d/map/watch_car_arena.glb` *(setelah import ke Sub-Place `PvPArena`, beri nama modelnya `PvPArenaMap` di `Workspace` agar server tidak menimpanya dengan blockout!)*
   - **13 Mobil Stage-1:** `assets/3d/cars/01_fire_phoenix_aero.glb` s.d. `13_void_tesseract_warp.glb`
3. Centang **Import as Model** agar setiap sub-komponen tetap terpisah sebagai `MeshPart` berpencahayaan PBR (`< 7.000` tris per part!).

### 2. Playtest 3 Map Multi-Place via Rojo
1. Jalankan sinkronisasi Rojo dari root proyek:
   ```bash
   rojo serve
   ```
   Lalu klik **Connect** pada plugin Rojo di Roblox Studio.
2. **Switch Role Place di Studio:** Buka `src/shared/PlaceConfig.luau`, ubah `PlaceConfig.StudioRole` ke `"Hub"`, `"PvPArena"`, atau `"PvEFarming"` (atau aktifkan `StudioBuildAllMaps = true` untuk melihat ketiganya sekaligus!), lalu tekan **Play / Run**.
3. **Edit Mode (Command Bar):**
   ```lua
   require(game.ReplicatedStorage.Shared.Assets.HubMapBuilder).BuildMap(Vector3.new(0, 0, 0))
   require(game.ReplicatedStorage.Shared.Assets.ArenaMapBuilder).BuildMap(Vector3.new(0, 0, -520))
   require(game.ReplicatedStorage.Shared.Assets.PvEFarmingMapBuilder).BuildMap(Vector3.new(520, 0, 0))
   ```
