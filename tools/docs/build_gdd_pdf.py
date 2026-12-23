#!/usr/bin/env python3
"""
Generate an executive-ready Indonesian Game Design Document (GDD) Summary PDF
for gameRblx (Watch Car Battle PvP) using styled HTML/CSS + Headless Chrome.

Output:
  docs/gameRblx_Game_Design_Summary.pdf
"""

import os
import subprocess
import tempfile
from PIL import Image

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_PDF = os.path.join(REPO_ROOT, "docs", "gameRblx_Game_Design_Summary.pdf")


def prep_img(rel_path, out_dir, name, max_w=1500, quality=88):
    src = os.path.join(REPO_ROOT, rel_path)
    im = Image.open(src)
    if im.mode in ("RGBA", "LA", "P"):
        bg = Image.new("RGB", im.size, (15, 23, 42))
        if im.mode == "P":
            im = im.convert("RGBA")
        bg.paste(im, mask=im.split()[-1] if im.mode in ("RGBA", "LA") else None)
        im = bg
    else:
        im = im.convert("RGB")
    if im.width > max_w:
        nh = int(round(im.height * (max_w / im.width)))
        im = im.resize((max_w, nh), Image.Resampling.LANCZOS)
    dst = os.path.join(out_dir, f"{name}.jpg")
    im.save(dst, "JPEG", quality=quality, optimize=True)
    return "file://" + dst


def build_html(imgs):
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<title>gameRblx — Rangkuman Perencanaan Game (GDD)</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 0;
  }}
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}
  body {{
    font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
    color: #0F172A;
    background: #FFFFFF;
    font-size: 9.2pt;
    line-height: 1.42;
  }}
  .page {{
    width: 210mm;
    height: 297mm;
    padding: 13mm 14mm 12mm 14mm;
    position: relative;
    overflow: hidden;
    page-break-after: always;
    break-after: page;
    background: #FFFFFF;
    display: flex;
    flex-direction: column;
  }}
  .page:last-child {{
    page-break-after: auto;
    break-after: auto;
  }}

  /* Cover Page */
  .page.cover {{
    padding: 0;
    background: #F8FAFC;
  }}
  .cover-hero {{
    background: linear-gradient(135deg, #070D19 0%, #0F1C36 55%, #0D2A4A 100%);
    color: #F8FAFC;
    padding: 15mm 14mm 11mm 14mm;
    position: relative;
    border-bottom: 3.5px solid #0EA5E9;
  }}
  .cover-badge {{
    display: inline-block;
    background: rgba(14, 165, 233, 0.18);
    border: 1px solid rgba(56, 189, 248, 0.55);
    color: #7DD3FC;
    font-size: 7.8pt;
    font-weight: 700;
    letter-spacing: 1.4px;
    text-transform: uppercase;
    padding: 3.5px 10px;
    border-radius: 999px;
    margin-bottom: 8px;
  }}
  .cover-title {{
    font-size: 25pt;
    font-weight: 800;
    letter-spacing: -0.4px;
    line-height: 1.12;
    color: #FFFFFF;
  }}
  .cover-title span {{
    color: #38BDF8;
  }}
  .cover-sub {{
    font-size: 10.2pt;
    color: #CBD5E1;
    margin-top: 6px;
    max-width: 170mm;
    line-height: 1.45;
  }}
  .cover-hero code {{
    background: rgba(56, 189, 248, 0.16);
    color: #E0F2FE;
    border: 1px solid rgba(56, 189, 248, 0.40);
    font-size: 8.6pt;
    padding: 1px 5px;
  }}
  .cover-meta {{
    display: flex;
    gap: 16px;
    margin-top: 10px;
    font-size: 8pt;
    color: #94A3B8;
    border-top: 1px solid rgba(148, 163, 184, 0.22);
    padding-top: 8px;
  }}
  .cover-meta strong {{
    color: #E2E8F0;
  }}
  .cover-body {{
    padding: 10mm 14mm 10mm 14mm;
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }}

  /* Running Header & Footer */
  .page-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 5px;
    margin-bottom: 9px;
    border-bottom: 1.5px solid #E2E8F0;
    font-size: 7.5pt;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    font-weight: 700;
  }}
  .page-header .brand {{
    color: #0284C7;
  }}
  .page-footer {{
    margin-top: auto;
    padding-top: 5px;
    border-top: 1px solid #E2E8F0;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 7.4pt;
    color: #64748B;
  }}
  .page-num {{
    font-weight: 700;
    color: #0F172A;
    background: #F1F5F9;
    padding: 2px 8px;
    border-radius: 999px;
  }}

  /* Section Headings */
  .sec-tag {{
    display: inline-block;
    font-size: 7.2pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #0284C7;
    margin-bottom: 2px;
  }}
  h1.sec-title {{
    font-size: 15pt;
    font-weight: 800;
    color: #0F172A;
    margin-bottom: 7px;
    letter-spacing: -0.2px;
  }}
  h2.sub-title {{
    font-size: 10.2pt;
    font-weight: 700;
    color: #0F172A;
    margin-top: 8px;
    margin-bottom: 5px;
    display: flex;
    align-items: center;
    gap: 6px;
  }}
  .dot {{
    width: 7px;
    height: 7px;
    border-radius: 50%;
    display: inline-block;
    flex-shrink: 0;
  }}

  /* KPI Grid */
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
  }}
  .kpi {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-top: 3px solid #0EA5E9;
    border-radius: 8px;
    padding: 8px 10px;
  }}
  .kpi.gold {{ border-top-color: #F59E0B; }}
  .kpi.emerald {{ border-top-color: #10B981; }}
  .kpi.purple {{ border-top-color: #8B5CF6; }}
  .kpi-val {{
    font-size: 14pt;
    font-weight: 800;
    color: #0F172A;
    line-height: 1.1;
  }}
  .kpi-lbl {{
    font-size: 7.4pt;
    font-weight: 700;
    color: #475569;
    margin-top: 2px;
    text-transform: uppercase;
    letter-spacing: 0.4px;
  }}
  .kpi-desc {{
    font-size: 7.4pt;
    color: #64748B;
    margin-top: 2px;
  }}

  /* Visual Cards */
  .img-grid-2 {{
    display: grid;
    grid-template-columns: 1.05fr 1fr;
    gap: 9px;
  }}
  .fig {{
    background: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    overflow: hidden;
  }}
  .fig img {{
    width: 100%;
    display: block;
    object-fit: cover;
  }}
  .fig-cap {{
    background: #0F172A;
    color: #CBD5E1;
    font-size: 7.3pt;
    padding: 4.5px 8px;
    display: flex;
    justify-content: space-between;
  }}
  .fig-cap strong {{ color: #F8FAFC; }}

  /* Core Loop Flow */
  .loop-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 7px;
  }}
  .loop-step {{
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 8px 9px;
    position: relative;
  }}
  .loop-num {{
    display: inline-block;
    background: #0F172A;
    color: #38BDF8;
    font-size: 7.4pt;
    font-weight: 800;
    padding: 1.5px 6px;
    border-radius: 4px;
    margin-bottom: 4px;
  }}
  .loop-step h3 {{
    font-size: 8.6pt;
    font-weight: 700;
    color: #0F172A;
    margin-bottom: 3px;
  }}
  .loop-step p {{
    font-size: 7.6pt;
    color: #475569;
    line-height: 1.35;
  }}

  /* Boxes & Callouts */
  .grid-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
  }}
  .card {{
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 8px 10px;
  }}
  .card h3 {{
    font-size: 8.8pt;
    font-weight: 700;
    color: #0F172A;
    margin-bottom: 4px;
  }}
  .card ul {{
    padding-left: 14px;
    font-size: 8.1pt;
    color: #334155;
  }}
  .card li {{
    margin-bottom: 3px;
  }}
  .callout {{
    background: #EFF6FF;
    border-left: 3.5px solid #0284C7;
    border-radius: 0 6px 6px 0;
    padding: 7px 10px;
    font-size: 8pt;
    color: #1E3A5F;
    margin-top: 6px;
  }}
  .callout.amber {{
    background: #FFFBEB;
    border-left-color: #D97706;
    color: #78350F;
  }}
  .callout.dark {{
    background: #0F172A;
    border-left-color: #38BDF8;
    color: #E2E8F0;
  }}

  /* Tables */
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.9pt;
    margin-bottom: 6px;
  }}
  th {{
    background: #0F172A;
    color: #F8FAFC;
    font-weight: 700;
    text-align: left;
    padding: 4.5px 7px;
    font-size: 7.4pt;
    letter-spacing: 0.25px;
  }}
  th:first-child {{ border-radius: 5px 0 0 0; }}
  th:last-child {{ border-radius: 0 5px 0 0; }}
  td {{
    padding: 4px 7px;
    border-bottom: 1px solid #E2E8F0;
    vertical-align: top;
    color: #1E293B;
  }}
  tr:nth-child(even) td {{
    background: #F8FAFC;
  }}
  .compact td, .compact th {{
    padding: 3.3px 6px;
    font-size: 7.55pt;
  }}

  /* Pills & Badges */
  .pill {{
    display: inline-block;
    font-size: 6.9pt;
    font-weight: 700;
    padding: 1.5px 6px;
    border-radius: 999px;
    color: #FFFFFF;
    letter-spacing: 0.3px;
    vertical-align: middle;
  }}
  .p-starter {{ background: #EA580C; }}
  .p-adv {{ background: #0284C7; }}
  .p-eclipse {{ background: #475569; }}
  .p-cosmic {{ background: #7C3AED; }}
  .p-common {{ background: #64748B; }}
  .p-uncommon {{ background: #16A34A; }}
  .p-rare {{ background: #0284C7; }}
  .p-epic {{ background: #9333EA; }}
  .p-legend {{ background: #D97706; }}
  .p-done {{ background: #059669; }}
  .p-next {{ background: #0284C7; }}
  .p-plan {{ background: #64748B; }}

  /* Balance Bars */
  .bar-wrap {{
    margin-top: 4px;
    margin-bottom: 5px;
  }}
  .bar-label {{
    display: flex;
    justify-content: space-between;
    font-size: 7.6pt;
    font-weight: 700;
    margin-bottom: 2px;
  }}
  .bar-track {{
    background: #E2E8F0;
    height: 10px;
    border-radius: 999px;
    overflow: hidden;
  }}
  .bar-fill {{
    height: 100%;
    border-radius: 999px;
  }}

  /* Code inline */
  code {{
    font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
    font-size: 7.4pt;
    background: #F1F5F9;
    color: #0F172A;
    padding: 0.5px 4px;
    border-radius: 3px;
    border: 1px solid #E2E8F0;
  }}

  /* Roadmap status rows */
  .phase-box {{
    border: 1px solid #CBD5E1;
    border-radius: 7px;
    padding: 6px 9px;
    margin-bottom: 5.5px;
    background: #FFFFFF;
  }}
  .phase-box.done {{
    border-left: 4px solid #059669;
    background: #F0FDF4;
  }}
  .phase-box.next {{
    border-left: 4px solid #0284C7;
    background: #F0F9FF;
  }}
  .phase-box.plan {{
    border-left: 4px solid #94A3B8;
  }}
  .phase-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 2px;
  }}
  .phase-head strong {{
    font-size: 8.4pt;
    color: #0F172A;
  }}
  .phase-body {{
    font-size: 7.55pt;
    color: #334155;
    line-height: 1.35;
  }}
</style>
</head>
<body>

<!-- ===================== PAGE 1: COVER & RINGKASAN EKSEKUTIF ===================== -->
<section class="page cover">
  <div class="cover-hero">
    <div class="cover-badge">Game Design Document Summary &bull; Roblox Studio (Rojo + Luau)</div>
    <div class="cover-title"><span>gameRblx</span> &mdash; Watch Car Battle PvP</div>
    <div class="cover-sub">
      Rangkuman perencanaan lengkap game Roblox pertarungan mobil modifikasi beraura elemen yang dikendalikan melalui
      <strong>Jam Tangan (Watch Car)</strong> &mdash; mencakup kamera FPP/TPP, Shift-Lock, 4 Kelas Elemen (<code>Water &rarr; Ice</code>),
      Combine &amp; Evolve 3 Tier, Sinergi Part Modular, Sistem Slot &amp; Gacha, PvE NPC Aura Jahat, Mode PvP/Ranked/FFA, serta AFK Spot.
    </div>
    <div class="cover-meta">
      <div><strong>Repositori:</strong> github.com/Fayzz327/gameRblx</div>
      <div><strong>Stack:</strong> Roblox Luau (--!strict) &bull; Rojo &bull; Sculta CAD &bull; Blender &bull; ForgeGUI</div>
      <div><strong>Tanggal:</strong> 23 Desember 2026</div>
    </div>
  </div>

  <div class="cover-body">
    <div class="kpi-grid">
      <div class="kpi">
        <div class="kpi-val">13 Elemen</div>
        <div class="kpi-lbl">4 Kelas Progresi</div>
        <div class="kpi-desc">4 Starter, 4 Advanced, 2 Eclipse, 3 Cosmic (+ Evolve Water &rarr; Ice)</div>
      </div>
      <div class="kpi gold">
        <div class="kpi-val">20 Part</div>
        <div class="kpi-lbl">4 Slot &times; 5 Rarity</div>
        <div class="kpi-desc">Armor, Engine, Tires, Core dengan Sinergi Tag &amp; Adaptive Tint</div>
      </div>
      <div class="kpi emerald">
        <div class="kpi-val">5 Mode</div>
        <div class="kpi-lbl">PvP, PvE &amp; AFK</div>
        <div class="kpi-desc">Casual, Ranked, Arena FFA 4&ndash;8, PvE Aura Jahat, &amp; AFK Spot</div>
      </div>
      <div class="kpi purple">
        <div class="kpi-val">Phase 0.75</div>
        <div class="kpi-lbl">Status Progres</div>
        <div class="kpi-desc">GDD, 13 Mobil 3D V4, Arena Blender &amp; 5 UI Kit selesai</div>
      </div>
    </div>

    <div class="img-grid-2">
      <div class="fig">
        <img src="{imgs['arena']}" style="height: 55mm;" alt="Grand Battle Stadium Arena">
        <div class="fig-cap"><strong>Map 3D Grand Battle Stadium &amp; AFK Plaza</strong><span>Native Blender (35 Mesh)</span></div>
      </div>
      <div class="fig">
        <img src="{imgs['cars_sheet']}" style="height: 55mm; object-fit: contain; background: #0C121C;" alt="13 Stage-1 Watch Cars">
        <div class="fig-cap"><strong>13 Mobil Stage-1 Watch Car (Sculta V4)</strong><span>Watertight GLB Siap Import</span></div>
      </div>
    </div>

    <div>
      <div class="sec-tag">01 &bull; Visi &amp; Core Gameplay Loop</div>
      <div class="card" style="margin-bottom: 7px; background: #FFFFFF;">
        <p style="font-size: 8.4pt; color: #1E293B;">
          <strong>Visi Utama:</strong> Pemain berperan sebagai <em>Master</em> yang mengendalikan mobil tempur mini berenergi elemen lewat <strong>Jam Tangan</strong>.
          Seluruh telemetri penting (HP, Boost, Ultimate, kerusakan 4 bagian mobil) tampil bersih lewat <strong>Watch HUD bulat di pojok kiri atas</strong> (pengganti minimap),
          sehingga layar tempur tetap lega untuk aksi PvP cepat bergaya Roblox modern.
        </p>
      </div>
      <div class="loop-grid">
        <div class="loop-step">
          <div class="loop-num">LANGKAH 1</div>
          <h3>Rakit di Garasi</h3>
          <p>Pilih Slot Elemen aktif, pasang Jam Tangan, 4 Part Mobil bersinergi, Skill, dan Skin.</p>
        </div>
        <div class="loop-step">
          <div class="loop-num">LANGKAH 2</div>
          <h3>Battle &amp; PvE Hunt</h3>
          <p>Bertarung di PvP Casual, Ranked, FFA 4&ndash;8, atau buru NPC Mobil Aura Jahat bertingkat.</p>
        </div>
        <div class="loop-step">
          <div class="loop-num">LANGKAH 3</div>
          <h3>Level Skill &amp; Gacha</h3>
          <p>Naikkan Level per Skill &amp; Level Akun, klaim koin/AFK Spot, lalu putar Normal &amp; Lucky Spin.</p>
        </div>
        <div class="loop-step">
          <div class="loop-num">LANGKAH 4</div>
          <h3>Fusion &amp; Evolve</h3>
          <p>Gabungkan elemen (Fusion), evolusikan hingga Tier 3 (termasuk Water &rarr; Ice), &amp; kejar Ranked.</p>
        </div>
      </div>
    </div>

    <div class="callout dark" style="margin-top: auto;">
      <strong>Prinsip Desain Utama:</strong> (1) <em>Skill &amp; Sinergi dihargai</em> tanpa merusak logika Rarity; (2) <em>Elemen bawaan mobil selalu terasa</em> lewat mekanik dodge/gerak khas;
      (3) <em>Ramah F2P &amp; patuh PolicyService Roblox</em> (Slot 1&ndash;2 &amp; Lucky Spin bisa diraih gratis lewat progresi, level kelipatan 10, misi, &amp; redeem code).
    </div>
  </div>
</section>

<!-- ===================== PAGE 2: KAMERA, KONTROL, WATCH HUD & KERUSAKAN ===================== -->
<section class="page">
  <div class="page-header">
    <span class="brand">gameRblx &bull; Watch Car Battle PvP</span>
    <span>Bagian 2 &mdash; Kontrol, Watch HUD &amp; Kerusakan Mobil</span>
  </div>

  <div class="sec-tag">02 &bull; Pengalaman Bermain &amp; Antarmuka</div>
  <h1 class="sec-title">Kamera FPP/TPP, Shift-Lock, Watch HUD Ringkas &amp; Sistem Kerusakan</h1>

  <div class="grid-2" style="margin-bottom: 8px;">
    <div class="card">
      <h3>A. Kamera &amp; Targeting (Gaya Roblox PvP)</h3>
      <ul>
        <li><strong>Toggle FPP / TPP (Tombol <code>V</code> / UI):</strong>
          <br>&bull; <em>TPP (Default):</em> Kamera mengikuti belakang mobil dengan <em>spring damping</em> halus agar mudah membaca medan arena.
          <br>&bull; <em>FPP:</em> Sudut pandang kap depan/kokpit untuk sensasi balap &amp; duel imersif.</li>
        <li><strong>Shift-Lock Target (Tombol <code>Shift</code>):</strong>
          <br>&bull; Mengunci musuh/NPC terdekat dengan reticle 3D.
          <br>&bull; <code>W/S</code> mengatur jarak maju-mundur terhadap lawan, <code>A/D</code> untuk <em>orbit/drift</em> menyamping, dan skill tembakan otomatis terarah akurat ke target.</li>
      </ul>
    </div>
    <div class="card">
      <h3>B. Watch HUD Pojok Kiri Atas (Simple &amp; Clean)</h3>
      <ul>
        <li><strong>Posisi &amp; Ukuran:</strong> Pojok kiri atas (<code>AnchorPoint (0,0)</code>, margin <code>14px</code>), ringkas setara minimap (<code>110&ndash;130px</code> PC, <code>92&ndash;104px</code> Mobile).</li>
        <li><strong>Komponen Dial Bulat:</strong> Bezel luar warna Rarity/Skin Jam; Arc kiri HP (hijau&rarr;merah) &amp; Arc kanan Boost (cyan); Ring dalam Power Ultimate (<code>0&ndash;100%</code>); tengah dial siluet 4 bagian mobil + ikon elemen.</li>
        <li><strong>Pemisahan UI agar Layar Lega:</strong> Skill CD &amp; Ultimate di <strong>Hotbar bawah</strong>; angka damage/efek berupa <em>floating text</em> (<code>BillboardGui</code>); ikon rusak hanya muncul saat part <code>&lt;70%</code>.</li>
      </ul>
    </div>
  </div>

  <h2 class="sub-title"><span class="dot" style="background:#0EA5E9;"></span>Aset 2D GUI Roblox Siap Pakai (ForgeGUI MCP &rarr; <code>UiAssetCatalog.luau</code>)</h2>
  <div class="fig" style="margin-bottom: 8px;">
    <img src="{imgs['gui_kit']}" style="height: 67mm; object-fit: contain; background: #0C1320;" alt="ForgeGUI Roblox UI Kit">
    <div class="fig-cap">
      <strong>5 Aset RGBA Transparan:</strong>
      <span>Watch HUD Frame &bull; Skill Slot &bull; Gacha/Garage Panel &bull; Cyan &amp; Gold Action Buttons</span>
    </div>
  </div>

  <h2 class="sub-title"><span class="dot" style="background:#EF4444;"></span>C. Sistem Kerusakan 4 Bagian Mobil (Visual + Penalti Gameplay)</h2>
  <table>
    <thead>
      <tr>
        <th style="width:14%;">Bagian</th>
        <th style="width:28%;">Kondisi Kuning (30&ndash;69%)</th>
        <th style="width:29%;">Kondisi Merah (&lt;30%)</th>
        <th style="width:29%;">Feedback Visual di Arena</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Armor</strong></td>
        <td>Damage masuk bertambah <strong>+20%</strong></td>
        <td>Damage masuk bertambah <strong>+40%</strong></td>
        <td>Percikan benturan logam saat tertabrak</td>
      </tr>
      <tr>
        <td><strong>Engine</strong></td>
        <td>Kecepatan puncak (<em>top speed</em>) <strong>&minus;15%</strong></td>
        <td>Kecepatan puncak (<em>top speed</em>) <strong>&minus;30%</strong></td>
        <td>Asap gelap keluar dari kap &amp; knalpot</td>
      </tr>
      <tr>
        <td><strong>Tires</strong></td>
        <td>Traksi / <em>grip</em> berkurang (lebih licin)</td>
        <td>Sangat licin saat menikung &amp; <em>drift</em></td>
        <td>Percikan gesekan ban &amp; jejak selip</td>
      </tr>
      <tr>
        <td><strong>Core</strong></td>
        <td>Pemulihan cooldown skill <strong>&minus;20%</strong></td>
        <td>Pemulihan cooldown skill <strong>&minus;35%</strong></td>
        <td>Aura energi elemen berkedip tidak stabil</td>
      </tr>
    </tbody>
  </table>

  <h2 class="sub-title"><span class="dot" style="background:#0F172A;"></span>D. Parameter Dasar Kendaraan, Jam Tangan &amp; Match (<code>Config.luau</code>)</h2>
  <table class="compact">
    <thead>
      <tr>
        <th>Kategori</th>
        <th>Parameter Terkunci (Baseline Awal)</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td style="width:18%;"><strong>Kendaraan</strong></td>
        <td>Base HP <code>100</code> &bull; Base Speed <code>65</code> &bull; Boost Multiplier <code>&times;1.5</code> &bull; Max Boost Energy <code>100</code> (Biaya <code>35</code>, Regen <code>12/dtk</code>) &bull; Durasi Shield <code>4 dtk</code> &bull; Weapon Base Damage <code>20</code></td>
      </tr>
      <tr>
        <td><strong>Cooldown Watch</strong></td>
        <td>Summon Car <code>2.0 dtk</code> &bull; Recall Car <code>1.0 dtk</code> &bull; Activate Boost <code>3.0 dtk</code> &bull; Fire Weapon <code>0.75 dtk</code> &bull; Toggle Shield <code>8.0 dtk</code></td>
      </tr>
      <tr>
        <td><strong>Siklus Match</strong></td>
        <td>Min Pemain <code>2</code> &bull; Lobby <code>10 dtk</code> &bull; Countdown <code>5 dtk</code> &bull; Durasi Ronde <code>180 dtk</code> &bull; Intermission <code>8 dtk</code></td>
      </tr>
    </tbody>
  </table>

  <div class="page-footer">
    <span>gameRblx &mdash; Rangkuman Perencanaan Game (GDD)</span>
    <span class="page-num">Halaman 2 / 7</span>
  </div>
</section>

<!-- ===================== PAGE 3: 4 KELAS ELEMEN (13 ELEMEN + EVOLVE WATER->ICE) ===================== -->
<section class="page">
  <div class="page-header">
    <span class="brand">gameRblx &bull; Watch Car Battle PvP</span>
    <span>Bagian 3 &mdash; Sistem 4 Kelas Elemen (13 Elemen Unik)</span>
  </div>

  <div class="sec-tag">03 &bull; Roster Elemen &amp; Identitas Mobil</div>
  <h1 class="sec-title">Pembagian 4 Kelas Elemen &amp; Mekanik Gerak Khas</h1>
  <p style="font-size:8.2pt; color:#334155; margin-bottom:6px;">
    Setiap mobil memiliki <strong>1 Elemen Bawaan</strong> yang selalu dipertahankan saat berganti part.
    <strong>Es (<code>Ice</code>)</strong> diposisikan sebagai <strong>bentuk Evolusi dari Air (<code>Water</code>)</strong>, sehingga terdapat
    <strong>13 Elemen Dasar (Stage-1)</strong> dalam 4 Kelas Progresi:
  </p>

  <h2 class="sub-title" style="margin-top:4px;"><span class="pill p-starter">KELAS 1 &bull; STARTER</span> Common / Uncommon &mdash; 4 Elemen (Bebas Pilih 1 Gratis di Awal)</h2>
  <table class="compact">
    <thead>
      <tr>
        <th style="width:16%;">Elemen &amp; Mobil</th>
        <th style="width:17%;">Dodge / Gerak Khas</th>
        <th style="width:37%;">Efek Pertarungan Khas</th>
        <th style="width:30%;">Jalur Evolusi (Tier 2 &rarr; Tier 3)</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Api (Fire)</strong><br><em>Phoenix Aero</em></td>
        <td><em>Oil Spill &amp; Ignite</em></td>
        <td>Dodge menumpahkan minyak; Boost/Skill membakarnya menjadi zona api DoT.</td>
        <td><code>Fire &rarr; Blaze / Blue Flame &rarr; Inferno</code></td>
      </tr>
      <tr>
        <td><strong>Air (Water)</strong><br><em>Abyssal Manta</em></td>
        <td><em>Hydro Surge</em></td>
        <td>Selancar gelombang cepat, mendorong lawan, &amp; memberi status <em>Wet</em>.</td>
        <td><strong><code>Water &rarr; Ice (Ice Slide) &rarr; Absolute Zero</code></strong></td>
      </tr>
      <tr>
        <td><strong>Angin (Wind)</strong><br><em>Zephyr Falcon</em></td>
        <td><em>Aero Glide</em></td>
        <td>Terbang sementara melewati jebakan darat &amp; tabrakan bawah (<em>capped altitude</em>).</td>
        <td><code>Wind &rarr; Cyclone &rarr; Skybreaker</code></td>
      </tr>
      <tr>
        <td><strong>Batu (Earth)</strong><br><em>Crystal Geode</em></td>
        <td><em>Submerge</em></td>
        <td>Menyelam bawah tanah (kebal serangan darat, anti-<em>void</em>), muncul meledak (<em>Knockup</em>).</td>
        <td><code>Earth &rarr; Obsidian / Crystal &rarr; Tectonic</code></td>
      </tr>
    </tbody>
  </table>

  <h2 class="sub-title"><span class="pill p-adv">KELAS 2 &bull; ADVANCED</span> Rare &mdash; 4 Elemen Taktis</h2>
  <table class="compact">
    <thead>
      <tr>
        <th style="width:20%;">Elemen &amp; Mobil</th>
        <th style="width:20%;">Dodge / Gerak Khas</th>
        <th style="width:60%;">Efek Pertarungan Khas</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Petir (Lightning)</strong> &mdash; <em>Voltspike</em></td>
        <td><em>Volt Surge</em></td>
        <td>Dash zig-zag berkecepatan tinggi di permukaan + <em>Chain Shock</em> yang mengganggu cooldown lawan.</td>
      </tr>
      <tr>
        <td><strong>Metal (Metal)</strong> &mdash; <em>Chrome Valkyrie</em></td>
        <td><em>Iron Guard</em></td>
        <td>Mode baja berat: anti-knockback + bonus damage tabrakan (<em>ramming</em>) keras.</td>
      </tr>
      <tr>
        <td><strong>Alam (Nature)</strong> &mdash; <em>Thornrunner</em></td>
        <td><em>Thorn Dash</em></td>
        <td>Menebar akar berduri (<em>Root / Slow</em>) + regenerasi tipis HP / kondisi part.</td>
      </tr>
      <tr>
        <td><strong>Racun (Toxic)</strong> &mdash; <em>Viper Striker</em></td>
        <td><em>Venom Trail</em></td>
        <td>Meninggalkan jejak kabut/cairan korosif yang mengikis HP (DoT) &amp; ketahanan <em>Armor</em>.</td>
      </tr>
    </tbody>
  </table>

  <h2 class="sub-title"><span class="pill p-eclipse">KELAS 3 &bull; ECLIPSE</span> Epic &mdash; 2 Elemen Kontras</h2>
  <table class="compact">
    <thead>
      <tr>
        <th style="width:20%;">Elemen &amp; Mobil</th>
        <th style="width:20%;">Dodge / Gerak Khas</th>
        <th style="width:60%;">Efek Pertarungan Khas</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Bayangan (Shadow)</strong> &mdash; <em>Spectral Wraith</em></td>
        <td><em>Phase Cloak</em></td>
        <td>Semi-transparan singkat (obsidian hitam + aura abu menyala) + <em>Curse</em> pengganggu <em>Shift-Lock</em> lawan.</td>
      </tr>
      <tr>
        <td><strong>Cahaya (Light)</strong> &mdash; <em>Photon Drifter</em></td>
        <td><em>Prism Dash</em></td>
        <td><em>Light-Speed Dash</em> lurus super cepat dengan jejak sinar + efek <em>Flash</em> (silau singkat).</td>
      </tr>
    </tbody>
  </table>

  <h2 class="sub-title"><span class="pill p-cosmic">KELAS 4 &bull; COSMIC / APEX</span> Legendary / Mythic &mdash; 3 Elemen Pengendali Ruang-Waktu</h2>
  <table class="compact">
    <thead>
      <tr>
        <th style="width:20%;">Elemen &amp; Mobil</th>
        <th style="width:20%;">Dodge / Gerak Khas</th>
        <th style="width:60%;">Efek Pertarungan Khas</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Gravitasi (Gravity)</strong> &mdash; <em>Nebula Vortex</em></td>
        <td><em>Zero-G / Gravity Well</em></td>
        <td>Mengubah bobot mobil, menarik atau mengangkat lawan ke udara, serta membelokkan proyektil.</td>
      </tr>
      <tr>
        <td><strong>Waktu (Chrono)</strong> &mdash; <em>Hourglass Hyper</em></td>
        <td><em>Time Rewind</em></td>
        <td>Kembali ke posisi (&amp; sebagian HP) 1,5&ndash;2 detik lalu; zona <em>Time Slow</em> memperlambat gerak &amp; CD lawan.</td>
      </tr>
      <tr>
        <td><strong>Dimensi (Void)</strong> &mdash; <em>Tesseract Warp</em></td>
        <td><em>Warp Teleport</em> &amp; Portal</td>
        <td><strong>Eksklusif Teleport sejati:</strong> berpindah instan ke arah gerak/samping target <em>Shift-Lock</em> + 2 portal &amp; <em>Dimensional Tear</em>.</td>
      </tr>
    </tbody>
  </table>

  <div class="callout amber">
    <strong>Aturan Balance Teleport (<code>Void</code> &amp; <code>Chrono</code>):</strong> Wajib divalidasi 100% di server menggunakan <code>maxRange</code> + <em>raycast</em> halangan
    (anti-tembus tembok/keluar arena) dan menampilkan <strong><em>telegraph</em> visual singkat 0,25&ndash;0,35 detik</strong> di titik kemunculan agar lawan tetap punya ruang reaksi adil di PvP &amp; Ranked.
  </div>

  <div class="page-footer">
    <span>gameRblx &mdash; Rangkuman Perencanaan Game (GDD)</span>
    <span class="page-num">Halaman 3 / 7</span>
  </div>
</section>

<!-- ===================== PAGE 4: COMBINE (FUSION & REACTION) + EVOLVE 3 TIER ===================== -->
<section class="page">
  <div class="page-header">
    <span class="brand">gameRblx &bull; Watch Car Battle PvP</span>
    <span>Bagian 4 &mdash; Combine Elemen (Fusion &amp; Reaction) &amp; Evolusi 3 Tier</span>
  </div>

  <div class="sec-tag">04 &bull; Kedalaman Strategi Elemental</div>
  <h1 class="sec-title">Sistem Dual Combine &amp; Evolusi Elemen 3 Tier</h1>

  <h2 class="sub-title" style="margin-top:4px;"><span class="dot" style="background:#7C3AED;"></span>A. Fusion di Garasi / Jam Tangan (13 Elemen Hybrid)</h2>
  <p style="font-size:8pt; color:#334155; margin-bottom:5px;">
    Pemain dapat menggabungkan <strong>Elemen Bawaan Mobil + Element Core ke-2</strong> (termasuk <code>Ice</code> hasil evolusi <code>Water</code>) di Jam Tangan untuk membentuk elemen <em>Hybrid</em> baru:
  </p>

  <div class="grid-2" style="gap: 8px;">
    <table class="compact">
      <thead>
        <tr><th style="width:40%;">Kombinasi</th><th>Hasil Hybrid &amp; Efek</th></tr>
      </thead>
      <tbody>
        <tr><td><code>Fire + Earth</code></td><td><strong>Magma</strong> &mdash; menyelam bawah tanah + kolam lava cair</td></tr>
        <tr><td><code>Ice + Wind</code></td><td><strong>Blizzard</strong> &mdash; terbang sambil menyebar badai es licin</td></tr>
        <tr><td><code>Fire + Wind</code></td><td><strong>Plasma / Solar</strong> &mdash; boost super cepat berapi + tembakan panas</td></tr>
        <tr><td><code>Lightning + Metal</code></td><td><strong>Electromagnet</strong> &mdash; tarikan magnet + setrum area</td></tr>
        <tr><td><code>Water + Earth</code></td><td><strong>Quicksand</strong> &mdash; zona lumpur pengunci gerak &amp; drift</td></tr>
        <tr><td><code>Ice + Lightning</code></td><td><strong>Superconductor</strong> &mdash; drift super cepat + <em>Stun</em> singkat</td></tr>
        <tr><td><code>Toxic + Wind</code></td><td><strong>Venom Mist</strong> &mdash; awan racun luas yang bergerak</td></tr>
      </tbody>
    </table>
    <table class="compact">
      <thead>
        <tr><th style="width:40%;">Kombinasi</th><th>Hasil Hybrid &amp; Efek</th></tr>
      </thead>
      <tbody>
        <tr><td><code>Toxic + Nature</code></td><td><strong>Blightthorn</strong> &mdash; akar beracun pengikis HP + <em>Root</em></td></tr>
        <tr><td><code>Fire + Shadow</code></td><td><strong>Darkflame</strong> &mdash; api gelap penghambat pemulihan <em>Core</em>/CD</td></tr>
        <tr><td><code>Gravity + Void</code></td><td><strong>Event Horizon</strong> &mdash; tarikan vakum + ledakan dimensi</td></tr>
        <tr><td><code>Void + Light</code></td><td><strong>Flash Warp</strong> &mdash; teleport instan + ledakan cahaya silau</td></tr>
        <tr><td><code>Void + Chrono</code></td><td><strong>Paradox / Spacetime</strong> &mdash; jangkar bayangan &amp; <em>swap</em> posisi</td></tr>
        <tr><td><code>Chrono + Light</code></td><td><strong>Chrono Nova</strong> &mdash; <em>light-speed dash</em> + <em>Time Freeze</em> singkat</td></tr>
        <tr style="background:#EFF6FF;"><td colspan="2" style="color:#1E40AF; font-size:7.3pt;"><em>*Catatan:</em> <code>Ice</code> berasal dari evolusi <code>Water</code> (Tier 2).</td></tr>
      </tbody>
    </table>
  </div>

  <h2 class="sub-title"><span class="dot" style="background:#0EA5E9;"></span>B. Elemental Reaction Live di Arena (Saat Pertarungan)</h2>
  <p style="font-size:8pt; color:#334155; margin-bottom:5px;">
    Terpicu secara otomatis dan dinamis ketika 2 zona, jejak, atau proyektil elemen berbeda bertabrakan di arena (mendukung kerja sama tim 2v2 maupun taktik kacau FFA 4&ndash;8):
  </p>
  <table class="compact">
    <thead>
      <tr>
        <th style="width:26%;">Pertemuan Efek</th>
        <th style="width:22%;">Nama Reaksi</th>
        <th style="width:52%;">Dampak Taktis di Arena</th>
      </tr>
    </thead>
    <tbody>
      <tr><td><code>Water (Wet) + Lightning</code></td><td><strong>Electro-Shock</strong></td><td>Sambaran listrik area yang memicu <em>Stun</em> singkat pada lawan basah.</td></tr>
      <tr><td><code>Water (Wet) + Ice</code></td><td><strong>Deep Freeze</strong></td><td>Membekukan mobil lawan lebih lama dibanding efek es standar.</td></tr>
      <tr><td><code>Fire + Wind</code></td><td><strong>Firestorm</strong></td><td>Memperluas ukuran &amp; mendorong zona api ke arah lawan.</td></tr>
      <tr><td><code>Fire + Water</code></td><td><strong>Steam Cloud</strong></td><td>Memunculkan kabut uap tebal pemutus jarak pandang &amp; <em>Shift-Lock</em>.</td></tr>
      <tr><td><code>Fire + Toxic</code></td><td><strong>Toxic Blast</strong></td><td>Ledakan gas beracun instan dengan burst damage area.</td></tr>
      <tr><td><code>Nature + Water</code></td><td><strong>Overgrowth</strong></td><td>Akar berduri membesar &amp; memperpanjang durasi <em>Root</em>.</td></tr>
    </tbody>
  </table>

  <h2 class="sub-title"><span class="dot" style="background:#F59E0B;"></span>C. Sistem Evolusi Elemen (3 Tier Progresi)</h2>
  <div class="loop-grid" style="grid-template-columns: repeat(3, 1fr); margin-bottom: 7px;">
    <div class="loop-step" style="border-top: 3px solid #64748B;">
      <div class="loop-num">TIER 1</div>
      <h3>Base Form (Stage-1)</h3>
      <p>13 mobil dasar yang tersedia di tahap awal dengan siluet bersih, dodge dasar, dan skill level awal.</p>
    </div>
    <div class="loop-step" style="border-top: 3px solid #0284C7;">
      <div class="loop-num">TIER 2</div>
      <h3>Ascended Form</h3>
      <p>Peningkatan visual &amp; mekanik elemen — termasuk evolusi spesial <strong><code>Water &rarr; Ice</code></strong> (<em>Ice Slide</em>).</p>
    </div>
    <div class="loop-step" style="border-top: 3px solid #D97706;">
      <div class="loop-num">TIER 3</div>
      <h3>Awakened Form</h3>
      <p>Bentuk puncak (<em>Inferno, Absolute Zero, Skybreaker, Tectonic</em>, dll.) dengan aura &amp; ultimate maksimal.</p>
    </div>
  </div>

  <div class="grid-2">
    <div class="card">
      <h3>Syarat Membuka Evolusi</h3>
      <ul>
        <li><strong>Level Skill Elemen:</strong> Mencapai target level (EXP khusus skill dari mengalahkan <strong>NPC Mobil Aura Jahat</strong>).</li>
        <li><strong>Evolution Core / Essence:</strong> Material langka dari drop <strong>Boss NPC PvE</strong>, hadiah musiman <strong>Ranked</strong>, atau peluang langka <strong>AFK Spot</strong>.</li>
      </ul>
    </div>
    <div class="card" style="background:#FFFBEB; border-color:#FDE68A;">
      <h3>Aturan Balance Evolusi di PvP</h3>
      <ul>
        <li>Kenaikan stat dasar dari <em>Evolve</em> diberi batas atas (<strong><em>capped</em></strong>) agar tidak <em>power-creep</em>.</li>
        <li><strong>Elemen Starter yang sudah Evolve</strong> dirancang tetap kompetitif melawan Kelas 2&ndash;4 lewat build part bersinergi &amp; eksekusi mekanik pemain.</li>
      </ul>
    </div>
  </div>

  <div class="page-footer">
    <span>gameRblx &mdash; Rangkuman Perencanaan Game (GDD)</span>
    <span class="page-num">Halaman 4 / 7</span>
  </div>
</section>

<!-- ===================== PAGE 5: RARITY, PART MODULAR & FORMULA BALANCE ===================== -->
<section class="page">
  <div class="page-header">
    <span class="brand">gameRblx &bull; Watch Car Battle PvP</span>
    <span>Bagian 5 &mdash; Klasifikasi Rarity, 20 Part Modular &amp; Formula Balance</span>
  </div>

  <div class="sec-tag">05 &bull; Modifikasi Kendaraan &amp; Keseimbangan Kompetitif</div>
  <h1 class="sec-title">Base Power Floor + Capped Synergy &amp; Katalog 20 Part Modular</h1>

  <div class="grid-2" style="margin-bottom: 6px;">
    <div class="card">
      <h3>A. Bobot Power Dasar &amp; Multiplier Sinergi</h3>
      <p style="font-size:7.8pt; color:#334155; margin-bottom:4px;">
        Berlaku pada Jam Tangan, 4 Slot Part (<code>Armor</code>, <code>Engine</code>, <code>Tires</code>, <code>Core</code>), Skill, &amp; Skin:
      </p>
      <div style="display:flex; gap:4px; flex-wrap:wrap; margin-bottom:5px;">
        <span class="pill p-common">Common = 12</span>
        <span class="pill p-uncommon">Uncommon = 16</span>
        <span class="pill p-rare">Rare = 22</span>
        <span class="pill p-epic">Epic = 30</span>
        <span class="pill p-legend">Legendary = 44</span>
      </div>
      <ul>
        <li><strong>Full Synergy (Tag cocok + selaras elemen):</strong> hingga <strong>+30% (<code>&times;1.30</code>)</strong> + aktifkan <strong>Efek Combo Unik</strong>.</li>
        <li><strong>Neutral:</strong> <code>&times;1.00</code> &bull; <strong>Conflict (asal pasang):</strong> <strong>&minus;15% (<code>&times;0.85</code>)</strong>, tanpa combo.</li>
        <li><strong>Visual Modular (<em>Adaptive Element Tint</em>):</strong> Model 3D berubah sesuai part yang dipasang, namun warna energi/neon otomatis menyatu dengan elemen bawaan mobil.</li>
      </ul>
    </div>

    <div class="card">
      <h3>B. Verifikasi Uji Kasus Balance</h3>
      <div style="font-size:7.6pt; font-weight:700; color:#0284C7; margin-bottom:2px;">Kasus 1: Build Sinergi Bisa Kalahkan 1 Tier Lebih Tinggi (Asal Pasang)</div>
      <div class="bar-wrap">
        <div class="bar-label"><span>[Epic, Rare, Common, Common] &bull; Full Synergy</span><span>98.8 + Combo</span></div>
        <div class="bar-track"><div class="bar-fill" style="width:82%; background:#10B981;"></div></div>
      </div>
      <div class="bar-wrap">
        <div class="bar-label"><span>[Epic, Epic, Epic, Epic] &bull; Conflict (&times;0.85)</span><span>102.0</span></div>
        <div class="bar-track"><div class="bar-fill" style="width:85%; background:#94A3B8;"></div></div>
      </div>
      <div style="font-size:7.2pt; color:#475569; margin-bottom:6px;">&rarr; Selisih hanya ~3%; build bersinergi <strong>bisa menang lewat efek combo &amp; skill pemain</strong>.</div>

      <div style="font-size:7.6pt; font-weight:700; color:#D97706; margin-bottom:2px;">Kasus 2: Logika Kelas Rarity Tinggi Tetap Terjaga</div>
      <div class="bar-wrap">
        <div class="bar-label"><span>[Legendary, Epic, Epic, Rare] &bull; Conflict (&times;0.85)</span><span>107.1</span></div>
        <div class="bar-track"><div class="bar-fill" style="width:90%; background:#F59E0B;"></div></div>
      </div>
      <div class="bar-wrap">
        <div class="bar-label"><span>[Rare, Uncommon, Common, Common] &bull; Full Synergy</span><span>80.6</span></div>
        <div class="bar-track"><div class="bar-fill" style="width:67%; background:#64748B;"></div></div>
      </div>
      <div style="font-size:7.2pt; color:#475569;">&rarr; Tetap unggul <strong>+33%</strong>; mustahil kombinasi rendah mengalahkan Legendary+Epic secara tidak wajar.</div>
    </div>
  </div>

  <h2 class="sub-title" style="margin-top:4px;"><span class="dot" style="background:#F59E0B;"></span>C. Katalog Lengkap 20 Part Modular (<code>PartCatalog.luau</code>)</h2>
  <table class="compact">
    <thead>
      <tr>
        <th style="width:12%;">Rarity</th>
        <th style="width:22%;">Armor (Depan)</th>
        <th style="width:22%;">Engine (Mesin)</th>
        <th style="width:22%;">Tires (Roda)</th>
        <th style="width:22%;">Core (Reaktor)</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><span class="pill p-common">Common</span></td>
        <td><strong>Bumper Baja Standar</strong><br><em>Balanced, Metal</em></td>
        <td><strong>Mesin Inline Dasar</strong><br><em>Balanced</em></td>
        <td><strong>Ban Jalanan Standar</strong><br><em>Balanced</em></td>
        <td><strong>Sel Energi Standar</strong><br><em>Balanced</em></td>
      </tr>
      <tr>
        <td><span class="pill p-uncommon">Uncommon</span></td>
        <td><strong>Ram Tanduk Baja</strong><br><em>Heavy, Earth, Metal</em></td>
        <td><strong>Turbo Drift Ringan</strong><br><em>Drift, Ice, Wind</em></td>
        <td><strong>Ban Drift Licin</strong><br><em>Drift, Ice, Lightning</em></td>
        <td><strong>Kumparan Termal</strong><br><em>Burst, Fire, Toxic</em></td>
      </tr>
      <tr>
        <td><span class="pill p-rare">Rare</span></td>
        <td><strong>Splitter Aero Tajam</strong><br><em>Drift, Wind, Ice</em></td>
        <td><strong>Supercharger V8</strong><br><em>Heavy, Fire, Metal</em></td>
        <td><strong>Ban Offroad Cakar</strong><br><em>Heavy, Earth, Nature</em></td>
        <td><strong>Kapasitor Krio-Drift</strong><br><em>Drift, Ice, Water, Nature</em></td>
      </tr>
      <tr>
        <td><span class="pill p-epic">Epic</span></td>
        <td><strong>Tameng Duri Juggernaut</strong><br><em>Heavy, Fire, Earth, Toxic</em></td>
        <td><strong>Turbin Ganda Elemental</strong><br><em>Burst, Ice, Water, Lightning</em></td>
        <td><strong>Roda Bilah Aero-Hydro</strong><br><em>Drift, Wind, Water, Toxic</em></td>
        <td><strong>Inti Overdrive Petir</strong><br><em>Burst, Lightning, Metal, Shadow</em></td>
      </tr>
      <tr>
        <td><span class="pill p-legend">Legendary</span></td>
        <td><strong>Pelindung Prisma Aegis</strong><br><em>Burst, Light, Void, Chrono</em></td>
        <td><strong>Pendorong Singularitas</strong><br><em>Burst, Gravity, Void, Chrono</em></td>
        <td><strong>Pod Hover Mag-Lev</strong><br><em>Burst, Gravity, Light, Shadow</em></td>
        <td><strong>Reaktor Chrono-Rift</strong><br><em>Burst, Chrono, Void, Gravity, Light</em></td>
      </tr>
    </tbody>
  </table>

  <div class="fig" style="margin-top: 4px;">
    <img src="{imgs['parts_sheet']}" style="height: 61mm; object-fit: contain; background: #141C2B;" alt="Concept Art 4 Slot Modular Parts">
    <div class="fig-cap"><strong>Acuan Konsep 4 Slot Part Modular (Rare &rarr; Epic &rarr; Legendary)</strong><span>docs/concepts/watch_car_parts_concept_sheet.jpg</span></div>
  </div>

  <div class="page-footer">
    <span>gameRblx &mdash; Rangkuman Perencanaan Game (GDD)</span>
    <span class="page-num">Halaman 5 / 7</span>
  </div>
</section>

<!-- ===================== PAGE 6: SLOT, GACHA, REDEEM CODE, MODE & PVE/AFK ===================== -->
<section class="page">
  <div class="page-header">
    <span class="brand">gameRblx &bull; Watch Car Battle PvP</span>
    <span>Bagian 6 &mdash; Sistem Slot, Gacha, Redeem Code, Mode &amp; PvE / AFK</span>
  </div>

  <div class="sec-tag">06 &bull; Progresi, Ekonomi &amp; Mode Permainan</div>
  <h1 class="sec-title">Sistem Slot Elemen, Gacha (Normal/Lucky), Mode PvP &amp; PvE</h1>

  <h2 class="sub-title" style="margin-top:3px;"><span class="dot" style="background:#0EA5E9;"></span>A. Sistem Slot Penyimpanan Elemen</h2>
  <div class="loop-grid" style="grid-template-columns: repeat(3, 1fr); margin-bottom: 7px;">
    <div class="loop-step" style="border-top: 3px solid #10B981;">
      <div class="loop-num">SLOT 1 &bull; GRATIS</div>
      <h3>Starter Bebas Pilih</h3>
      <p>Pemain baru memilih 1 dari 4 Starter (Fire, Water, Wind, Earth). Bisa diganti kapan saja lewat Gacha.</p>
    </div>
    <div class="loop-step" style="border-top: 3px solid #0284C7;">
      <div class="loop-num">SLOT 2 &bull; GRATIS</div>
      <h3>Progresi Level / Misi</h3>
      <p>Terbuka otomatis tanpa bayar saat mencapai milestone Level / Misi — jalur F2P untuk simpan 2 elemen / Fusion.</p>
    </div>
    <div class="loop-step" style="border-top: 3px solid #D97706;">
      <div class="loop-num">SLOT 3+ &bull; GAMEPASS</div>
      <h3>Ekspansi Robux</h3>
      <p>Slot tambahan (3, 4, dst.) tersedia melalui Robux Gamepass (<code>MarketplaceService</code>) untuk kolektor &amp; fleksibilitas meta.</p>
    </div>
  </div>

  <h2 class="sub-title"><span class="dot" style="background:#F59E0B;"></span>B. Sistem Gacha: Normal Spin vs Lucky Spin &amp; Redeem Code</h2>
  <table class="compact">
    <thead>
      <tr>
        <th style="width:15%;">Jenis Spin</th>
        <th style="width:30%;">Cara Mendapatkan</th>
        <th style="width:30%;">Target Peluang (Drop Rate)</th>
        <th style="width:25%;">Pity System</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Normal Spin</strong></td>
        <td>Beli pakai <strong>Koin Game</strong> (hasil misi, PvE NPC, match PvP/FFA) &amp; <strong>Token Spin</strong> dari Misi/Daily.</td>
        <td>Starter <strong>68%</strong> &bull; Advanced <strong>24%</strong><br>Eclipse <strong>6,5%</strong> &bull; Cosmic <strong>1,5%</strong></td>
        <td>Garansi min. Kelas 2 tiap <strong>10 spin</strong>; garansi Kelas 3+ tiap <strong>50 spin</strong>.</td>
      </tr>
      <tr>
        <td><strong>Lucky Spin</strong><br><em>(Boosted)</em></td>
        <td>1. Naik <strong>Level kelipatan 10</strong> (Lv.10, 20, 30...)<br>2. Misi Khusus / Boss Achievement<br>3. Beli pakai <strong>Robux</strong> (<em>DevProduct</em>)<br>4. <strong>Redeem Code</strong> event/promo</td>
        <td>Advanced <strong>50%</strong> &bull; Eclipse <strong>35%</strong><br>Cosmic <strong>15%</strong> <em>(tanpa Starter)</em></td>
        <td>Garansi min. Kelas 3 tiap <strong>5 Lucky Spin</strong>; garansi Kelas 4 tiap <strong>20 Lucky Spin</strong>.</td>
      </tr>
    </tbody>
  </table>

  <div class="callout" style="margin-top:2px; margin-bottom:7px;">
    <strong>Redeem Code &amp; Kepatuhan Kebijakan Roblox:</strong> (1) Semua <strong>Redeem Code</strong> divalidasi 100% di server dan dicatat di <code>DataStore</code> agar anti-klaim ganda;
    (2) Persentase peluang Normal &amp; Lucky Spin wajib tampil transparan di UI Gacha;
    (3) Server memeriksa <code>PolicyService:GetPolicyInfoForPlayerAsync(player).ArePaidRandomItemsRestricted</code> untuk menyembunyikan pembelian Lucky Spin Robux di wilayah yang dibatasi (spin gratis tetap berjalan normal).
  </div>

  <h2 class="sub-title"><span class="dot" style="background:#8B5CF6;"></span>C. 5 Mode Permainan, PvE Aura Jahat, Skill Leveling &amp; AFK Spot</h2>
  <table>
    <thead>
      <tr>
        <th style="width:22%;">Mode / Fitur</th>
        <th style="width:45%;">Mekanik Inti</th>
        <th style="width:33%;">Hadiah &amp; Tujuan Progresi</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>1. PvP Casual</strong><br><em>(1v1 / 2v2)</em></td>
        <td>Duel cepat bebas tekanan untuk menguji kombinasi part, sinergi tim, dan latihan Shift-Lock.</td>
        <td>Koin gacha, progres misi harian, EXP Akun &amp; Skill.</td>
      </tr>
      <tr>
        <td><strong>2. PvP Ranked</strong><br><em>(Kompetitif)</em></td>
        <td>Matchmaking seimbang berbasis rating/tier kompetitif dengan aturan balance ketat &amp; leaderboard.</td>
        <td>Peringkat tier, hadiah musiman, &amp; <em>Evolution Core</em>.</td>
      </tr>
      <tr>
        <td><strong>3. Arena FFA</strong><br><em>(4&ndash;8 Pemain)</em></td>
        <td>Pertarungan bebas multi-pemain di Grand Stadium Arena; pemenang berdasarkan <em>last car standing</em> / skor eliminasi.</td>
        <td>Bonus koin tinggi, aksi reaksi elemen massal, &amp; misi FFA.</td>
      </tr>
      <tr>
        <td><strong>4. PvE: Mobil Aura Jahat (NPC)</strong></td>
        <td>NPC musuh beraura jahat bertingkat (<strong>Minion &rarr; Elite &rarr; Boss</strong>) dengan kekuatan &amp; skala EXP berbeda.</td>
        <td><strong>EXP per Skill</strong> (syarat Evolve), <strong>EXP Akun</strong> (Slot 2 &amp; Lucky Spin Lv.10+), koin, &amp; drop Part/Core.</td>
      </tr>
      <tr>
        <td><strong>5. AFK Spot</strong><br><em>(Watch Charging Zone)</em></td>
        <td>Zona plaza jam raksasa di lobby (posisi divalidasi server) yang melakukan roll berkala otomatis saat pemain beristirahat.</td>
        <td>Koin berkala, material evolusi, &amp; peluang item langka tanpa <em>exploit</em> client.</td>
      </tr>
    </tbody>
  </table>

  <div class="card" style="background:#F8FAFC; margin-top:4px;">
    <h3>Ringkasan Tantangan Teknis Utama &amp; Strategi Mitigasi</h3>
    <ul style="columns: 2; column-gap: 18px;">
      <li><strong>Fisika Mobil RC Stabil:</strong> Custom Raycast + <code>LinearVelocity</code> + auto-upright agar responsif &amp; tidak mudah terbalik.</li>
      <li><strong>Anti-Exploit Teleport &amp; Submerge:</strong> Validasi <code>maxRange</code>, raycast dinding, &amp; anti-<em>void collider</em> di server.</li>
      <li><strong>Optimasi Mobile Roblox:</strong> Mesh 3D modular ringan, <code>SurfaceAppearance</code>/decal efisien, dan efek partikel terkontrol.</li>
      <li><strong>Keamanan Data &amp; Ekonomi:</strong> <em>Session-locked DataStore</em> (<code>ProfileStore</code>), validasi gacha/redeem/AFK 100% server-authoritative.</li>
    </ul>
  </div>

  <div class="page-footer">
    <span>gameRblx &mdash; Rangkuman Perencanaan Game (GDD)</span>
    <span class="page-num">Halaman 6 / 7</span>
  </div>
</section>

<!-- ===================== PAGE 7: ASET TERKINI, ARSITEKTUR & ROADMAP ===================== -->
<section class="page">
  <div class="page-header">
    <span class="brand">gameRblx &bull; Watch Car Battle PvP</span>
    <span>Bagian 7 &mdash; Status Aset, Arsitektur Rojo &amp; Roadmap Implementasi</span>
  </div>

  <div class="sec-tag">07 &bull; Status Produksi &amp; Rencana Eksekusi</div>
  <h1 class="sec-title">Inventaris Aset Selesai &amp; Roadmap Pengembangan (Phase 0 &rarr; 5)</h1>

  <div class="img-grid-2" style="margin-bottom: 8px;">
    <div class="fig">
      <img src="{imgs['arena_pov']}" style="height: 46mm;" alt="Arena Track POV">
      <div class="fig-cap"><strong>Grand Stadium Track POV</strong><span>assets/3d/map/watch_car_arena.glb (1.04 MB)</span></div>
    </div>
    <div class="fig">
      <img src="{imgs['roster_14']}" style="height: 46mm; object-fit: contain; background: #0C1320;" alt="Concept Roster 14 Cars">
      <div class="fig-cap"><strong>Konsep Visual Resmi (14 Mobil)</strong><span>watch_car_all_14_roster.jpg</span></div>
    </div>
  </div>

  <h2 class="sub-title" style="margin-top:2px;"><span class="dot" style="background:#059669;"></span>A. Ringkasan Aset &amp; Fondasi Kode yang Sudah Tersedia di GitHub</h2>
  <table class="compact" style="margin-bottom: 7px;">
    <thead>
      <tr>
        <th style="width:23%;">Komponen</th>
        <th style="width:45%;">Lokasi di Repositori</th>
        <th style="width:32%;">Status Verifikasi</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>13 Mobil 3D Stage-1</strong></td>
        <td><code>assets/3d/cars/01_fire_*.glb</code> s.d. <code>13_void_*.glb</code></td>
        <td>Sculta V4, <em>strict manifold</em> <code>WT=ok NM=0 B=0</code></td>
      </tr>
      <tr>
        <td><strong>Map 3D Stadium Arena</strong></td>
        <td><code>assets/3d/map/watch_car_arena.glb</code> + <code>ArenaMapBuilder.luau</code></td>
        <td>35 mesh modular (13.432 poly) + AFK Watch Plaza</td>
      </tr>
      <tr>
        <td><strong>5 Aset 2D GUI Roblox</strong></td>
        <td><code>assets/gui/*.png</code> + <code>src/shared/Catalogs/UiAssetCatalog.luau</code></td>
        <td>RGBA transparan bersih via ForgeGUI MCP</td>
      </tr>
      <tr>
        <td><strong>Fondasi Rojo + Luau</strong></td>
        <td><code>src/shared/</code>, <code>src/server/</code>, <code>src/client/</code> (18 file)</td>
        <td><code>--!strict</code>, Katalog 13 mobil &amp; 20 part + Showroom</td>
      </tr>
    </tbody>
  </table>

  <h2 class="sub-title"><span class="dot" style="background:#0284C7;"></span>B. Roadmap Implementasi Teknis (Rojo / Luau)</h2>

  <div class="phase-box done">
    <div class="phase-head">
      <strong>Phase 0 &amp; 0.5 &mdash; Perencanaan GDD, Konsep Visual, Katalog &amp; Blockout 3D</strong>
      <span class="pill p-done">SELESAI</span>
    </div>
    <div class="phase-body">
      Finalisasi <code>GAME_DESIGN.md</code>, eksplorasi 6 alternatif/elemen, katalog 13 mobil Stage-1 + 20 part modular, serta <code>CarBlockoutBuilder</code> &amp; <code>AssetShowroomBuilder</code>.
    </div>
  </div>

  <div class="phase-box done">
    <div class="phase-head">
      <strong>Phase 0.75 &mdash; Aset 3D Stage-1 (Sculta V4), Map Arena (Blender) &amp; UI Kit (ForgeGUI)</strong>
      <span class="pill p-done">SELESAI</span>
    </div>
    <div class="phase-body">
      Seluruh 13 mobil Stage-1 (<code>.sculta &rarr; .glb</code>), Map Grand Battle Stadium + AFK Watch Plaza (<code>.glb</code> &amp; playable Luau), serta 5 aset GUI transparan terintegrasi di repo.
    </div>
  </div>

  <div class="phase-box next">
    <div class="phase-head">
      <strong>Phase 1 &mdash; Core RC Physics, FPP/TPP, Shift-Lock, <code>ElementRegistry</code> &amp; Watch HUD</strong>
      <span class="pill p-next">TAHAP BERIKUTNYA</span>
    </div>
    <div class="phase-body">
      Controller RC kustom (raycast + <code>LinearVelocity</code> + auto-upright), kamera FPP/TPP (<code>V</code>), Shift-Lock (<code>Shift</code>), Watch HUD pojok kiri atas (memakai aset ForgeGUI), kerusakan 4 bagian, &amp; 4 elemen Starter + reaksi arena dasar.
    </div>
  </div>

  <div class="phase-box plan">
    <div class="phase-head">
      <strong>Phase 2 &mdash; Slot, Gacha (Normal/Lucky Spin), Redeem Code, Part Synergy &amp; DataStore</strong>
      <span class="pill p-plan">DIRENCANAKAN</span>
    </div>
    <div class="phase-body">
      <em>Session-locked DataStore</em> (<code>ProfileStore</code>), UI Gacha transparan + cek <code>PolicyService</code>, Garasi + <code>SynergyCalculator</code>, bonus Lucky Spin level kelipatan 10, &amp; rilis 4 elemen Kelas 2 Advanced.
    </div>
  </div>

  <div class="phase-box plan">
    <div class="phase-head">
      <strong>Phase 3 &mdash; PvE Mobil Aura Jahat (NPC), Level per Skill, Misi &amp; Evolusi (<code>Water &rarr; Ice</code>)</strong>
      <span class="pill p-plan">DIRENCANAKAN</span>
    </div>
    <div class="phase-body">
      AI NPC bertingkat (Minion/Elite/Boss), sistem Misi/Daily Quest, EXP per Skill, Evolusi Tier 2&ndash;3 (termasuk <code>Water &rarr; Ice</code>), serta sistem Fusion 13 elemen Hybrid.
    </div>
  </div>

  <div class="phase-box plan">
    <div class="phase-head">
      <strong>Phase 4 &amp; 5 &mdash; PvP Casual/Ranked, FFA 4&ndash;8, Kelas Eclipse &amp; Cosmic, AFK Spot &amp; Polish</strong>
      <span class="pill p-plan">DIRENCANAKAN</span>
    </div>
    <div class="phase-body">
      Matchmaking Ranked &amp; ronde FFA 4&ndash;8 pemain, rilis 5 elemen khusus (<code>Shadow</code>, <code>Light</code>, <code>Gravity</code>, <code>Chrono</code>, <code>Void</code>), zona AFK server-validated, monetisasi Robux (<code>MarketplaceService</code>), Skin, VFX/SFX, &amp; integrasi mesh 3D final.
    </div>
  </div>

  <div class="page-footer">
    <span>gameRblx &mdash; Rangkuman Perencanaan Game (GDD) &bull; github.com/Fayzz327/gameRblx</span>
    <span class="page-num">Halaman 7 / 7</span>
  </div>
</section>

</body>
</html>
"""


def main():
    os.makedirs(os.path.dirname(OUT_PDF), exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="gamerblx_gdd_pdf_") as tmpdir:
        imgs = {
            "arena": prep_img("docs/renders/sculta_arena_pbr.png", tmpdir, "arena", max_w=1200, quality=88),
            "arena_pov": prep_img("docs/renders/blender_arena_track_pov.png", tmpdir, "arena_pov", max_w=1200, quality=88),
            "cars_sheet": prep_img("docs/renders/sculta_cars_stage1_sheet.png", tmpdir, "cars_sheet", max_w=1400, quality=88),
            "gui_kit": prep_img("docs/renders/forgegui_roblox_assets_sheet.png", tmpdir, "gui_kit", max_w=1400, quality=88),
            "parts_sheet": prep_img("docs/concepts/watch_car_parts_concept_sheet.jpg", tmpdir, "parts_sheet", max_w=1300, quality=88),
            "roster_14": prep_img("docs/concepts/watch_car_all_14_roster.jpg", tmpdir, "roster_14", max_w=1300, quality=88),
        }
        html_path = os.path.join(tmpdir, "gdd.html")
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(build_html(imgs))

        cmd = [
            "google-chrome",
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--allow-file-access-from-files",
            "--no-pdf-header-footer",
            f"--print-to-pdf={OUT_PDF}",
            f"file://{html_path}",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            print("Chrome stderr:", res.stderr)
            raise SystemExit(res.returncode)

    sz_kb = os.path.getsize(OUT_PDF) / 1024.0
    print(f"Generated PDF -> {OUT_PDF} ({sz_kb:.1f} KB)")


if __name__ == "__main__":
    main()
