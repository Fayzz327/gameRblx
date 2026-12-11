# gameRblx

**Game Roblox battle PvP mobil modifikasi yang dikendalikan melalui Jam Tangan (Watch Car) — dengan kamera FPP/TPP, Shift-Lock, 4 elemen bawaan, sistem rarity & sinergi part, PvE mobil aura jahat, Ranked, FFA 4–8 pemain, dan AFK Spot.**

> Dokumentasi desain lengkap tersedia di [`docs/GAME_DESIGN.md`](docs/GAME_DESIGN.md).

---

## Progress & Roadmap

- [x] **Phase 0: Perencanaan & Fondasi Rojo**
  - Setup struktur proyek Rojo (`default.project.json`), `.gitignore`, & kerangka awal `src/`
  - Finalisasi dokumen desain [`docs/GAME_DESIGN.md`](docs/GAME_DESIGN.md) (FPP/TPP, Shift-Lock, Watch HUD ringkas pojok kiri atas, 4 elemen bawaan, rumus rarity vs sinergi, PvE skill leveling, PvP/Ranked/FFA, & AFK Spot)
- [ ] **Phase 1: Core RC Physics, FPP/TPP, Shift-Lock, 4 Elemen & Watch HUD**
  - Kendali mobil RC + sistem kerusakan 4 bagian (`Armor`, `Engine`, `Core`, `Tires`)
  - Kamera FPP/TPP (`V`) + Shift-Lock target (`Shift`)
  - Watch HUD bulat ringkas & clean di pojok kiri atas + hotbar skill bawah
  - Mekanik 4 elemen bawaan (*Es*, *Api*, *Angin*, *Batu*)
- [ ] **Phase 2: Sistem Rarity, Sinergi Part, Garasi & DataStore**
  - Klasifikasi rarity (`Common`–`Legendary`) + kalkulator sinergi & efek combo unik
  - UI Garasi & penyimpanan data pemain (*session-locked DataStore*)
- [ ] **Phase 3: PvE Mobil Aura Jahat (NPC) & Level per Skill**
  - NPC mobil aura jahat bertingkat + sistem EXP & level terpisah per skill
- [ ] **Phase 4: Mode PvP Casual, Ranked & Arena FFA (4–8 Pemain)**
  - Match loop, matchmaking Ranked, & Arena FFA 4–8 pemain
- [ ] **Phase 5: AFK Spot, Skin & Polish**
  - Zona AFK drop item langka (validasi server), skin jam/mobil, VFX/SFX, & aset 3D final

---

## Arsitektur Folder

```text
gameRblx/
├── default.project.json        # Mapping Rojo ke ReplicatedStorage, ServerScriptService, StarterPlayerScripts
├── docs/
│   └── GAME_DESIGN.md          # Blueprint lengkap mekanik, rumus balance, & arsitektur fitur
├── src/
│   ├── shared/                 # ReplicatedStorage.Shared (Types, Config, Remotes)
│   ├── server/                 # ServerScriptService.Server (Services & bootstrap)
│   └── client/                 # StarterPlayer.StarterPlayerScripts.Client (Controllers & bootstrap)
├── .gitignore
└── README.md
```

> **Catatan:** `default.project.json` tidak menimpa `Workspace` agar map 3D dan model di Roblox Studio tetap aman saat sinkronisasi Rojo.

---

## Cara Sinkronisasi ke Roblox Studio (Rojo)

```bash
# Sinkronisasi live ke plugin Rojo di Roblox Studio
rojo serve

# Atau build langsung menjadi file place .rbxl
rojo build -o gameRblx.rbxl
```
