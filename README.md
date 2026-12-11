# gameRblx

**Map Roblox battle PvP mobil yang sudah dimodifikasi dan dikendalikan lewat jam tangan.**

Repository ini menggunakan arsitektur [Rojo](https://rojo.space/) (Luau) sehingga seluruh source code, struktur sistem, dan catatan progres pengembangan dapat dilacak langsung di GitHub tanpa menimpa aset map 3D yang dikerjakan di Roblox Studio.

---

## Progress & Roadmap

- [x] **Phase 1: Fondasi & Arsitektur**
  - Setup struktur proyek Rojo (`default.project.json`) & `.gitignore`
  - Shared module (`Types`, `Config`, `Remotes`)
  - Kerangka server services (`VehicleService`, `CombatService`, `WatchService`, `MatchService`)
  - Kerangka client controller (`WatchController`) & bootstrap script
- [ ] **Phase 2: Sistem Jam Tangan & HUD**
  - UI/HUD jam tangan interaktif, status HP/Boost/Shield, cooldown indicator, & animasi jam tangan
- [ ] **Phase 3: Sistem Mobil Modifikasi & Loadout**
  - Model fisik mobil modifikasi di Workspace, sistem pemasangan chassis/senjata/booster/armor, & physics kendaraan
- [ ] **Phase 4: Sistem Battle PvP & Combat**
  - Sistem targeting/proyektil senjata, validasi hit spasial di server, efek ledakan, & kill feed
- [ ] **Phase 5: Arena & Match Loop**
  - Arena battle PvP, spawn point mobil/pemain, sistem skor, & leaderboard ronde

---

## Arsitektur Folder

```text
gameRblx/
├── default.project.json        # Mapping Rojo ke ReplicatedStorage, ServerScriptService, StarterPlayerScripts
├── .gitignore
├── README.md
└── src/
    ├── shared/                 # Dipetakan ke ReplicatedStorage.Shared
    │   ├── Types.luau          # Definisi tipe data Luau (--!strict)
    │   ├── Config.luau         # Konfigurasi match, kendaraan, cooldown jam tangan, & default loadout
    │   └── Remotes.luau        # Helper inisialisasi & akses RemoteEvent
    ├── server/                 # Dipetakan ke ServerScriptService.Server
    │   ├── init.server.luau    # Bootstrap server & loop Heartbeat
    │   └── Services/
    │       ├── VehicleService.luau  # State mobil per pemain, boost, shield, & damage
    │       ├── CombatService.luau   # Validasi serangan & broadcast event combat
    │       ├── WatchService.luau    # Penerima perintah jam tangan & validasi cooldown server
    │       └── MatchService.luau    # Siklus fase match (Lobby -> Countdown -> InProgress -> Intermission)
    └── client/                 # Dipetakan ke StarterPlayer.StarterPlayerScripts.Client
        ├── init.client.luau    # Bootstrap client & listener Match/Combat event
        └── Controllers/
            └── WatchController.luau # Input jam tangan lokal & sinkronisasi state mobil
```

> **Catatan:** `default.project.json` sengaja tidak mengatur `Workspace` agar map 3D dan model mobil yang dibuat di Roblox Studio tetap aman saat melakukan sinkronisasi Rojo.

---

## Kontrol Keyboard Sementara (Watch Controller)

Selama UI jam tangan belum dibuat, kendali jam tangan menggunakan tombol keyboard berikut:

| Tombol | Perintah Jam Tangan | Fungsi |
| --- | --- | --- |
| `F` | `SummonCar` / `RecallCar` | Memanggil atau menarik kembali mobil modifikasi |
| `LeftShift` | `ActivateBoost` | Mengaktifkan nitro boost menggunakan energi boost |
| `E` | `ToggleShield` | Mengaktifkan perisai pelindung sementara |
| `Q` | `FireWeapon` | Menembakkan senjata mobil |

---

## Cara Sinkronisasi ke Roblox Studio (Rojo)

1. Pastikan [Rojo](https://rojo.space/docs/v7/getting-started/installation/) sudah terpasang di komputer lokal dan plugin Rojo aktif di Roblox Studio.
2. Clone repository ini, lalu jalankan server sinkronisasi live dari root proyek:
   ```bash
   rojo serve
   ```
   Lalu klik **Connect** pada plugin Rojo di Roblox Studio.
3. Atau untuk mem-build file `.rbxl` secara langsung:
   ```bash
   rojo build -o gameRblx.rbxl
   ```
