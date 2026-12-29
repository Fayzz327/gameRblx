#!/usr/bin/env python3
"""
Generate a clean, asset-free 7-page Game Design & Planning Summary PDF (A4)
for gameRblx (Watch Car Battle PvP) using styled HTML/CSS/SVG + Headless Chrome.

Covers purely the core game planning:
  1. Visi, Konsep Watch Car, Gameplay Inti, Kamera (FPP/TPP, Shift-Lock) & Watch HUD
  2. Sistem Kerusakan 4 Bagian & Sistem 4 Kelas Elemen + Rarity Mobil (13 Elemen: Rock & Leaf)
  3. Sistem Combine Elemen (13 Fusion Hybrid & 6 Reaction Live) + Evolusi 3 Tier (Water -> Ice)
  4. Rarity, Mekanisme 4 Part Modular, Penyesuaian Visual/Gameplay, Watch/Skill Rarity & 4 Combo
  5. Sistem Slot Elemen, Gacha (Normal Spin & Lucky Spin), Pity, Redeem Code & Policy Roblox
  6. Arsitektur Server Multi-Place (Hub, PvP Arena, PvE Farming Tier 1-4) & 5 Mode Permainan
  7. Tantangan Teknis, Keamanan Lintas-Server & Tahapan Pengembangan (Roadmap Phase 1 -> Phase 5)

Output:
  docs/gameRblx_Game_Design_Summary.pdf
"""

import os
import subprocess
import tempfile

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_PDF = os.path.join(REPO_ROOT, "docs", "gameRblx_Game_Design_Summary.pdf")

WATCH_HUD_SVG = """
<svg viewBox="0 0 210 150" width="100%" height="128" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bgDial" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0B1324"/>
      <stop offset="100%" stop-color="#16223A"/>
    </linearGradient>
  </defs>
  <!-- Outer Bezel (Rarity Ring) -->
  <circle cx="72" cy="75" r="62" fill="url(#bgDial)" stroke="#F59E0B" stroke-width="5"/>
  <circle cx="72" cy="75" r="55" fill="none" stroke="#1E293B" stroke-width="6"/>
  <!-- Left Arc: HP (Green) -->
  <path d="M 30 112 A 55 55 0 0 1 46 26" fill="none" stroke="#22C55E" stroke-width="6.5" stroke-linecap="round"/>
  <!-- Right Arc: Boost (Cyan) -->
  <path d="M 98 26 A 55 55 0 0 1 114 112" fill="none" stroke="#38BDF8" stroke-width="6.5" stroke-linecap="round"/>
  <!-- Inner Ultimate Ring -->
  <circle cx="72" cy="75" r="44" fill="none" stroke="#334155" stroke-width="2.5"/>
  <path d="M 72 31 A 44 44 0 1 1 32 94" fill="none" stroke="#A855F7" stroke-width="3" stroke-linecap="round"/>
  <!-- Top-down mini car silhouette (4 damage zones) -->
  <!-- Armor (front) -->
  <rect x="61" y="45" width="22" height="8" rx="3" fill="#22C55E"/>
  <!-- Engine (hood) -->
  <rect x="63" y="55" width="18" height="14" rx="3" fill="#FACC15"/>
  <!-- Core (center) -->
  <circle cx="72" cy="78" r="6.5" fill="#38BDF8" stroke="#E0F2FE" stroke-width="1.5"/>
  <!-- Tires (4 wheels) -->
  <rect x="53" y="53" width="5" height="13" rx="2" fill="#22C55E"/>
  <rect x="86" y="53" width="5" height="13" rx="2" fill="#22C55E"/>
  <rect x="53" y="81" width="5" height="14" rx="2" fill="#EF4444"/>
  <rect x="86" y="81" width="5" height="14" rx="2" fill="#FACC15"/>
  <!-- Rear body -->
  <rect x="62" y="87" width="20" height="9" rx="3" fill="#475569"/>
  <!-- HP readout -->
  <text x="72" y="110" text-anchor="middle" fill="#F8FAFC" font-size="9" font-weight="700" font-family="Liberation Sans, Arial">84% HP</text>

  <!-- Callout Labels -->
  <line x1="128" y1="36" x2="144" y2="25" stroke="#F59E0B" stroke-width="1.2"/>
  <text x="147" y="28" fill="#0F172A" font-size="7.4" font-weight="700" font-family="Liberation Sans, Arial">Bezel Rarity</text>

  <line x1="126" y1="62" x2="144" y2="55" stroke="#38BDF8" stroke-width="1.2"/>
  <text x="147" y="58" fill="#0F172A" font-size="7.4" font-weight="700" font-family="Liberation Sans, Arial">Arc Boost</text>

  <line x1="114" y1="88" x2="144" y2="84" stroke="#A855F7" stroke-width="1.2"/>
  <text x="147" y="87" fill="#0F172A" font-size="7.4" font-weight="700" font-family="Liberation Sans, Arial">Ring Ultimate</text>

  <line x1="89" y1="95" x2="144" y2="112" stroke="#EF4444" stroke-width="1.2"/>
  <text x="147" y="115" fill="#0F172A" font-size="7.4" font-weight="700" font-family="Liberation Sans, Arial">Status 4 Part</text>

  <line x1="20" y1="54" x2="8" y2="30" stroke="#22C55E" stroke-width="1.2"/>
  <text x="4" y="24" fill="#15803D" font-size="7.2" font-weight="700" font-family="Liberation Sans, Arial">HP</text>
</svg>
"""


def build_html():
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<title>gameRblx — Dokumen Perencanaan Game (Watch Car Battle PvP)</title>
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
    font-size: 9.1pt;
    line-height: 1.44;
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
    padding: 16mm 14mm 12mm 14mm;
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
    margin-bottom: 9px;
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
    font-size: 10pt;
    color: #CBD5E1;
    margin-top: 7px;
    max-width: 175mm;
    line-height: 1.46;
  }}
  .cover-hero code {{
    background: rgba(56, 189, 248, 0.16);
    color: #E0F2FE;
    border: 1px solid rgba(56, 189, 248, 0.40);
    font-size: 8.4pt;
    padding: 1px 5px;
  }}
  .cover-meta {{
    display: flex;
    gap: 18px;
    margin-top: 11px;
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
    font-size: 14.8pt;
    font-weight: 800;
    color: #0F172A;
    margin-bottom: 7px;
    letter-spacing: -0.2px;
  }}
  h2.sub-title {{
    font-size: 10pt;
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
    font-size: 13.5pt;
    font-weight: 800;
    color: #0F172A;
    line-height: 1.1;
  }}
  .kpi-lbl {{
    font-size: 7.3pt;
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
    line-height: 1.32;
  }}

  /* Core Loop & Step Flow */
  .loop-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
  }}
  .loop-step {{
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 8px 9px;
  }}
  .loop-num {{
    display: inline-block;
    background: #0F172A;
    color: #38BDF8;
    font-size: 7.2pt;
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
    line-height: 1.36;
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
    padding: 8.5px 10.5px;
  }}
  .card.white {{
    background: #FFFFFF;
    border-color: #CBD5E1;
  }}
  .card h3 {{
    font-size: 8.8pt;
    font-weight: 700;
    color: #0F172A;
    margin-bottom: 4px;
  }}
  .card ul {{
    padding-left: 14px;
    font-size: 8pt;
    color: #334155;
  }}
  .card li {{
    margin-bottom: 3px;
  }}
  .callout {{
    background: #EFF6FF;
    border-left: 3.5px solid #0284C7;
    border-radius: 0 6px 6px 0;
    padding: 7.5px 10px;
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
  .callout.dark code {{
    background: rgba(56, 189, 248, 0.16);
    color: #E0F2FE;
    border-color: rgba(56, 189, 248, 0.40);
  }}
  .dense h1.sec-title {{
    font-size: 13.5pt;
    margin-bottom: 4px;
  }}
  .dense h2.sub-title {{
    font-size: 9.2pt;
    margin-top: 4.5px;
    margin-bottom: 3px;
  }}
  .dense table.compact td, .dense table.compact th {{
    padding: 2.5px 5.5px;
    font-size: 7.35pt;
    line-height: 1.32;
  }}
  .dense table {{
    margin-bottom: 4px;
  }}

  /* Tables */
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.95pt;
    margin-bottom: 6px;
  }}
  th {{
    background: #0F172A;
    color: #F8FAFC;
    font-weight: 700;
    text-align: left;
    padding: 4.5px 7px;
    font-size: 7.45pt;
    letter-spacing: 0.25px;
  }}
  th:first-child {{ border-radius: 5px 0 0 0; }}
  th:last-child {{ border-radius: 0 5px 0 0; }}
  td {{
    padding: 4.2px 7px;
    border-bottom: 1px solid #E2E8F0;
    vertical-align: top;
    color: #1E293B;
  }}
  tr:nth-child(even) td {{
    background: #F8FAFC;
  }}
  .compact td, .compact th {{
    padding: 3.4px 6px;
    font-size: 7.6pt;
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

  code {{
    font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
    font-size: 7.45pt;
    background: #F1F5F9;
    color: #0F172A;
    padding: 0.5px 4px;
    border-radius: 3px;
    border: 1px solid #E2E8F0;
  }}

  /* Phase cards */
  .phase-box {{
    border: 1px solid #CBD5E1;
    border-left: 4px solid #0284C7;
    border-radius: 7px;
    padding: 6px 9px;
    margin-bottom: 5px;
    background: #FFFFFF;
  }}
  .phase-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 2px;
  }}
  .phase-head strong {{
    font-size: 8.3pt;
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

<!-- ===================== PAGE 1: COVER, VISI, GAMEPLAY INTI & WATCH HUD ===================== -->
<section class="page cover">
  <div class="cover-hero">
    <div class="cover-badge">Dokumen Perencanaan Game (Game Design Plan) &bull; Roblox Watch Car PvP</div>
    <div class="cover-title"><span>gameRblx</span> &mdash; Watch Car Battle PvP</div>
    <div class="cover-sub">
      Rangkuman konsep &amp; perencanaan mekanik game Roblox pertarungan mobil modifikasi yang dikendalikan melalui
      <strong>Jam Tangan (Watch Car)</strong>: kamera FPP/TPP &amp; Shift-Lock, Watch HUD ringkas, 4 Kelas Elemen
      (<code>Water &rarr; Evolve: Ice</code>), Combine &amp; Evolve, sinergi 4 Part Modular, Slot &amp; Gacha,
      serta arsitektur server <strong>Multi-Place</strong> (Hub Lobby, PvP Arena, &amp; PvE Farming bertingkat level).
    </div>
    <div class="cover-meta">
      <div><strong>Platform:</strong> Roblox (PC &amp; Mobile)</div>
      <div><strong>Genre:</strong> Elemental RC Car Battle &bull; PvP / Ranked / FFA / PvE</div>
      <div><strong>Versi Rencana:</strong> GDD Inti (Tanpa Lampiran Aset)</div>
    </div>
  </div>

  <div class="cover-body">
    <div class="kpi-grid">
      <div class="kpi">
        <div class="kpi-val">13 Elemen</div>
        <div class="kpi-lbl">4 Kelas Rarity</div>
        <div class="kpi-desc">Starter, Advanced, Eclipse, &amp; Cosmic (+ Evolve Water &rarr; Ice)</div>
      </div>
      <div class="kpi gold">
        <div class="kpi-val">4 Slot Part</div>
        <div class="kpi-lbl">5 Tingkat Rarity</div>
        <div class="kpi-desc">Armor, Engine, Tires, Core dengan Sinergi Tag &amp; Efek Combo</div>
      </div>
      <div class="kpi emerald">
        <div class="kpi-val">2 Tipe Spin</div>
        <div class="kpi-lbl">Slot &amp; Gacha</div>
        <div class="kpi-desc">Normal Spin (koin/misi) &amp; Lucky Spin (Lv.10+, misi, Robux, code)</div>
      </div>
      <div class="kpi purple">
        <div class="kpi-val">5 Mode</div>
        <div class="kpi-lbl">Loop Permainan</div>
        <div class="kpi-desc">PvP Casual, Ranked, FFA 4&ndash;8, PvE NPC Aura Jahat &amp; AFK Spot</div>
      </div>
    </div>

    <div>
      <div class="sec-tag">01 &bull; Visi Utama &amp; Core Gameplay Loop</div>
      <div class="card white" style="margin-bottom: 7px;">
        <p style="font-size: 8.3pt; color: #1E293B;">
          <strong>Konsep Dasar:</strong> Pemain berperan sebagai <em>Master</em> yang mengendalikan mobil balap tempur berenergi elemen lewat <strong>Jam Tangan</strong>.
          Setiap mobil mempertahankan <strong>identitas elemen bawaannya</strong> lewat gerakan dodge/skill khas, namun kekuatannya dapat dirakit melalui kombinasi
          <strong>Jam Tangan, 4 Part Mobil, Skill (berlevel), &amp; Skin</strong> agar strategi rakitan dan skill kendali pemain menentukan kemenangan di arena.
        </p>
      </div>
      <div class="loop-grid">
        <div class="loop-step">
          <div class="loop-num">1. GARASI</div>
          <h3>Rakit Build &amp; Slot</h3>
          <p>Pilih Slot Elemen aktif, pasang Jam Tangan, 4 Part Mobil bersinergi, Skill, &amp; Skin.</p>
        </div>
        <div class="loop-step">
          <div class="loop-num">2. ARENA</div>
          <h3>PvP, FFA &amp; PvE</h3>
          <p>Duel di PvP Casual/Ranked, FFA 4&ndash;8 pemain, atau berburu NPC Mobil Aura Jahat.</p>
        </div>
        <div class="loop-step">
          <div class="loop-num">3. PROGRESI</div>
          <h3>Level Skill &amp; Gacha</h3>
          <p>Tingkatkan Level per Skill &amp; Level Akun, manfaatkan AFK Spot, lalu putar Gacha.</p>
        </div>
        <div class="loop-step">
          <div class="loop-num">4. EVOLUSI</div>
          <h3>Fusion &amp; Evolve</h3>
          <p>Gabungkan 2 elemen (Fusion), evolusikan hingga Tier 3 (Water &rarr; Ice), &amp; naik Rank.</p>
        </div>
      </div>
    </div>

    <div>
      <div class="sec-tag">02 &bull; Sistem Kontrol, Kamera &amp; Watch HUD Ringkas</div>
      <div class="grid-2">
        <div class="card white">
          <h3>Kamera &amp; Targeting (Gaya Roblox PvP)</h3>
          <ul>
            <li><strong>Switch FPP / TPP (Tombol <code>V</code> / UI):</strong>
              <br>&bull; <em>TPP (Default):</em> Kamera belakang mobil dengan <em>spring damping</em> halus untuk kontrol arena luas.
              <br>&bull; <em>FPP:</em> Sudut pandang kap depan/kokpit untuk duel &amp; balap imersif.</li>
            <li><strong>Shift-Lock Target (Tombol <code>Shift</code>):</strong>
              <br>&bull; Mengunci lawan/NPC terdekat dengan reticle 3D.
              <br>&bull; <code>W/S</code> mengatur maju-mundur terhadap target, <code>A/D</code> untuk <em>orbit/drift</em> menyamping, dan skill proyektil otomatis terarah akurat ke target terkunci.</li>
          </ul>
        </div>
        <div class="card white">
          <h3>Skema Watch HUD Pojok Kiri Atas (Clean)</h3>
          <div style="display:flex; gap:6px; align-items:center;">
            <div style="width: 56%; flex-shrink:0;">{WATCH_HUD_SVG}</div>
            <div style="font-size:7.4pt; color:#334155; line-height:1.38;">
              &bull; Ukuran ringkas setara minimap (<code>110&ndash;130px</code> PC / <code>92&ndash;104px</code> Mobile), tidak menutupi layar.<br>
              &bull; <strong>Skill CD &amp; Ultimate</strong> dipisah ke <strong>Hotbar bawah</strong>.<br>
              &bull; <strong>Damage/Efek</strong> tampil sebagai <em>floating text</em> di atas target.<br>
              &bull; Ikon peringatan hanya muncul saat part <code>&lt;70%</code>.
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="callout dark" style="margin-top: auto;">
      <strong>3 Pilar Keseimbangan Desain:</strong> (1) <em>Skill &amp; sinergi part bisa mengalahkan lawan 1 tier lebih tinggi yang asal pasang</em>, tetapi logika kelas rarity tinggi tetap terjaga;
      (2) <em>Elemen bawaan mobil selalu terasa</em> lewat mekanik dodge/gerak khas;
      (3) <em>Sistem Slot &amp; Gacha ramah F2P</em> serta patuh pada kebijakan transparansi &amp; <code>PolicyService</code> Roblox.
    </div>
  </div>
</section>

<!-- ===================== PAGE 2: KERUSAKAN 4 BAGIAN & 4 KELAS + RARITY MOBIL ===================== -->
<section class="page dense">
  <div class="page-header">
    <span class="brand">gameRblx &bull; Watch Car PvP</span>
    <span>Bagian 2 &mdash; Kerusakan Mobil &amp; 4 Kelas Rarity Elemen</span>
  </div>

  <div class="sec-tag">03 &bull; Simulasi Kerusakan Kendaraan Saat Pertempuran</div>
  <h1 class="sec-title">Sistem Kerusakan 4 Bagian Mobil &amp; Dampaknya ke Gameplay</h1>
  <table class="compact" style="margin-bottom: 8px;">
    <thead>
      <tr>
        <th style="width:13%;">Bagian</th>
        <th style="width:28%;">Kondisi Kuning (30&ndash;69%)</th>
        <th style="width:29%;">Kondisi Merah (&lt;30%)</th>
        <th style="width:30%;">Efek Visual &amp; Indikator Watch HUD</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Armor</strong></td>
        <td>Damage masuk bertambah <strong>+20%</strong></td>
        <td>Damage masuk bertambah <strong>+40%</strong></td>
        <td>Percikan benturan logam; depan siluet Watch HUD menguning/merah</td>
      </tr>
      <tr>
        <td><strong>Engine</strong></td>
        <td>Top speed turun <strong>&minus;15%</strong></td>
        <td>Top speed turun <strong>&minus;30%</strong></td>
        <td>Asap keluar dari kap/knalpot; blok mesin di Watch HUD berubah warna</td>
      </tr>
      <tr>
        <td><strong>Tires</strong></td>
        <td>Traksi berkurang (lebih licin)</td>
        <td>Sangat licin &amp; mudah tergelincir</td>
        <td>Percikan gesekan ban saat belok; ikon roda di dial menyala merah</td>
      </tr>
      <tr>
        <td><strong>Core</strong></td>
        <td>Pemulihan CD skill melambat <strong>&minus;20%</strong></td>
        <td>Pemulihan CD skill melambat <strong>&minus;35%</strong></td>
        <td>Aura elemen mobil berkedip tidak stabil; inti tengah HUD berkedip</td>
      </tr>
    </tbody>
  </table>

  <div class="sec-tag" style="margin-top:4px;">04 &bull; Elemen Mobil &amp; Klasifikasi Kelas / Rarity</div>
  <h1 class="sec-title">Pembagian 4 Kelas Elemen (13 Elemen Dasar + Evolusi <code>Water &rarr; Ice</code>)</h1>
  <p style="font-size:8pt; color:#334155; margin-bottom:5px;">
    Setiap mobil memiliki <strong>1 Elemen Bawaan</strong> pada slot aktifnya yang tetap dipertahankan saat berganti part.
    <strong>Es (<code>Ice</code>)</strong> diposisikan sebagai <strong>bentuk Evolusi dari Air (<code>Water</code>)</strong>, sehingga terdapat
    <strong>13 Elemen Unik</strong> yang diurutkan ke dalam <strong>4 Kelas Rarity Mobil</strong>:
  </p>

  <h2 class="sub-title" style="margin-top:3px;"><span class="pill p-starter">KELAS 1 &bull; STARTER</span> Rarity: Common / Uncommon &mdash; 4 Elemen (Pilih 1 Gratis di Awal)</h2>
  <table class="compact">
    <thead>
      <tr>
        <th style="width:15%;">Elemen</th>
        <th style="width:17%;">Mekanik Dodge Khas</th>
        <th style="width:39%;">Efek Pertarungan &amp; Gaya Main</th>
        <th style="width:29%;">Jalur Evolusi (Tier 2 &rarr; Tier 3)</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Api (Fire)</strong></td>
        <td><em>Oil Spill &amp; Ignite</em></td>
        <td>Dodge menumpahkan minyak; Boost/Skill membakarnya menjadi zona api DoT.</td>
        <td><code>Fire &rarr; Blaze/Blue Flame &rarr; Inferno</code></td>
      </tr>
      <tr>
        <td><strong>Air (Water)</strong></td>
        <td><em>Hydro Surge</em></td>
        <td>Selancar gelombang cepat, dorong lawan, &amp; beri status <em>Wet</em>.</td>
        <td><strong><code>Water &rarr; Ice (Ice Slide) &rarr; Absolute Zero</code></strong></td>
      </tr>
      <tr>
        <td><strong>Angin (Wind)</strong></td>
        <td><em>Aero Glide</em></td>
        <td>Terbang sementara melewati jebakan darat &amp; tabrakan bawah (<em>capped altitude</em>).</td>
        <td><code>Wind &rarr; Cyclone &rarr; Skybreaker</code></td>
      </tr>
      <tr>
        <td><strong>Batu (Rock)</strong></td>
        <td><em>Submerge</em></td>
        <td>Menyelam bawah tanah (kebal serangan darat, anti-<em>void</em>), muncul meledak (<em>Knockup</em>).</td>
        <td><code>Rock &rarr; Obsidian/Crystal &rarr; Tectonic</code></td>
      </tr>
    </tbody>
  </table>

  <h2 class="sub-title"><span class="pill p-adv">KELAS 2 &bull; ADVANCED</span> Rarity: Rare &mdash; 4 Elemen Taktis</h2>
  <table class="compact">
    <thead>
      <tr>
        <th style="width:18%;">Elemen</th>
        <th style="width:20%;">Mekanik Dodge Khas</th>
        <th style="width:62%;">Efek Pertarungan &amp; Gaya Main</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Petir (Lightning)</strong></td>
        <td><em>Volt Surge</em></td>
        <td>Dash zig-zag berkecepatan tinggi di permukaan + <em>Chain Shock</em> pengganggu cooldown lawan.</td>
      </tr>
      <tr>
        <td><strong>Metal (Metal)</strong></td>
        <td><em>Iron Guard</em></td>
        <td>Mode baja berat: tahan knockback + bonus damage tabrakan (<em>ramming</em>) keras.</td>
      </tr>
      <tr>
        <td><strong>Daun (Leaf)</strong></td>
        <td><em>Thorn Dash</em></td>
        <td>Menebar akar berduri (<em>Root / Slow</em>) sambil memulihkan tipis HP / kondisi part mobil.</td>
      </tr>
      <tr>
        <td><strong>Racun (Toxic)</strong></td>
        <td><em>Venom Trail</em></td>
        <td>Meninggalkan jejak kabut/cairan korosif yang mengikis HP (DoT) &amp; ketahanan <em>Armor</em> lawan.</td>
      </tr>
    </tbody>
  </table>

  <h2 class="sub-title"><span class="pill p-eclipse">KELAS 3 &bull; ECLIPSE</span> Rarity: Epic &mdash; 2 Elemen Kontras</h2>
  <table class="compact">
    <thead>
      <tr>
        <th style="width:18%;">Elemen</th>
        <th style="width:20%;">Mekanik Dodge Khas</th>
        <th style="width:62%;">Efek Pertarungan &amp; Gaya Main</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Bayangan (Shadow)</strong></td>
        <td><em>Phase Cloak</em></td>
        <td>Semi-transparan singkat (hitam obsidian + aksen abu menyala) + <em>Curse</em> pengganggu <em>Shift-Lock</em> lawan.</td>
      </tr>
      <tr>
        <td><strong>Cahaya (Light)</strong></td>
        <td><em>Prism Dash</em></td>
        <td><em>Light-Speed Dash</em> lurus super cepat berjejak cahaya + efek <em>Flash</em> (silau singkat).</td>
      </tr>
    </tbody>
  </table>

  <h2 class="sub-title"><span class="pill p-cosmic">KELAS 4 &bull; COSMIC / APEX</span> Rarity: Legendary / Mythic &mdash; 3 Elemen Ruang-Waktu</h2>
  <table class="compact">
    <thead>
      <tr>
        <th style="width:18%;">Elemen</th>
        <th style="width:20%;">Mekanik Dodge Khas</th>
        <th style="width:62%;">Efek Pertarungan &amp; Gaya Main</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Gravitasi (Gravity)</strong></td>
        <td><em>Zero-G / Gravity Well</em></td>
        <td>Mengubah bobot mobil, menarik/mengangkat lawan ke udara, serta membelokkan proyektil musuh.</td>
      </tr>
      <tr>
        <td><strong>Waktu (Chrono)</strong></td>
        <td><em>Time Rewind</em></td>
        <td>Kembali ke posisi (&amp; sebagian HP) 1,5&ndash;2 detik lalu; zona <em>Time Slow</em> memperlambat gerak &amp; CD lawan.</td>
      </tr>
      <tr>
        <td><strong>Dimensi (Void)</strong></td>
        <td><em>Warp Teleport</em> &amp; Portal</td>
        <td><strong>Eksklusif Teleport sejati:</strong> berpindah instan ke arah gerak/samping target <em>Shift-Lock</em> + pasang 2 portal &amp; <em>Dimensional Tear</em>.</td>
      </tr>
    </tbody>
  </table>

  <div class="callout amber" style="margin-top: 3px;">
    <strong>Aturan Balance Teleport (<code>Void</code> &amp; <code>Chrono</code>):</strong> Wajib divalidasi server (<code>maxRange</code> + <em>raycast</em> dinding agar tidak tembus arena)
    serta memunculkan <strong><em>telegraph</em> visual 0,25&ndash;0,35 detik</strong> di titik tujuan agar lawan tetap memiliki ruang reaksi adil di PvP/Ranked.
  </div>

  <div class="page-footer">
    <span>gameRblx &mdash; Rangkuman Perencanaan Game (GDD Inti)</span>
    <span class="page-num">Halaman 2 / 7</span>
  </div>
</section>

<!-- ===================== PAGE 3: COMBINE (FUSION & REACTION) & EVOLVE 3 TIER ===================== -->
<section class="page">
  <div class="page-header">
    <span class="brand">gameRblx &bull; Watch Car PvP</span>
    <span>Bagian 3 &mdash; Sistem Combine Elemen &amp; Evolusi 3 Tier</span>
  </div>

  <div class="sec-tag">05 &bull; Kedalaman Mekanik Elemental</div>
  <h1 class="sec-title">Dual Combine System (Fusion &amp; Reaction) dan Evolusi 3 Tier</h1>
  <p style="font-size:8.1pt; color:#334155; margin-bottom:6px;">
    Agar pertarungan tidak monoton, elemen dapat dikombinasikan melalui <strong>2 mekanisme sekaligus</strong>:
    <em>Fusion</em> (persiapan build di Garasi/Jam Tangan) dan <em>Reaction</em> (interaksi langsung secara <em>real-time</em> di arena).
  </p>

  <h2 class="sub-title" style="margin-top:3px;"><span class="dot" style="background:#7C3AED;"></span>A. Fusion di Garasi / Jam Tangan (13 Elemen Hybrid)</h2>
  <p style="font-size:7.9pt; color:#475569; margin-bottom:5px;">
    Menggabungkan <strong>Elemen Bawaan Mobil + Element Core ke-2</strong> (termasuk <code>Ice</code> hasil evolusi <code>Water</code>) di Jam Tangan untuk membuka gaya main Hybrid baru:
  </p>

  <div class="grid-2" style="gap: 8px;">
    <table class="compact">
      <thead>
        <tr><th style="width:40%;">Kombinasi Elemen</th><th>Elemen Hybrid &amp; Dampak Gameplay</th></tr>
      </thead>
      <tbody>
        <tr><td><code>Fire + Rock</code></td><td><strong>Magma</strong> &mdash; menyelam bawah tanah + meninggalkan kolam lava cair</td></tr>
        <tr><td><code>Ice + Wind</code></td><td><strong>Blizzard</strong> &mdash; terbang sambil menyebar badai es licin</td></tr>
        <tr><td><code>Fire + Wind</code></td><td><strong>Plasma / Solar</strong> &mdash; boost super cepat berapi + tembakan energi panas</td></tr>
        <tr><td><code>Lightning + Metal</code></td><td><strong>Electromagnet</strong> &mdash; tarikan magnet kuat + setrum area</td></tr>
        <tr><td><code>Water + Rock</code></td><td><strong>Quicksand</strong> &mdash; zona lumpur pengunci gerak &amp; menghambat drift</td></tr>
        <tr><td><code>Ice + Lightning</code></td><td><strong>Superconductor</strong> &mdash; drift sangat cepat + efek <em>Stun</em> singkat</td></tr>
        <tr><td><code>Toxic + Wind</code></td><td><strong>Venom Mist</strong> &mdash; awan racun luas yang bergerak menyapu arena</td></tr>
      </tbody>
    </table>
    <table class="compact">
      <thead>
        <tr><th style="width:40%;">Kombinasi Elemen</th><th>Elemen Hybrid &amp; Dampak Gameplay</th></tr>
      </thead>
      <tbody>
        <tr><td><code>Toxic + Leaf</code></td><td><strong>Blightthorn</strong> &mdash; akar berduri beracun (DoT + <em>Root</em>)</td></tr>
        <tr><td><code>Fire + Shadow</code></td><td><strong>Darkflame</strong> &mdash; api gelap yang menghambat pemulihan <em>Core</em>/CD</td></tr>
        <tr><td><code>Gravity + Void</code></td><td><strong>Event Horizon</strong> &mdash; tarikan vakum gravitasi + ledakan dimensi</td></tr>
        <tr><td><code>Void + Light</code></td><td><strong>Flash Warp</strong> &mdash; teleport instan + ledakan cahaya menyilaukan</td></tr>
        <tr><td><code>Void + Chrono</code></td><td><strong>Paradox / Spacetime</strong> &mdash; jangkar bayangan &amp; <em>swap/teleport</em> posisi</td></tr>
        <tr><td><code>Chrono + Light</code></td><td><strong>Chrono Nova</strong> &mdash; <em>light-speed dash</em> + <em>Time Freeze</em> singkat</td></tr>
        <tr style="background:#EFF6FF;"><td colspan="2" style="color:#1E40AF; font-size:7.35pt;"><em>*Catatan:</em> <code>Ice</code> dibuka lewat Evolusi Tier 2 dari elemen Starter <code>Water</code>.</td></tr>
      </tbody>
    </table>
  </div>

  <h2 class="sub-title"><span class="dot" style="background:#0EA5E9;"></span>B. Elemental Reaction Live di Arena (Interaksi Real-Time)</h2>
  <p style="font-size:7.9pt; color:#475569; margin-bottom:5px;">
    Terpicu otomatis saat 2 efek/zona elemen bertemu di arena &mdash; membuka peluang kombo tim di 2v2 maupun reaksi berantai di FFA 4&ndash;8:
  </p>
  <table class="compact">
    <thead>
      <tr>
        <th style="width:25%;">Pertemuan 2 Elemen</th>
        <th style="width:20%;">Nama Reaksi</th>
        <th style="width:55%;">Efek Langsung di Medan Pertarungan</th>
      </tr>
    </thead>
    <tbody>
      <tr><td><code>Water (Wet) + Lightning</code></td><td><strong>Electro-Shock</strong></td><td>Sambaran listrik menyebar di area basah &amp; memicu <em>Stun</em> singkat.</td></tr>
      <tr><td><code>Water (Wet) + Ice</code></td><td><strong>Deep Freeze</strong></td><td>Membekukan mobil lawan lebih lama dibanding efek es biasa.</td></tr>
      <tr><td><code>Fire + Wind</code></td><td><strong>Firestorm</strong></td><td>Memperluas ukuran zona api &amp; mendorong kobaran ke arah lawan.</td></tr>
      <tr><td><code>Fire + Water</code></td><td><strong>Steam Cloud</strong></td><td>Menciptakan kabut uap tebal yang memutus jarak pandang &amp; <em>Shift-Lock</em>.</td></tr>
      <tr><td><code>Fire + Toxic</code></td><td><strong>Toxic Blast</strong></td><td>Memicu ledakan gas beracun instan dengan burst damage area.</td></tr>
      <tr><td><code>Leaf + Water</code></td><td><strong>Overgrowth</strong></td><td>Memperbesar jebakan akar berduri &amp; memperpanjang durasi <em>Root</em>.</td></tr>
    </tbody>
  </table>

  <h2 class="sub-title"><span class="dot" style="background:#F59E0B;"></span>C. Sistem Evolusi Elemen (3 Tier Progresi)</h2>
  <div class="loop-grid" style="grid-template-columns: repeat(3, 1fr); margin-bottom: 7px;">
    <div class="loop-step" style="border-top: 3px solid #64748B;">
      <div class="loop-num">TIER 1 &bull; BASE</div>
      <h3>Bentuk Dasar (Stage-1)</h3>
      <p>13 elemen awal dengan desain bersih/ramping, dodge bawaan, dan skill level pemula agar ruang update tahap lanjut tetap luas.</p>
    </div>
    <div class="loop-step" style="border-top: 3px solid #0284C7;">
      <div class="loop-num">TIER 2 &bull; ASCENDED</div>
      <h3>Bentuk Evolusi Pertama</h3>
      <p>Peningkatan mekanik &amp; tampilan &mdash; termasuk evolusi ikonik <strong><code>Water &rarr; Ice</code></strong> yang mengubah dodge menjadi <em>Ice Slide</em> licin.</p>
    </div>
    <div class="loop-step" style="border-top: 3px solid #D97706;">
      <div class="loop-num">TIER 3 &bull; AWAKENED</div>
      <h3>Bentuk Puncak</h3>
      <p>Evolusi tertinggi (<em>Inferno, Absolute Zero, Skybreaker, Tectonic</em>, dll.) dengan efek visual puncak &amp; variasi Ultimate.</p>
    </div>
  </div>

  <div class="grid-2">
    <div class="card">
      <h3>Syarat Membuka Evolusi</h3>
      <ul>
        <li><strong>Level Skill Elemen:</strong> Mencapai syarat level tertentu lewat EXP skill hasil mengalahkan <strong>NPC Mobil Aura Jahat</strong> di PvE Farming World.</li>
        <li><strong>Evolution Core / Essence:</strong> Didapat dari drop <strong>Boss NPC PvE</strong>, hadiah <strong>Ranked</strong>, atau drop langka <strong>AFK Spot</strong>.</li>
      </ul>
    </div>
    <div class="card" style="background:#FFFBEB; border-color:#FDE68A;">
      <h3>Aturan Balance Evolusi di PvP</h3>
      <ul>
        <li>Bonus stat dari <em>Evolve</em> diberi batas atas (<strong><em>capped</em></strong>) agar tidak merusak kesetimbangan PvP/Ranked.</li>
        <li>Tujuannya agar <strong>Elemen Starter yang sudah Evolve</strong> tetap mampu bersaing sehat melawan Kelas 2&ndash;4 melalui sinergi part &amp; skill pemain.</li>
      </ul>
    </div>
  </div>

  <div class="page-footer">
    <span>gameRblx &mdash; Rangkuman Perencanaan Game (GDD Inti)</span>
    <span class="page-num">Halaman 3 / 7</span>
  </div>
</section>

<!-- ===================== PAGE 4: RARITY, MEKANISME PART MODULAR & PENYESUAIAN GAMEPLAY ===================== -->
<section class="page">
  <div class="page-header">
    <span class="brand">gameRblx &bull; Watch Car PvP</span>
    <span>Bagian 4 &mdash; Rarity, Mekanisme Part Modular &amp; Penyesuaian Gameplay</span>
  </div>

  <div class="sec-tag">06 &bull; Modifikasi Kendaraan &amp; Formula Sinergi</div>
  <h1 class="sec-title">Mekanisme 4 Part Mobil, Rarity &amp; Penyesuaiannya Terhadap Gameplay</h1>

  <h2 class="sub-title" style="margin-top:2px;"><span class="dot" style="background:#0EA5E9;"></span>A. Klasifikasi Rarity &amp; Peran 4 Slot Part Modular</h2>
  <p style="font-size:8pt; color:#334155; margin-bottom:5px;">
    Klasifikasi rarity berlaku seragam untuk <strong>Jam Tangan</strong>, <strong>4 Slot Part Mobil</strong>, <strong>Skill</strong>, dan <strong>Skin</strong>:
    <span class="pill p-common">Common (12)</span>
    <span class="pill p-uncommon">Uncommon (16)</span>
    <span class="pill p-rare">Rare (22)</span>
    <span class="pill p-epic">Epic (30)</span>
    <span class="pill p-legend">Legendary (44)</span>
  </p>

  <table class="compact" style="margin-bottom: 7px;">
    <thead>
      <tr>
        <th style="width:13%;">Slot Part</th>
        <th style="width:31%;">Pengaruh Langsung ke Gameplay</th>
        <th style="width:30%;">Contoh Gaya Build &amp; Tag Sinergi</th>
        <th style="width:26%;">Contoh Eskalasi Rarity</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>1. Armor</strong><br><em>(Depan/Bodi)</em></td>
        <td>Menentukan ketahanan HP, reduksi damage masuk, kekuatan tabrakan (<em>ramming</em>), &amp; proteksi depan.</td>
        <td><code>Heavy</code> (tabrak keras), <code>Drift</code> (aero stabil), <code>Burst</code> (perisai energi)</td>
        <td>Bumper Baja &rarr; Ram Tanduk &rarr; Splitter Aero &rarr; Tameng Duri &rarr; Prisma Aegis</td>
      </tr>
      <tr>
        <td><strong>2. Engine</strong><br><em>(Mesin)</em></td>
        <td>Mengatur <em>top speed</em>, akselerasi, daya dorong Boost, &amp; momentum keluar tikungan.</td>
        <td><code>Drift</code> (turbo responsif), <code>Heavy</code> (torsi V8), <code>Burst</code> (turbin/plasma)</td>
        <td>Inline Dasar &rarr; Turbo Drift &rarr; Supercharger V8 &rarr; Turbin Ganda &rarr; Singularitas</td>
      </tr>
      <tr>
        <td><strong>3. Tires</strong><br><em>(Roda)</em></td>
        <td>Mengatur traksi (<em>grip</em>), sudut <em>drift</em>, ketahanan terhadap medan licin (es/lumpur), &amp; kelincahan belok.</td>
        <td><code>Drift</code> (slick licin/isi gauge), <code>Heavy</code> (cakar anti-selip), <code>Burst</code> (hover)</td>
        <td>Ban Jalanan &rarr; Ban Drift &rarr; Ban Offroad Cakar &rarr; Roda Aero-Hydro &rarr; Pod Mag-Lev</td>
      </tr>
      <tr>
        <td><strong>4. Core</strong><br><em>(Reaktor)</em></td>
        <td>Mengatur kecepatan isi ulang Boost, reduksi cooldown skill, &amp; penguatan output elemen/Ultimate.</td>
        <td><code>Burst</code> (output tinggi), <code>Drift</code> (tekan CD cepat), + tag elemen terkait</td>
        <td>Sel Standar &rarr; Kumparan Termal &rarr; Kapasitor Krio &rarr; Overdrive Petir &rarr; Chrono-Rift</td>
      </tr>
    </tbody>
  </table>

  <h2 class="sub-title"><span class="dot" style="background:#10B981;"></span>B. Penyesuaian Part Terhadap Elemen Bawaan &amp; Visual Mobil</h2>
  <div class="grid-2" style="margin-bottom: 7px;">
    <div class="card">
      <h3>Penyesuaian Gameplay (Sinergi Tag + Elemen)</h3>
      <ul>
        <li><strong>Elemen Bawaan Tetap Dominan:</strong> Mengganti part <em>tidak menghapus</em> karakter elemen mobil (es tetap licin, api membakar minyak, angin terbang sementara, batu masuk tanah).</li>
        <li><strong>Full Synergy (<code>&times;1.30</code>) &amp; 4 Efek Combo Konkret:</strong>
          <br>&bull; <code>DriftFlow</code> (<code>&ge;3 Drift</code>): drift stabil + isi Ultimate <strong>+18%</strong>.
          <br>&bull; <code>HeavyJuggernaut</code> (<code>&ge;3 Heavy</code>): knockback ramming <strong>+20%</strong>.
          <br>&bull; <code>BurstOverdrive</code> (<code>&ge;3 Burst</code>): regen Boost <strong>+15%</strong> + bonus burst.
          <br>&bull; <code>ElementalResonance</code> (<code>&ge;2</code> tag elemen sama): durasi zona <strong>+20%</strong>.</li>
        <li><strong>Neutral (<code>&times;1.00</code>) vs Conflict (<code>&times;0.85</code>):</strong> Tag bertabrakan kena penalti <strong>&minus;15%</strong> tanpa efek combo.</li>
      </ul>
    </div>
    <div class="card">
      <h3>Penyesuaian Visual, Rarity Watch &amp; Skill</h3>
      <ul>
        <li><strong>Visual Modular (<em>Adaptive Element Tint</em>):</strong> Bentuk fisik berubah mengikuti part yang dipasang (Common &rarr; Legendary), namun warna energi/neon otomatis menyatu dengan elemen bawaan mobil (bisa di-override lewat Skin).</li>
        <li><strong>Rarity Jam Tangan (<em>Watch</em>):</strong> Mengubah desain/warna bezel HUD + bonus utilitas ringan (<em>capped</em>): <code>Uncommon</code> (+5% MaxBoost) &rarr; <code>Epic</code> (+10% MaxBoost, +8% UltCharge, buka Fusion) &rarr; <code>Legendary</code> (+12% MaxBoost, +10% UltCharge, Summon lebih cepat).</li>
        <li><strong>Rarity Skill vs Level Skill:</strong> Rarity membedakan variasi efek taktis; <strong>Level Skill</strong> (dari PvE NPC) menaikkan <em>scaling</em> terukur (<em>capped</em> di Ranked).</li>
      </ul>
    </div>
  </div>

  <h2 class="sub-title"><span class="dot" style="background:#D97706;"></span>C. Formula Keseimbangan: Base Power Floor + Capped Synergy</h2>
  <p style="font-size:7.9pt; color:#334155; margin-bottom:5px;">
    Rumus <code>Effective Power = (Total Base Power 4 Part) &times; Synergy Multiplier</code> menjaga <strong>dua aturan emas sekaligus</strong>:
    kombinasi sinergi cerdas bisa mengalahkan 1 tier di atasnya, namun tidak mungkin melanggar logika rarity secara tidak wajar:
  </p>

  <div class="grid-2">
    <div class="card white" style="border-top: 3px solid #10B981;">
      <h3>Uji Kasus 1: Sinergi &amp; Skill Menang atas Build Asal Pasang</h3>
      <div class="bar-wrap">
        <div class="bar-label"><span>[Epic, Rare, Common, Common] &bull; Full Synergy (&times;1.30)</span><span>98.8 + Combo</span></div>
        <div class="bar-track"><div class="bar-fill" style="width:82%; background:#10B981;"></div></div>
      </div>
      <div class="bar-wrap">
        <div class="bar-label"><span>[Epic, Epic, Epic, Epic] &bull; Conflict / Asal Pasang (&times;0.85)</span><span>102.0</span></div>
        <div class="bar-track"><div class="bar-fill" style="width:85%; background:#94A3B8;"></div></div>
      </div>
      <p style="font-size:7.45pt; color:#334155; margin-top:4px;">
        <strong>Hasil:</strong> Total base <code>30+22+12+12 = 76</code> dikali <code>1.30</code> menjadi <strong>98.8 + Efek Combo</strong> vs <code>120 &times; 0.85 = 102.0</code>.
        Selisih hanya ~3%, sehingga build bersinergi <strong>sangat bisa menang lewat efek combo &amp; skill pemain</strong>.
      </p>
    </div>

    <div class="card white" style="border-top: 3px solid #D97706;">
      <h3>Uji Kasus 2: Batas Wajar Rarity Tinggi Tetap Terjaga</h3>
      <div class="bar-wrap">
        <div class="bar-label"><span>[Legendary, Epic, Epic, Rare] &bull; Conflict (&times;0.85)</span><span>107.1</span></div>
        <div class="bar-track"><div class="bar-fill" style="width:90%; background:#F59E0B;"></div></div>
      </div>
      <div class="bar-wrap">
        <div class="bar-label"><span>[Rare, Uncommon, Common, Common] &bull; Full Synergy (&times;1.30)</span><span>80.6</span></div>
        <div class="bar-track"><div class="bar-fill" style="width:67%; background:#64748B;"></div></div>
      </div>
      <p style="font-size:7.45pt; color:#334155; margin-top:4px;">
        <strong>Hasil:</strong> Base <code>44+30+30+22 = 126 &times; 0.85 = 107.1</code> vs <code>62 &times; 1.30 = 80.6</code>.
        Build Legendary+Epic tetap unggul <strong>+33%</strong> sehingga tidak terjadi ketimpangan tidak logis.
      </p>
    </div>
  </div>

  <div class="page-footer">
    <span>gameRblx &mdash; Rangkuman Perencanaan Game (GDD Inti)</span>
    <span class="page-num">Halaman 4 / 7</span>
  </div>
</section>

<!-- ===================== PAGE 5: SISTEM SLOT, GACHA (NORMAL & LUCKY SPIN) & REDEEM CODE ===================== -->
<section class="page">
  <div class="page-header">
    <span class="brand">gameRblx &bull; Watch Car PvP</span>
    <span>Bagian 5 &mdash; Sistem Slot Elemen, Gacha &amp; Redeem Code</span>
  </div>

  <div class="sec-tag">07 &bull; Ekonomi &amp; Koleksi Elemen</div>
  <h1 class="sec-title">Sistem Slot Elemen, Gacha (Normal vs Lucky Spin) &amp; Redeem Code</h1>

  <h2 class="sub-title" style="margin-top:3px;"><span class="dot" style="background:#0EA5E9;"></span>A. Mekanisme Slot Penyimpanan Elemen</h2>
  <p style="font-size:8pt; color:#334155; margin-bottom:6px;">
    Pemain tidak langsung memiliki seluruh elemen, melainkan menyimpan elemen aktif di dalam <strong>Slot</strong> yang bisa ditukar atau diganti lewat Gacha di <strong>Hub Lobby</strong>:
  </p>
  <div class="loop-grid" style="grid-template-columns: repeat(3, 1fr); margin-bottom: 9px;">
    <div class="loop-step" style="border-top: 3.5px solid #10B981;">
      <div class="loop-num">SLOT 1 &bull; GRATIS AWAL</div>
      <h3>Pilih 1 dari 4 Starter</h3>
      <p>Saat pertama kali masuk game, pemain bebas memilih 1 elemen Starter (<strong>Fire, Water, Wind, atau Rock</strong>). Isi slot bisa diganti elemen baru kapan saja lewat Gacha.</p>
    </div>
    <div class="loop-step" style="border-top: 3.5px solid #0284C7;">
      <div class="loop-num">SLOT 2 &bull; GRATIS PROGRESI</div>
      <h3>Buka via Level &amp; Misi</h3>
      <p>Terbuka gratis saat mencapai target Level Akun / Misi Progresi. Memberi jalur <em>free-to-play</em> (F2P) untuk menyimpan 2 elemen sekaligus (ganti taktik atau bahan Fusion).</p>
    </div>
    <div class="loop-step" style="border-top: 3.5px solid #D97706;">
      <div class="loop-num">SLOT 3, 4+ &bull; ROBUX</div>
      <h3>Gamepass Ekspansi Slot</h3>
      <p>Slot tambahan dibeli memakai <strong>Robux</strong> (<em>Gamepass</em>) bagi pemain yang ingin mengoleksi banyak elemen langka tanpa menimpa elemen lama.</p>
    </div>
  </div>

  <h2 class="sub-title"><span class="dot" style="background:#F59E0B;"></span>B. Perbandingan Gacha: Normal Spin vs Lucky Spin</h2>
  <table>
    <thead>
      <tr>
        <th style="width:15%;">Jenis Gacha</th>
        <th style="width:31%;">Cara Mendapatkan</th>
        <th style="width:30%;">Rincian Peluang (Drop Rate)</th>
        <th style="width:24%;">Pity System (Garansi)</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Normal Spin</strong><br><em>(Gacha Reguler)</em></td>
        <td>
          &bull; Beli memakai <strong>Koin Game</strong> (hasil misi, PvE NPC Aura Jahat, match PvP/FFA).<br>
          &bull; Hadiah <strong>Token Spin</strong> langsung dari Misi Harian / Mingguan.
        </td>
        <td>
          <span class="pill p-starter">Starter</span> <strong>68,0%</strong><br>
          <span class="pill p-adv">Advanced</span> <strong>24,0%</strong><br>
          <span class="pill p-eclipse">Eclipse</span> <strong>6,5%</strong><br>
          <span class="pill p-cosmic">Cosmic</span> <strong>1,5%</strong>
        </td>
        <td>
          &bull; Minimal <strong>Kelas 2 (Advanced)</strong> tiap <strong>10 spin</strong>.<br>
          &bull; Minimal <strong>Kelas 3+ (Eclipse/Cosmic)</strong> tiap <strong>50 spin</strong>.
        </td>
      </tr>
      <tr>
        <td><strong>Lucky Spin</strong><br><em>(Boosted Odds)</em></td>
        <td>
          1. Naik <strong>Level kelipatan 10</strong> (Lv.10, 20, 30, dst.).<br>
          2. <strong>Misi Khusus</strong> &amp; Boss Achievement.<br>
          3. Beli via <strong>Robux</strong> (<em>Developer Product</em>).<br>
          4. Klaim <strong>Redeem Code</strong> event/promo.
        </td>
        <td>
          <span class="pill p-adv">Advanced</span> <strong>50,0%</strong><br>
          <span class="pill p-eclipse">Eclipse</span> <strong>35,0%</strong><br>
          <span class="pill p-cosmic">Cosmic</span> <strong>15,0%</strong><br>
          <em>(0% Starter &mdash; fokus kelas tinggi!)</em>
        </td>
        <td>
          &bull; Minimal <strong>Kelas 3 (Eclipse)</strong> tiap <strong>5 Lucky Spin</strong>.<br>
          &bull; Garansi <strong>Kelas 4 (Cosmic)</strong> tiap <strong>20 Lucky Spin</strong>.
        </td>
      </tr>
    </tbody>
  </table>

  <h2 class="sub-title"><span class="dot" style="background:#8B5CF6;"></span>C. Alur Mekanisme Roll, Redeem Code &amp; Kepatuhan Kebijakan Roblox</h2>
  <div class="grid-2" style="margin-bottom: 8px;">
    <div class="card">
      <h3>Alur Keamanan Roll Gacha &amp; Redeem Code</h3>
      <ul>
        <li><strong>Anti-Hilang Elemen:</strong> Sebelum melakukan <em>roll</em> pada slot yang sudah terisi elemen langka, sistem menampilkan konfirmasi <em>Keep / Replace</em> atau peringatan <em>lock</em> elemen Epic/Cosmic agar tidak terhapus tak sengaja.</li>
        <li><strong>Server-Authoritative Roll:</strong> Perhitungan RNG &amp; hitungan <em>Pity Counter</em> diproses 100% di server agar tidak bisa dimanipulasi <em>exploit</em> client.</li>
        <li><strong>Sistem Redeem Code:</strong> Kode event/milestone (berhadiah Lucky Spin, Koin, atau Skin terbatas) dicek kadaluwarsanya di server dan dicatat permanen per akun di <code>DataStore</code> agar tidak bisa diklaim berulang kali.</li>
      </ul>
    </div>
    <div class="card" style="background:#EFF6FF; border-color:#BFDBFE;">
      <h3>Kepatuhan Aturan <em>Paid Random Items</em> Roblox</h3>
      <ul>
        <li><strong>Transparansi Peluang Wajib:</strong> Persentase pasti setiap kelas pada Normal Spin &amp; Lucky Spin (termasuk counter Pity) ditampilkan terbuka langsung di menu Gacha.</li>
        <li><strong>Pengecekan Wilayah (<code>PolicyService</code>):</strong> Server otomatis mengecek <code>ArePaidRandomItemsRestricted</code> untuk setiap pemain.</li>
        <li><strong>Tetap Ramah Semua Wilayah:</strong> Jika pemain berada di negara yang membatasi gacha berbayar, tombol beli Lucky Spin via Robux otomatis disembunyikan &mdash; sementara jalur gratis (koin, misi, level kelipatan 10, &amp; redeem code) tetap aktif 100%.</li>
      </ul>
    </div>
  </div>

  <div class="callout amber">
    <strong>Keseimbangan Monetisasi (Anti Pay-to-Win Ekstrem):</strong> Robux hanya mempercepat fleksibilitas (Slot 3+, Lucky Spin tambahan, &amp; Skin kosmetik).
    Seluruh elemen Kelas 1&ndash;4, Slot ke-2, Lucky Spin (level kelipatan 10, misi khusus, redeem code), Evolusi, &amp; Part Legendary tetap dapat dicapai murni lewat bermain.
  </div>

  <div class="page-footer">
    <span>gameRblx &mdash; Rangkuman Perencanaan Game (GDD Inti)</span>
    <span class="page-num">Halaman 5 / 7</span>
  </div>
</section>

<!-- ===================== PAGE 6: ARSITEKTUR SERVER MULTI-PLACE & MODE PERMAINAN ===================== -->
<section class="page dense">
  <div class="page-header">
    <span class="brand">gameRblx &bull; Watch Car PvP</span>
    <span>Bagian 6 &mdash; Arsitektur Server Multi-Place &amp; Mode Permainan</span>
  </div>

  <div class="sec-tag">08 &bull; Arsitektur Server Roblox (Multi-Place Experience)</div>
  <h1 class="sec-title">Pembagian Map &amp; Server: Hub Lobby, PvP Arena &amp; PvE Farming Bertingkat</h1>

  <p style="font-size:7.7pt; color:#334155; margin-bottom:5px;">
    Seperti game Roblox modern, satu <em>Experience</em> dipecah menjadi <strong>3 Sub-Place terhubung</strong> memakai satu codebase bersama (router <code>ServerRole</code>),
    agar Hub ramai tanpa lag, arena PvP berjalan adil di server terisolasi, dan peta PvE Farming bisa diperluas per tingkat level:
  </p>

  <div class="loop-grid" style="grid-template-columns: repeat(3, 1fr); margin-bottom: 6px; gap: 7px;">
    <div class="loop-step" style="border-top: 3px solid #10B981; padding: 6.5px 8px;">
      <div class="loop-num">PLACE 1 &bull; HUB / MAIN LOBBY</div>
      <h3>Safe Zone Awal &amp; Pusat Aktivitas</h3>
      <p>Titik masuk awal: Toko Gear/Part, Gacha (Normal/Lucky), Redeem Code, Garasi &amp; Fusion/Evolve Lab, Papan Misi, <strong>AFK Spot</strong>, serta Portal/Menu pindah ke PvP atau PvE Farming.</p>
    </div>
    <div class="loop-step" style="border-top: 3px solid #0284C7; padding: 6.5px 8px;">
      <div class="loop-num">PLACE 2 &bull; PVP BATTLE ARENA</div>
      <h3>Match Terisolasi (ReservedServer)</h3>
      <p>Antrean lintas-server Hub via <code>MemoryStoreService</code> &rarr; teleport ke <code>ReservedServer</code> khusus untuk PvP Casual, Ranked, &amp; FFA (4&ndash;8 pemain, 8 titik launch). Selesai match kembali ke Hub.</p>
    </div>
    <div class="loop-step" style="border-top: 3px solid #EA580C; padding: 6.5px 8px;">
      <div class="loop-num">PLACE 3 &bull; PVE FARMING WORLD</div>
      <h3>Zona Berburu NPC Bertingkat Level</h3>
      <p>Peta khusus berburu NPC Mobil Aura Jahat untuk menaikkan Level Akun &amp; Level per Skill. Dibagi menjadi <strong>4 Tingkatan Zona</strong> yang terbuka otomatis sesuai syarat <code>AccountLevel</code>.</p>
    </div>
  </div>

  <h2 class="sub-title"><span class="dot" style="background:#EA580C;"></span>A. Tingkatan Zona PvE Farming (Terkunci Level Akun &mdash; Validasi Server)</h2>
  <table class="compact" style="margin-bottom: 5px;">
    <thead>
      <tr>
        <th style="width:15%;">Tingkatan Zona</th>
        <th style="width:11%;">Syarat Level</th>
        <th style="width:20%;">Nama Area</th>
        <th style="width:25%;">Tipe NPC Mobil Aura Jahat</th>
        <th style="width:29%;">Fokus Drop &amp; Progresi</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Tier 1 &bull; Pemula</strong></td>
        <td><code>Lv. 1+</code></td>
        <td><em>Street Outskirts</em></td>
        <td>Minion Aura Jahat (Lv.1&ndash;9), pola serangan lurus &amp; ramming dasar</td>
        <td>Koin awal, EXP Akun &amp; Skill Lv.1&ndash;10, drop Part <strong>Common&ndash;Uncommon</strong></td>
      </tr>
      <tr>
        <td><strong>Tier 2 &bull; Menengah</strong></td>
        <td><code>Lv. 10+</code></td>
        <td><em>Neon Industrial</em></td>
        <td>Elite + Mini-Boss (Lv.10&ndash;24), mulai memakai hazard elemen dasar</td>
        <td>EXP Skill menengah, Part <strong>Uncommon&ndash;Rare</strong>, <em>Evolution Shard</em></td>
      </tr>
      <tr>
        <td><strong>Tier 3 &bull; Lanjutan</strong></td>
        <td><code>Lv. 25+</code></td>
        <td><em>Corrupted Highway</em></td>
        <td>Elite Elemental + Boss (Lv.25&ndash;49), serangan area &amp; reaksi elemen</td>
        <td>EXP tinggi, Part <strong>Rare&ndash;Epic</strong>, <em>Evolution Core</em>, material Fusion</td>
      </tr>
      <tr>
        <td><strong>Tier 4 &bull; Endgame</strong></td>
        <td><code>Lv. 50+</code></td>
        <td><em>Abyssal Citadel</em></td>
        <td>Apex Boss Eclipse/Cosmic (Lv.50+), mekanik fase multi-tahap</td>
        <td>EXP masif, peluang Part <strong>Legendary</strong>, Core langka, &amp; misi Lucky Spin</td>
      </tr>
    </tbody>
  </table>

  <div class="callout" style="margin-top:0; margin-bottom: 6px; padding: 5.5px 9px; font-size: 7.45pt;">
    <strong>Keamanan Gerbang Level &amp; Studio Fallback:</strong> Syarat <code>AccountLevel &ge; MinLevel</code> divalidasi di server Hub (saat pilih portal) <strong>dan</strong> dicek ulang di server PvE tujuan (anti-bypass teleport). Untuk pengembangan lokal di Roblox Studio, mode <em>single-place fallback</em> memungkinkan seluruh fitur dites tanpa pindah Place.
  </div>

  <div class="sec-tag">09 &bull; Mode Permainan &amp; Aktivitas Utama</div>
  <h2 class="sub-title" style="margin-top:1px;"><span class="dot" style="background:#0284C7;"></span>B. Ringkasan 5 Mode Permainan &amp; Perannya dalam Progresi</h2>

  <table class="compact" style="margin-bottom: 0;">
    <thead>
      <tr>
        <th style="width:19%;">Mode / Aktivitas</th>
        <th style="width:15%;">Lokasi Server</th>
        <th style="width:37%;">Cara Bermain &amp; Mekanik Inti</th>
        <th style="width:29%;">Hadiah &amp; Peran Progresi</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>1. PvP Casual</strong><br><em>(Duel 1v1 / 2v2)</em></td>
        <td><code>PvPArena</code></td>
        <td>Duel cepat tanpa tekanan peringkat untuk menguji sinergi part, latihan Shift-Lock, &amp; kombo reaksi tim.</td>
        <td>Koin Normal Spin, misi harian, EXP Akun &amp; EXP Skill.</td>
      </tr>
      <tr>
        <td><strong>2. PvP Ranked</strong><br><em>(Kompetitif)</em></td>
        <td><code>PvPArena</code></td>
        <td>Matchmaking seimbang berbasis rating; aturan <em>capped evolve</em>, <em>capped watch/skill</em>, &amp; telegraph berlaku ketat.</td>
        <td>Tier peringkat, leaderboard musiman, gelar/skin, &amp; <em>Evolution Core</em>.</td>
      </tr>
      <tr>
        <td><strong>3. Arena FFA</strong><br><em>(4&ndash;8 Pemain)</em></td>
        <td><code>PvPArena</code></td>
        <td>Pertarungan bebas multi-pemain dengan <strong>8 titik launch</strong>, boost pad, ramp, &amp; orb; menang via <em>last car standing</em> / skor tertinggi.</td>
        <td>Hadiah koin tinggi, interaksi reaksi elemen massal, &amp; misi FFA.</td>
      </tr>
      <tr>
        <td><strong>4. PvE: Mobil Aura Jahat</strong></td>
        <td><code>PvEFarming</code><br>(Tier 1&ndash;4)</td>
        <td>Berburu NPC bertingkat (<strong>Minion &rarr; Elite &rarr; Boss &rarr; Apex Boss</strong>) sesuai level zona yang terbuka.</td>
        <td>Sumber utama <strong>Level per Skill</strong> (syarat Evolve), EXP Akun (Slot 2 &amp; Lv.10+), koin, &amp; drop Part/Core.</td>
      </tr>
      <tr>
        <td><strong>5. AFK Spot</strong><br><em>(Zona Istirahat)</em></td>
        <td><code>Hub</code> Lobby</td>
        <td>Zona khusus tervalidasi posisi di server Hub; melakukan roll hadiah berkala otomatis selama pemain berada di zona.</td>
        <td>Koin berkala, material evolusi, &amp; peluang item/part langka pasif anti-exploit.</td>
      </tr>
    </tbody>
  </table>

  <div class="page-footer">
    <span>gameRblx &mdash; Rangkuman Perencanaan Game (GDD Inti)</span>
    <span class="page-num">Halaman 6 / 7</span>
  </div>
</section>

<!-- ===================== PAGE 7: TANTANGAN TEKNIS, KEAMANAN LINTAS-SERVER & ROADMAP ===================== -->
<section class="page">
  <div class="page-header">
    <span class="brand">gameRblx &bull; Watch Car PvP</span>
    <span>Bagian 7 &mdash; Tantangan Teknis, Keamanan &amp; Roadmap</span>
  </div>

  <div class="sec-tag">10 &bull; Analisis Tantangan Pembuatan &amp; Solusi Desain</div>
  <h1 class="sec-title">Tantangan Teknis Roblox, Keamanan Lintas-Server &amp; Mitigasi</h1>

  <div class="grid-2" style="margin-bottom: 8px;">
    <div class="card">
      <h3>1. Fisika Mobil RC &amp; Kontrol PC / Mobile</h3>
      <ul>
        <li><strong>Suspensi Raycast Stabil:</strong> Roda fisika standar Roblox rawan memantul/terbalik saat kecepatan tinggi &rarr; solusi memakai <em>custom raycast suspension</em> + <code>LinearVelocity</code> + <em>auto-upright</em> agar lincah dan responsif seperti balap arcade.</li>
        <li><strong>Ergonomi Multi-Perangkat:</strong> Watch HUD ringkas di pojok kiri atas menjaga ruang pandang dan area jempol layar sentuh untuk tombol FPP/TPP, Shift-Lock, Elemental Dodge, &amp; Hotbar Skill.</li>
      </ul>
    </div>
    <div class="card">
      <h3>2. Anti-Exploit Skill &amp; Gerbang Level PvE</h3>
      <ul>
        <li><strong>Validasi Pergerakan Khusus:</strong> <em>Rock Submerge</em>, <em>Wind Flight</em>, dan <em>Void/Chrono Teleport</em> dibatasi jarak/durasi + dicek via <em>raycast</em> halangan di server agar tidak menembus tembok atau jatuh ke <em>void</em>.</li>
        <li><strong>Otoritas Server Penuh:</strong> Damage, cooldown, roll Gacha, Redeem Code, reward AFK Spot, serta syarat <code>AccountLevel &ge; MinLevel</code> zona PvE divalidasi 100% di server.</li>
      </ul>
    </div>
  </div>

  <div class="grid-2" style="margin-bottom: 10px;">
    <div class="card">
      <h3>3. Keamanan Data Lintas-Place (Anti-Duplikasi)</h3>
      <ul>
        <li><strong>Session-Locked DataStore:</strong> Penyimpanan Slot Elemen, Level Skill, Inventory Part, Pity, &amp; Redeem Code memakai <em>ProfileStore / session locking</em>.</li>
        <li><strong>Save &amp; Release Sebelum Teleport:</strong> Saat pemain berpindah antara <code>Hub</code>, <code>PvPArena</code>, &amp; <code>PvEFarming</code>, server wajib menyimpan dan melepas kunci sesi sebelum <code>TeleportAsync</code>, serta <em>tidak pernah mempercayai</em> <code>TeleportData</code> untuk koin, level, atau item.</li>
      </ul>
    </div>
    <div class="card">
      <h3>4. Matchmaking Lintas-Server &amp; Kepatuhan Policy</h3>
      <ul>
        <li><strong>Antrean PvP Terpadu:</strong> Pemain dari berbagai server <code>Hub</code> dipertemukan lewat antrean <code>MemoryStoreService</code> lalu dikirim ke <code>ReservedServer</code> arena baru agar setiap match bersih dan adil.</li>
        <li><strong>Kepatuhan Roblox Policy:</strong> Pengecekan <code>PolicyService</code> otomatis menyembunyikan pembelian Lucky Spin berbayar di wilayah terbatas sembari mempertahankan seluruh jalur gratis.</li>
      </ul>
    </div>
  </div>

  <div class="sec-tag">11 &bull; Tahapan Pengembangan (Roadmap Implementasi)</div>
  <h2 class="sub-title" style="margin-top:2px;"><span class="dot" style="background:#0284C7;"></span>Urutan Pembangunan Fitur (Phase 1 &rarr; Phase 5)</h2>

  <div class="phase-box">
    <div class="phase-head"><strong>Phase 1 &mdash; Pondasi Gameplay Inti, Router ServerRole, Watch HUD &amp; 4 Elemen Starter</strong><span class="pill p-starter">FONDASI</span></div>
    <div class="phase-body">Router <code>PlaceConfig</code> (<code>Hub</code> / <code>PvPArena</code> / <code>PvEFarming</code> + Studio fallback), kendali mobil RC raycast, kamera FPP/TPP (<code>V</code>), Shift-Lock (<code>Shift</code>), Watch HUD pojok kiri atas, kerusakan 4 bagian mobil, serta 4 elemen Starter (<strong>Fire, Water, Wind, Rock</strong>) &amp; reaksi arena dasar.</div>
  </div>
  <div class="phase-box">
    <div class="phase-head"><strong>Phase 2 &mdash; Hub Lobby Services: Slot, Gacha, Toko Gear, Redeem Code, Sinergi Part &amp; DataStore</strong><span class="pill p-adv">EKONOMI &amp; HUB</span></div>
    <div class="phase-body">Session-locked <code>ProfileStore</code> lintas-Place, Toko Gear/Part, Slot 1&ndash;2 gratis + ekspansi Robux, UI Gacha transparan + <code>PolicyService</code>, Redeem Code, Garasi + 4 efek Combo (<code>DriftFlow</code>, <code>HeavyJuggernaut</code>, <code>BurstOverdrive</code>, <code>ElementalResonance</code>), Watch/Skill Rarity, &amp; 4 elemen Kelas 2 Advanced (<strong>Lightning, Metal, Leaf, Toxic</strong>).</div>
  </div>
  <div class="phase-box">
    <div class="phase-head"><strong>Phase 3 &mdash; PvE Farming World (Tier 1&ndash;4 Terkunci Level), NPC Aura Jahat, Level Skill, Evolve &amp; Fusion</strong><span class="pill p-adv">PROGRESI PVE</span></div>
    <div class="phase-body">Portal Hub &rarr; <code>PvEFarming</code> dengan validasi level 4 zona (<code>Lv.1+</code>, <code>Lv.10+</code>, <code>Lv.25+</code>, <code>Lv.50+</code>), AI NPC Minion/Elite/Boss/Apex Boss, Misi Harian &amp; Khusus, EXP &amp; Level per Skill, Evolusi 3 Tier (<code>Water &rarr; Ice</code>), serta Fusion 13 elemen Hybrid.</div>
  </div>
  <div class="phase-box">
    <div class="phase-head"><strong>Phase 4 &mdash; Matchmaking Lintas-Server &amp; PvP Battle Arena (Casual, Ranked &amp; FFA 4&ndash;8)</strong><span class="pill p-adv">KOMPETITIF</span></div>
    <div class="phase-body">Antrean <code>MemoryStoreService</code> dari Hub ke <code>PvPArena</code> (<code>ReservedServer</code>), 8 titik launch FFA 4&ndash;8 pemain, siklus match lobby&ndash;countdown&ndash;battle&ndash;return-to-Hub, sistem rating Ranked, &amp; papan peringkat musiman.</div>
  </div>
  <div class="phase-box" style="margin-bottom:8px;">
    <div class="phase-head"><strong>Phase 5 &mdash; Elemen Kelas Eclipse &amp; Cosmic, AFK Spot, Skin &amp; Polish Final</strong><span class="pill p-cosmic">ENDGAME</span></div>
    <div class="phase-body">Rilis 5 elemen khusus (<strong>Shadow, Light, Gravity, Chrono, Void</strong> dengan validasi teleport server), AFK Spot tervalidasi server di Hub Lobby, Skin Jam/Mobil, VFX/SFX final, serta penyeimbangan statistik menjelang rilis publik.</div>
  </div>

  <div class="callout dark" style="margin-top:auto; margin-bottom:6px;">
    <strong>Siap Masuk Tahap Implementasi:</strong> Seluruh pilar perencanaan &mdash; kontrol Watch Car, 4 kelas elemen (<code>Rock</code> &amp; <code>Leaf</code>, <code>Water &rarr; Ice</code>), sinergi 4 part + Watch/Skill rarity, gacha transparan, serta arsitektur server <strong>Multi-Place</strong> &mdash; telah selaras dan siap dijadikan acuan utama implementasi Roblox Studio &amp; Luau.
  </div>

  <div class="page-footer">
    <span>gameRblx &mdash; Rangkuman Perencanaan Game (GDD Inti)</span>
    <span class="page-num">Halaman 7 / 7</span>
  </div>
</section>

</body>
</html>
"""


def main():
    os.makedirs(os.path.dirname(OUT_PDF), exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="gamerblx_gdd_pdf_") as tmpdir:
        html_path = os.path.join(tmpdir, "gdd.html")
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(build_html())

        cmd = [
            "google-chrome",
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-dev-shm-usage",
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
