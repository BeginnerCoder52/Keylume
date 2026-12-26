#!/usr/bin/env python3
"""Keylume — Publication-grade DOCX generator (KEYLUME-DOC-STD-010 compliant).

Builds a designed cover page, crisp SVG->PNG diagrams, styled tables, minimal
running header/footer, and a pre-populated clickable TOC (bookmarks + hyperlinks
+ dot leaders + PAGEREF) from docs/dev/00-master-plan.md.

Usage: python3 scripts/build_docx.py [v0.0.5]
"""

import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
VERSION = sys.argv[1] if len(sys.argv) > 1 else "v0.0.5"
SRC_MD = ROOT / "docs/dev/00-master-plan.md"
OUT_DOCX = ROOT / f"dist/docs/keylume-master-plan-{VERSION}.docx"
WORK_DIR = ROOT / "target/docx_build"

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC_NS = "http://schemas.openxmlformats.org/drawingml/2006/picture"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"

W = f"{{{W_NS}}}"
R = f"{{{R_NS}}}"
WP = f"{{{WP_NS}}}"
A = f"{{{A_NS}}}"
PIC = f"{{{PIC_NS}}}"


def make_svg_emblem(svg_path: Path):
    """Minimalist Keylume logo: stylized piano keys + soft glowing sound wave on midnight navy."""
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="460" viewBox="0 0 1200 460">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0B1224"/>
      <stop offset="55%" stop-color="#0F1D3A"/>
      <stop offset="100%" stop-color="#172A54"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="50%" stop-color="#60A5FA"/>
      <stop offset="100%" stop-color="#FBBF24"/>
    </linearGradient>
    <linearGradient id="keyGlow" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#60A5FA"/>
      <stop offset="100%" stop-color="#2563EB"/>
    </linearGradient>
    <linearGradient id="goldGlow" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FDE68A"/>
      <stop offset="100%" stop-color="#F59E0B"/>
    </linearGradient>
    <filter id="blur" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="24"/>
    </filter>
  </defs>

  <rect width="1200" height="460" rx="22" fill="url(#bg)"/>
  <!-- Soft ambient glow orbs -->
  <circle cx="910" cy="140" r="140" fill="#2563EB" opacity="0.28" filter="url(#blur)"/>
  <circle cx="290" cy="340" r="120" fill="#F59E0B" opacity="0.16" filter="url(#blur)"/>
  <circle cx="620" cy="220" r="160" fill="#38BDF8" opacity="0.12" filter="url(#blur)"/>

  <!-- Subtle staff lines -->
  <g stroke="#94A3B8" stroke-opacity="0.18" stroke-width="1.5">
    <line x1="70" y1="115" x2="1130" y2="115"/>
    <line x1="70" y1="140" x2="1130" y2="140"/>
    <line x1="70" y1="165" x2="1130" y2="165"/>
    <line x1="70" y1="190" x2="1130" y2="190"/>
    <line x1="70" y1="215" x2="1130" y2="215"/>
  </g>

  <!-- Flowing harmonic sine waves -->
  <path d="M 70 165 Q 190 70, 310 165 T 550 165 T 790 165 T 1030 165 T 1130 165"
        fill="none" stroke="url(#accent)" stroke-width="4" stroke-linecap="round" opacity="0.9"/>
  <path d="M 70 165 Q 200 245, 330 165 T 590 165 T 850 165 T 1130 165"
        fill="none" stroke="#38BDF8" stroke-width="2" stroke-linecap="round" opacity="0.45"/>

  <!-- Glowing note nodes along wave -->
  <circle cx="310" cy="165" r="7" fill="#38BDF8"/>
  <circle cx="550" cy="165" r="9" fill="#FDE68A"/>
  <circle cx="790" cy="165" r="7" fill="#60A5FA"/>

  <!-- Stylized piano keyboard block -->
  <g transform="translate(276, 250)">
    <!-- White keys -->
    <rect x="0"   y="0" width="60" height="148" rx="8" fill="#F8FAFC"/>
    <rect x="65"  y="0" width="60" height="148" rx="8" fill="#F8FAFC"/>
    <rect x="130" y="0" width="60" height="148" rx="8" fill="url(#keyGlow)"/>
    <rect x="195" y="0" width="60" height="148" rx="8" fill="#F8FAFC"/>
    <rect x="260" y="0" width="60" height="148" rx="8" fill="url(#goldGlow)"/>
    <rect x="325" y="0" width="60" height="148" rx="8" fill="#F8FAFC"/>
    <rect x="390" y="0" width="60" height="148" rx="8" fill="url(#keyGlow)"/>
    <rect x="455" y="0" width="60" height="148" rx="8" fill="#F8FAFC"/>
    <rect x="520" y="0" width="60" height="148" rx="8" fill="#F8FAFC"/>
    <rect x="585" y="0" width="60" height="148" rx="8" fill="#F8FAFC"/>
    <!-- Black keys -->
    <rect x="44"  y="0" width="38" height="90" rx="6" fill="#0B1224"/>
    <rect x="109" y="0" width="38" height="90" rx="6" fill="#0B1224"/>
    <rect x="239" y="0" width="38" height="90" rx="6" fill="#0B1224"/>
    <rect x="304" y="0" width="38" height="90" rx="6" fill="#0B1224"/>
    <rect x="369" y="0" width="38" height="90" rx="6" fill="#0B1224"/>
    <rect x="499" y="0" width="38" height="90" rx="6" fill="#0B1224"/>
    <rect x="564" y="0" width="38" height="90" rx="6" fill="#0B1224"/>
    <!-- Subtle luminous dot on highlighted triad (C-E-G feel) -->
    <circle cx="160" cy="124" r="6" fill="#FFFFFF" opacity="0.9"/>
    <circle cx="290" cy="124" r="6" fill="#FFFFFF" opacity="0.95"/>
    <circle cx="420" cy="124" r="6" fill="#FFFFFF" opacity="0.9"/>
  </g>

  <!-- Subtle bottom accent bar -->
  <rect x="0" y="448" width="1200" height="12" fill="url(#accent)"/>
</svg>'''
    svg_path.write_text(svg, encoding="utf-8")


def make_svg_architecture(svg_path: Path):
    """Crisp 4-layer Keylume 100% Rust architecture diagram."""
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="580" viewBox="0 0 1360 580"
     font-family="Noto Sans, sans-serif">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#475569"/>
    </marker>
    <marker id="arrBlue" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#2563EB"/>
    </marker>
  </defs>

  <rect width="1360" height="580" rx="14" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>
  <text x="680" y="38" text-anchor="middle" font-size="18" font-weight="700" fill="#0F172A">
    Kiến trúc tổng thể Keylume — 100% Rust · Offline-first · Acoustic Piano
  </text>

  <!-- Column 1: Input -->
  <rect x="28" y="64" width="265" height="476" rx="12" fill="#EFF6FF" stroke="#93C5FD" stroke-width="2"/>
  <rect x="28" y="64" width="265" height="40" rx="12" fill="#1E40AF"/>
  <rect x="28" y="90" width="265" height="14" fill="#1E40AF"/>
  <text x="160" y="90" text-anchor="middle" font-size="14" font-weight="700" fill="#FFFFFF">1. ĐẦU VÀO (INPUT)</text>

  <rect x="46" y="128" width="229" height="96" rx="9" fill="#FFFFFF" stroke="#BFDBFE" stroke-width="1.5"/>
  <text x="160" y="156" text-anchor="middle" font-size="13" font-weight="700" fill="#0F172A">Microphone (Piano cơ)</text>
  <text x="160" y="178" text-anchor="middle" font-size="11.5" fill="#475569">Web AudioWorklet (PWA)</text>
  <text x="160" y="198" text-anchor="middle" font-size="11.5" fill="#475569">cpal AAudio (Android 8+)</text>

  <rect x="46" y="252" width="229" height="96" rx="9" fill="#FFFFFF" stroke="#BFDBFE" stroke-width="1.5"/>
  <text x="160" y="280" text-anchor="middle" font-size="13" font-weight="700" fill="#0F172A">File bài hát cục bộ</text>
  <text x="160" y="302" text-anchor="middle" font-size="11.5" fill="#475569">.musicxml / .mxl / .mid</text>
  <text x="160" y="322" text-anchor="middle" font-size="11.5" fill="#475569">.wav / .mp3 (Phase 6)</text>

  <rect x="46" y="376" width="229" height="76" rx="9" fill="#F1F5F9" stroke="#94A3B8" stroke-width="1.5" stroke-dasharray="6,4"/>
  <text x="160" y="406" text-anchor="middle" font-size="12.5" font-weight="700" fill="#475569">MIDI Keyboard (Tùy chọn)</text>
  <text x="160" y="428" text-anchor="middle" font-size="11" fill="#64748B">Trait mở cho tương lai (midir)</text>

  <text x="160" y="505" text-anchor="middle" font-size="11" font-style="italic" fill="#1E40AF">100% On-Device · No Cloud</text>

  <!-- Column 2: Real-Time Layer -->
  <rect x="330" y="64" width="255" height="476" rx="12" fill="#FFFBEB" stroke="#FCD34D" stroke-width="2"/>
  <rect x="330" y="64" width="255" height="40" rx="12" fill="#B45309"/>
  <rect x="330" y="90" width="255" height="14" fill="#B45309"/>
  <text x="457" y="90" text-anchor="middle" font-size="14" font-weight="700" fill="#FFFFFF">2. TIỀN XỬ LÝ REAL-TIME</text>

  <rect x="348" y="128" width="219" height="86" rx="9" fill="#FFFFFF" stroke="#FDE68A" stroke-width="1.5"/>
  <text x="457" y="156" text-anchor="middle" font-size="13" font-weight="700" fill="#0F172A">Lock-free Ring Buffer</text>
  <text x="457" y="178" text-anchor="middle" font-size="11.5" fill="#475569">rtrb / ringbuf (SPSC)</text>
  <text x="457" y="196" text-anchor="middle" font-size="11" fill="#B45309">0 malloc · 0 Mutex</text>

  <rect x="348" y="240" width="219" height="94" rx="9" fill="#FFFFFF" stroke="#FDE68A" stroke-width="1.5"/>
  <text x="457" y="268" text-anchor="middle" font-size="13" font-weight="700" fill="#0F172A">Acoustic Calibration</text>
  <text x="457" y="290" text-anchor="middle" font-size="11.5" fill="#475569">High-Pass · Noise Gate</text>
  <text x="457" y="310" text-anchor="middle" font-size="11.5" fill="#475569">Onset Flux · A4 (440/442 Hz)</text>

  <rect x="348" y="360" width="219" height="86" rx="9" fill="#FFFFFF" stroke="#FDE68A" stroke-width="1.5"/>
  <text x="457" y="388" text-anchor="middle" font-size="13" font-weight="700" fill="#0F172A">Decoder &amp; Resampler</text>
  <text x="457" y="410" text-anchor="middle" font-size="11.5" fill="#475569">symphonia (MP3/WAV/FLAC)</text>
  <text x="457" y="428" text-anchor="middle" font-size="11.5" fill="#475569">rubato (→ 22.05 kHz)</text>

  <text x="457" y="505" text-anchor="middle" font-size="11" font-style="italic" fill="#92400E">Web Worker / Thread nền</text>

  <!-- Column 3: Core Engine -->
  <rect x="622" y="64" width="380" height="476" rx="12" fill="#ECFDF5" stroke="#6EE7B7" stroke-width="2"/>
  <rect x="622" y="64" width="380" height="40" rx="12" fill="#0F766E"/>
  <rect x="622" y="90" width="380" height="14" fill="#0F766E"/>
  <text x="812" y="90" text-anchor="middle" font-size="14" font-weight="700" fill="#FFFFFF">3. KEYLUME CORE ENGINE (PURE RUST)</text>

  <rect x="640" y="122" width="166" height="90" rx="8" fill="#FFFFFF" stroke="#A7F3D0" stroke-width="1.5"/>
  <text x="723" y="148" text-anchor="middle" font-size="12" font-weight="700" fill="#0F172A">Monophonic Pitch</text>
  <text x="723" y="168" text-anchor="middle" font-size="10.8" fill="#475569">YIN / MPM / Hann-FFT</text>
  <text x="723" y="186" text-anchor="middle" font-size="10.8" fill="#0F766E">pitch-detection · HPS</text>

  <rect x="818" y="122" width="166" height="90" rx="8" fill="#FFFFFF" stroke="#A7F3D0" stroke-width="1.5"/>
  <text x="901" y="148" text-anchor="middle" font-size="12" font-weight="700" fill="#0F172A">Chord (Mic Audio)</text>
  <text x="901" y="168" text-anchor="middle" font-size="10.8" fill="#475569">12-bin Chromagram</text>
  <text x="901" y="186" text-anchor="middle" font-size="10.8" fill="#0F766E">chord_detector</text>

  <rect x="640" y="226" width="344" height="72" rx="8" fill="#FFFFFF" stroke="#34D399" stroke-width="1.8"/>
  <text x="812" y="252" text-anchor="middle" font-size="12.5" font-weight="700" fill="#0F172A">Polyphonic AI Offline (Audio → MIDI)</text>
  <text x="812" y="274" text-anchor="middle" font-size="11" fill="#475569">basic-pitch-rs + tract (CQT + CNN · 100% Rust)</text>

  <rect x="640" y="312" width="166" height="92" rx="8" fill="#FFFFFF" stroke="#A7F3D0" stroke-width="1.5"/>
  <text x="723" y="338" text-anchor="middle" font-size="12" font-weight="700" fill="#0F172A">Music Theory</text>
  <text x="723" y="358" text-anchor="middle" font-size="10.8" fill="#475569">pcset · Key · Inversion</text>
  <text x="723" y="376" text-anchor="middle" font-size="10.8" fill="#0F766E">tonal_rs · mt-rs</text>

  <rect x="818" y="312" width="166" height="92" rx="8" fill="#FFFFFF" stroke="#A7F3D0" stroke-width="1.5"/>
  <text x="901" y="338" text-anchor="middle" font-size="12" font-weight="700" fill="#0F172A">Score &amp; TempoMap</text>
  <text x="901" y="358" text-anchor="middle" font-size="10.8" fill="#475569">MusicXML / MIDI Parser</text>
  <text x="901" y="376" text-anchor="middle" font-size="10.8" fill="#0F766E">acorde · midly</text>

  <rect x="640" y="418" width="344" height="72" rx="8" fill="#FFFFFF" stroke="#A7F3D0" stroke-width="1.5"/>
  <text x="812" y="445" text-anchor="middle" font-size="12.5" font-weight="700" fill="#0F172A">Practice Engine &amp; Online Score Follower</text>
  <text x="812" y="467" text-anchor="middle" font-size="11" fill="#475569">Wait-Mode · A-B Loop · Metronome · dtw-rs (Online DTW)</text>

  <text x="812" y="518" text-anchor="middle" font-size="11" font-style="italic" fill="#0F766E">keylume-core · dsp · theory · score · practice</text>

  <!-- Column 4: Output -->
  <rect x="1038" y="64" width="294" height="476" rx="12" fill="#F5F3FF" stroke="#C4B5FD" stroke-width="2"/>
  <rect x="1038" y="64" width="294" height="40" rx="12" fill="#4338CA"/>
  <rect x="1038" y="90" width="294" height="14" fill="#4338CA"/>
  <text x="1185" y="90" text-anchor="middle" font-size="14" font-weight="700" fill="#FFFFFF">4. HIỂN THỊ &amp; LƯU TRỮ</text>

  <rect x="1056" y="128" width="258" height="82" rx="9" fill="#FFFFFF" stroke="#DDD6FE" stroke-width="1.5"/>
  <text x="1185" y="156" text-anchor="middle" font-size="13" font-weight="700" fill="#0F172A">Sheet Music SVG</text>
  <text x="1185" y="178" text-anchor="middle" font-size="11.5" fill="#475569">acorde-render-svg + Grand Staff</text>
  <text x="1185" y="196" text-anchor="middle" font-size="11" fill="#4338CA">Highlight ô nhịp &amp; bậc La Mã</text>

  <rect x="1056" y="226" width="258" height="82" rx="9" fill="#FFFFFF" stroke="#DDD6FE" stroke-width="1.5"/>
  <text x="1185" y="254" text-anchor="middle" font-size="13" font-weight="700" fill="#0F172A">88-Key &amp; Falling Notes</text>
  <text x="1185" y="276" text-anchor="middle" font-size="11.5" fill="#475569">Dioxus UI (Web + Android)</text>
  <text x="1185" y="294" text-anchor="middle" font-size="11" fill="#4338CA">Tách màu tay Trái / Phải</text>

  <rect x="1056" y="324" width="258" height="82" rx="9" fill="#FFFFFF" stroke="#DDD6FE" stroke-width="1.5"/>
  <text x="1185" y="352" text-anchor="middle" font-size="13" font-weight="700" fill="#0F172A">Playback &amp; Metronome</text>
  <text x="1185" y="374" text-anchor="middle" font-size="11.5" fill="#475569">rustysynth (.sf2 piano nhẹ)</text>
  <text x="1185" y="392" text-anchor="middle" font-size="11" fill="#4338CA">0.25x–1.5x giữ nguyên cao độ</text>

  <rect x="1056" y="422" width="258" height="82" rx="9" fill="#FFFFFF" stroke="#DDD6FE" stroke-width="1.5"/>
  <text x="1185" y="450" text-anchor="middle" font-size="13" font-weight="700" fill="#0F172A">Offline Local Storage</text>
  <text x="1185" y="472" text-anchor="middle" font-size="11.5" fill="#475569">IndexedDB / OPFS + SW (Web)</text>
  <text x="1185" y="490" text-anchor="middle" font-size="11" fill="#4338CA">SQLite / App FS (Android)</text>

  <!-- Arrows between columns -->
  <line x1="275" y1="176" x2="346" y2="176" stroke="#2563EB" stroke-width="2.5" marker-end="url(#arrBlue)"/>
  <line x1="457" y1="214" x2="457" y2="238" stroke="#B45309" stroke-width="2.2" marker-end="url(#arr)"/>
  <line x1="275" y1="300" x2="346" y2="395" stroke="#475569" stroke-width="2" marker-end="url(#arr)"/>
  <line x1="567" y1="286" x2="620" y2="205" stroke="#2563EB" stroke-width="2.5" marker-end="url(#arrBlue)"/>
  <line x1="567" y1="400" x2="638" y2="262" stroke="#475569" stroke-width="2" marker-end="url(#arr)"/>
  <line x1="1002" y1="185" x2="1054" y2="169" stroke="#4338CA" stroke-width="2.4" marker-end="url(#arr)"/>
  <line x1="1002" y1="270" x2="1054" y2="267" stroke="#4338CA" stroke-width="2.4" marker-end="url(#arr)"/>
  <line x1="1002" y1="358" x2="1054" y2="365" stroke="#4338CA" stroke-width="2.4" marker-end="url(#arr)"/>
  <line x1="1002" y1="454" x2="1054" y2="463" stroke="#4338CA" stroke-width="2.2" marker-end="url(#arr)"/>

  <!-- Bottom note -->
  <text x="680" y="562" text-anchor="middle" font-size="11" fill="#64748B">
    Ghi chú: Tầng AudioCapture và LocalStore dùng Rust trait để hoán đổi sạch giữa Web Offline (PWA) và Android Native không cần sửa lõi xử lý.
  </text>
</svg>'''
    svg_path.write_text(svg, encoding="utf-8")


def make_svg_roadmap(svg_path: Path):
    """Clean 7-card 2-row roadmap visual with slow versioning milestones."""
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="390" viewBox="0 0 1360 390"
     font-family="Noto Sans, sans-serif">
  <defs>
    <marker id="rmArr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#64748B"/>
    </marker>
  </defs>
  <rect width="1360" height="390" rx="14" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>
  <text x="680" y="38" text-anchor="middle" font-size="18" font-weight="700" fill="#0F172A">
    Lộ trình phát triển Keylume (6 Phase · Tăng phiên bản chậm từ v0.0.1 → v1.0.0)
  </text>

  <!-- Row 1: P0, P1, P2, P3 -->
  <g>
    <rect x="34" y="68" width="292" height="126" rx="11" fill="#FFFFFF" stroke="#2563EB" stroke-width="2"/>
    <rect x="34" y="68" width="292" height="32" rx="11" fill="#2563EB"/>
    <rect x="34" y="88" width="292" height="12" fill="#2563EB"/>
    <text x="50" y="89" font-size="12.5" font-weight="700" fill="#FFFFFF">PHASE 0 · Setup &amp; POC</text>
    <text x="310" y="89" text-anchor="end" font-size="11.5" font-weight="700" fill="#DBEAFE">v0.0.2–0.0.5</text>
    <text x="50" y="124" font-size="11.5" fill="#1E293B">• Dựng workspace Keylume</text>
    <text x="50" y="146" font-size="11.5" fill="#1E293B">• CLI nhận diện nốt đơn qua mic</text>
    <text x="50" y="168" font-size="11.5" fill="#475569">• Thu WAV piano cơ mẫu · 1–2 tuần</text>

    <rect x="366" y="68" width="292" height="126" rx="11" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="2"/>
    <rect x="366" y="68" width="292" height="32" rx="11" fill="#1D4ED8"/>
    <rect x="366" y="88" width="292" height="12" fill="#1D4ED8"/>
    <text x="382" y="89" font-size="12.5" font-weight="700" fill="#FFFFFF">PHASE 1 · Web Offline MVP</text>
    <text x="642" y="89" text-anchor="end" font-size="11.5" font-weight="700" fill="#DBEAFE">v0.1.0</text>
    <text x="382" y="124" font-size="11.5" fill="#1E293B">• Dioxus PWA + AudioWorklet</text>
    <text x="382" y="146" font-size="11.5" fill="#1E293B">• Calibration A4 + Grand Staff SVG</text>
    <text x="382" y="168" font-size="11.5" fill="#475569">• Flashcard offline · 4–6 tuần</text>

    <rect x="698" y="68" width="292" height="126" rx="11" fill="#FFFFFF" stroke="#0F766E" stroke-width="2"/>
    <rect x="698" y="68" width="292" height="32" rx="11" fill="#0F766E"/>
    <rect x="698" y="88" width="292" height="12" fill="#0F766E"/>
    <text x="714" y="89" font-size="12.5" font-weight="700" fill="#FFFFFF">PHASE 2 · Chord &amp; Theory</text>
    <text x="974" y="89" text-anchor="end" font-size="11.5" font-weight="700" fill="#CCFBF1">v0.2.0</text>
    <text x="714" y="124" font-size="11.5" fill="#1E293B">• chord_detector (Chromagram)</text>
    <text x="714" y="146" font-size="11.5" fill="#1E293B">• Arpeggio → tonal_rs + Đảo hợp âm</text>
    <text x="714" y="168" font-size="11.5" fill="#475569">• Scale / Interval Explorer · 4–6 tuần</text>

    <rect x="1030" y="68" width="296" height="126" rx="11" fill="#FFFFFF" stroke="#047857" stroke-width="2"/>
    <rect x="1030" y="68" width="296" height="32" rx="11" fill="#047857"/>
    <rect x="1030" y="88" width="296" height="12" fill="#047857"/>
    <text x="1046" y="89" font-size="12.5" font-weight="700" fill="#FFFFFF">PHASE 3 · Sheet Analyzer</text>
    <text x="1310" y="89" text-anchor="end" font-size="11.5" font-weight="700" fill="#D1FAE5">v0.3.0</text>
    <text x="1046" y="124" font-size="11.5" fill="#1E293B">• acorde (MusicXML/MXL/MIDI→SVG)</text>
    <text x="1046" y="146" font-size="11.5" fill="#1E293B">• Falling Notes + Phân tích hòa âm</text>
    <text x="1046" y="168" font-size="11.5" fill="#475569">• rustysynth 0.25x–1.5x · 6–10 tuần</text>
  </g>

  <!-- Row 1 Arrows -->
  <line x1="326" y1="131" x2="364" y2="131" stroke="#64748B" stroke-width="2.5" marker-end="url(#rmArr)"/>
  <line x1="658" y1="131" x2="696" y2="131" stroke="#64748B" stroke-width="2.5" marker-end="url(#rmArr)"/>
  <line x1="990" y1="131" x2="1028" y2="131" stroke="#64748B" stroke-width="2.5" marker-end="url(#rmArr)"/>

  <!-- Connector down from P3 to P4 -->
  <path d="M 1178 194 L 1178 214 L 180 214 L 180 232" fill="none" stroke="#64748B" stroke-width="2.2" stroke-dasharray="6,4" marker-end="url(#rmArr)"/>

  <!-- Row 2: P4, P5, P6 -->
  <g>
    <rect x="115" y="234" width="350" height="126" rx="11" fill="#FFFFFF" stroke="#B45309" stroke-width="2"/>
    <rect x="115" y="234" width="350" height="32" rx="11" fill="#B45309"/>
    <rect x="115" y="254" width="350" height="12" fill="#B45309"/>
    <text x="132" y="255" font-size="12.5" font-weight="700" fill="#FFFFFF">PHASE 4 · Practice + Polyphonic AI</text>
    <text x="448" y="255" text-anchor="end" font-size="11.5" font-weight="700" fill="#FEF3C7">v0.4.0</text>
    <text x="132" y="290" font-size="11.5" fill="#1E293B">• Metronome · Wait-Mode · A–B Loop</text>
    <text x="132" y="312" font-size="11.5" fill="#1E293B">• basic-pitch-rs (tract) chạy Web Worker</text>
    <text x="132" y="334" font-size="11.5" fill="#475569">• Chấm điểm nhịp &amp; lưu offline · 8–12 tuần</text>

    <rect x="505" y="234" width="350" height="126" rx="11" fill="#FFFFFF" stroke="#4338CA" stroke-width="2"/>
    <rect x="505" y="234" width="350" height="32" rx="11" fill="#4338CA"/>
    <rect x="505" y="254" width="350" height="12" fill="#4338CA"/>
    <text x="522" y="255" font-size="12.5" font-weight="700" fill="#FFFFFF">PHASE 5 · Android Native App</text>
    <text x="838" y="255" text-anchor="end" font-size="11.5" font-weight="700" fill="#E0E7FF">v0.5.0</text>
    <text x="522" y="290" font-size="11.5" fill="#1E293B">• Dùng chung 100% keylume-* &amp; Dioxus UI</text>
    <text x="522" y="312" font-size="11.5" fill="#1E293B">• cpal AAudio + SQLite/FS + wakelock</text>
    <text x="522" y="334" font-size="11.5" fill="#475569">• Landscape tablet giá nhạc · 6–8 tuần</text>

    <rect x="895" y="234" width="350" height="126" rx="11" fill="#FFFFFF" stroke="#0F172A" stroke-width="2.2"/>
    <rect x="895" y="234" width="350" height="32" rx="11" fill="#0F172A"/>
    <rect x="895" y="254" width="350" height="12" fill="#0F172A"/>
    <text x="912" y="255" font-size="12.5" font-weight="700" fill="#FFFFFF">PHASE 6 · Online DTW &amp; Pro</text>
    <text x="1228" y="255" text-anchor="end" font-size="11.5" font-weight="700" fill="#FDE68A">v0.6.0 → v1.0.0</text>
    <text x="912" y="290" font-size="11.5" fill="#1E293B">• Online DTW bám tốc độ đánh tự nhiên</text>
    <text x="912" y="312" font-size="11.5" fill="#1E293B">• Import MP3/WAV → Sheet + Gợi ý ngón</text>
    <text x="912" y="334" font-size="11.5" fill="#475569">• Heatmap lỗi &amp; phát hành ổn định · 8+ tuần</text>
  </g>

  <line x1="465" y1="297" x2="503" y2="297" stroke="#64748B" stroke-width="2.5" marker-end="url(#rmArr)"/>
  <line x1="855" y1="297" x2="893" y2="297" stroke="#64748B" stroke-width="2.5" marker-end="url(#rmArr)"/>
</svg>'''
    svg_path.write_text(svg, encoding="utf-8")


def svg_to_png(svg_path: Path, png_path: Path, zoom: float = 2.0):
    subprocess.run(
        ["rsvg-convert", "-z", str(zoom), str(svg_path), "-o", str(png_path)],
        check=True,
    )


def make_svg_cicd_loop(svg_path: Path):
    """Crisp circular/7-step Solo CI/CD PDCA Loop diagram."""
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="310" viewBox="0 0 1360 310"
     font-family="Noto Sans, sans-serif">
  <defs>
    <marker id="loopArr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#475569"/>
    </marker>
    <marker id="loopBack" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#2563EB"/>
    </marker>
  </defs>
  <rect width="1360" height="310" rx="14" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>
  <text x="680" y="38" text-anchor="middle" font-size="18" font-weight="700" fill="#0F172A">
    Chu trình tuần hoàn Solo CI/CD — Keylume 7-Step PDCA Loop
  </text>

  <!-- 7 cards across -->
  <g font-size="11.5" text-anchor="middle">
    <!-- 1. PLAN -->
    <rect x="28" y="82" width="160" height="114" rx="10" fill="#FFFFFF" stroke="#2563EB" stroke-width="2"/>
    <rect x="28" y="82" width="160" height="32" rx="10" fill="#2563EB"/>
    <rect x="28" y="102" width="160" height="12" fill="#2563EB"/>
    <text x="108" y="103" font-size="12" font-weight="700" fill="#FFFFFF">1. PLAN</text>
    <text x="108" y="138" fill="#0F172A" font-weight="600">1 task nhỏ rõ ràng</text>
    <text x="108" y="159" fill="#475569">5–15 phút</text>
    <text x="108" y="179" fill="#2563EB" font-size="10.5">WIP = 1</text>

    <!-- 2. DESIGN -->
    <rect x="216" y="82" width="160" height="114" rx="10" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="2"/>
    <rect x="216" y="82" width="160" height="32" rx="10" fill="#1D4ED8"/>
    <rect x="216" y="102" width="160" height="12" fill="#1D4ED8"/>
    <text x="296" y="103" font-size="12" font-weight="700" fill="#FFFFFF">2. DESIGN</text>
    <text x="296" y="138" fill="#0F172A" font-weight="600">Branch + Spec/ADR</text>
    <text x="296" y="159" fill="#475569">10–30 phút</text>
    <text x="296" y="179" fill="#1D4ED8" font-size="10.5">Chốt struct / trait</text>

    <!-- 3. BUILD -->
    <rect x="404" y="82" width="160" height="114" rx="10" fill="#FFFFFF" stroke="#0F766E" stroke-width="2"/>
    <rect x="404" y="82" width="160" height="32" rx="10" fill="#0F766E"/>
    <rect x="404" y="102" width="160" height="12" fill="#0F766E"/>
    <text x="484" y="103" font-size="12" font-weight="700" fill="#FFFFFF">3. BUILD</text>
    <text x="484" y="138" fill="#0F172A" font-weight="600">Template + Unit Test</text>
    <text x="484" y="159" fill="#475569">≤ 300–500 LOC</text>
    <text x="484" y="179" fill="#0F766E" font-size="10.5">Comment sections</text>

    <!-- 4. VERIFY LOCAL -->
    <rect x="592" y="82" width="160" height="114" rx="10" fill="#FFFFFF" stroke="#047857" stroke-width="2"/>
    <rect x="592" y="82" width="160" height="32" rx="10" fill="#047857"/>
    <rect x="592" y="102" width="160" height="12" fill="#047857"/>
    <text x="672" y="103" font-size="12" font-weight="700" fill="#FFFFFF">4. VERIFY LOCAL</text>
    <text x="672" y="138" fill="#0F172A" font-weight="600">just check-fast</text>
    <text x="672" y="159" fill="#475569">just verify-pr</text>
    <text x="672" y="179" fill="#047857" font-size="10.5">Code + Docs + WASM</text>

    <!-- 5. CI GATE -->
    <rect x="780" y="82" width="160" height="114" rx="10" fill="#FFFFFF" stroke="#B45309" stroke-width="2"/>
    <rect x="780" y="82" width="160" height="32" rx="10" fill="#B45309"/>
    <rect x="780" y="102" width="160" height="12" fill="#B45309"/>
    <text x="860" y="103" font-size="12" font-weight="700" fill="#FFFFFF">5. CI GATE</text>
    <text x="860" y="138" fill="#0F172A" font-weight="600">GitHub Actions</text>
    <text x="860" y="159" fill="#475569">Môi trường sạch</text>
    <text x="860" y="179" fill="#B45309" font-size="10.5">audit · deny · docs</text>

    <!-- 6. MERGE & LOG -->
    <rect x="968" y="82" width="160" height="114" rx="10" fill="#FFFFFF" stroke="#4338CA" stroke-width="2"/>
    <rect x="968" y="82" width="160" height="32" rx="10" fill="#4338CA"/>
    <rect x="968" y="102" width="160" height="12" fill="#4338CA"/>
    <text x="1048" y="103" font-size="12" font-weight="700" fill="#FFFFFF">6. MERGE &amp; LOG</text>
    <text x="1048" y="138" fill="#0F172A" font-weight="600">Squash → main</text>
    <text x="1048" y="159" fill="#475569">Doc Changelog</text>
    <text x="1048" y="179" fill="#4338CA" font-size="10.5">DSP / Bench logs</text>

    <!-- 7. RELEASE / RETRO -->
    <rect x="1156" y="82" width="176" height="114" rx="10" fill="#FFFFFF" stroke="#0F172A" stroke-width="2.2"/>
    <rect x="1156" y="82" width="176" height="32" rx="10" fill="#0F172A"/>
    <rect x="1156" y="102" width="176" height="12" fill="#0F172A"/>
    <text x="1244" y="103" font-size="12" font-weight="700" fill="#FFFFFF">7. RELEASE / RETRO</text>
    <text x="1244" y="138" fill="#0F172A" font-weight="600">Tag v0.0.x / .docx</text>
    <text x="1244" y="159" fill="#475569">Test piano cơ thật</text>
    <text x="1244" y="179" fill="#B45309" font-size="10.5">gen-changelog + validation log</text>
  </g>

  <!-- Forward arrows -->
  <line x1="188" y1="139" x2="214" y2="139" stroke="#475569" stroke-width="2.2" marker-end="url(#loopArr)"/>
  <line x1="376" y1="139" x2="402" y2="139" stroke="#475569" stroke-width="2.2" marker-end="url(#loopArr)"/>
  <line x1="564" y1="139" x2="590" y2="139" stroke="#475569" stroke-width="2.2" marker-end="url(#loopArr)"/>
  <line x1="752" y1="139" x2="778" y2="139" stroke="#475569" stroke-width="2.2" marker-end="url(#loopArr)"/>
  <line x1="940" y1="139" x2="966" y2="139" stroke="#475569" stroke-width="2.2" marker-end="url(#loopArr)"/>
  <line x1="1128" y1="139" x2="1154" y2="139" stroke="#475569" stroke-width="2.2" marker-end="url(#loopArr)"/>

  <!-- Continuous feedback loop arrow back to 1. PLAN -->
  <path d="M 1244 196 L 1244 252 L 108 252 L 108 200" fill="none" stroke="#2563EB" stroke-width="2.6" stroke-dasharray="8,5" marker-end="url(#loopBack)"/>
  <rect x="480" y="236" width="400" height="30" rx="15" fill="#EFF6FF" stroke="#93C5FD" stroke-width="1.5"/>
  <text x="680" y="256" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1E40AF">
    Vòng lặp cải tiến liên tục (Retro → chọn task nhỏ kế tiếp)
  </text>

  <text x="680" y="292" text-anchor="middle" font-size="10.8" fill="#64748B">
    Khi làm offline không push GitHub: Bước 4 (just verify-pr) đóng vai trò Local CI Gate thay thế tạm thời.
  </text>
</svg>'''
    svg_path.write_text(svg, encoding="utf-8")


def prepare_markdown(arch_png: Path, roadmap_png: Path, loop_png: Path, out_md: Path):
    text = SRC_MD.read_text(encoding="utf-8")

    # Strip the top H1 title (we put a designed Cover Page instead)
    text = re.sub(r"^# KEYLUME[^\n]*\n+", "", text, count=1)

    # Replace all 3 Mermaid blocks with crisp PNG images (in reverse index order)
    mermaid_blocks = list(re.finditer(r"```mermaid\n.*?```", text, flags=re.DOTALL))
    assert len(mermaid_blocks) == 3, f"Expected 3 mermaid blocks, found {len(mermaid_blocks)}"
    replacements = [
        (mermaid_blocks[2], f"\n![Chu trình tuần hoàn Solo CI/CD 7 bước]({loop_png}){{width=16.8cm}}\n"),
        (mermaid_blocks[1], f"\n![Lộ trình phát triển 6 Phase của Keylume]({roadmap_png}){{width=16.8cm}}\n"),
        (mermaid_blocks[0], f"\n![Sơ đồ kiến trúc tổng thể Keylume]({arch_png}){{width=16.8cm}}\n"),
    ]
    for blk, repl in replacements:
        text = text[: blk.start()] + repl + text[blk.end() :]

    # Replace code fence languages pandoc skylighting might not recognize cleanly
    text = text.replace("```fish\n", "```bash\n").replace("```just\n", "```makefile\n")

    # Put clean heading before the Document Control table on page 2
    text = "## Thông tin kiểm soát tài liệu\n\n" + text

    # Insert page break right before "## 0 " (ISO 2145 numbering, no trailing dot)
    # so the TOC sits cleanly on its own page(s)
    text = text.replace("\n## 0 ", "\n```{=openxml}\n<w:p><w:r><w:br w:type=\"page\"/></w:r></w:p>\n```\n\n## 0 ", 1)

    out_md.write_text(text, encoding="utf-8")


def el(tag, attrib=None, parent=None, text=None, nsmap=None):
    node = etree.Element(tag, attrib or {}, nsmap=nsmap)
    if text is not None:
        node.text = text
    if parent is not None:
        parent.append(node)
    return node


def build_reference_docx(ref_docx: Path):
    raw_ref = ref_docx.with_suffix(".raw.docx")
    data = subprocess.check_output(["pandoc", "--print-default-data-file", "reference.docx"])
    raw_ref.write_bytes(data)

    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        with zipfile.ZipFile(raw_ref, "r") as zf:
            zf.extractall(tdir)

        styles_path = tdir / "word" / "styles.xml"
        tree = etree.parse(str(styles_path))
        root = tree.getroot()

        # Set default fonts to Noto Sans / JetBrains Mono
        doc_defaults = root.find(f"{W}docDefaults")
        if doc_defaults is not None:
            rfonts = doc_defaults.find(f".//{W}rFonts")
            if rfonts is not None:
                for attr in ["ascii", "hAnsi", "cs", "eastAsia"]:
                    rfonts.set(f"{W}{attr}", "Noto Sans")
                for attr in ["asciiTheme", "hAnsiTheme", "cstheme", "eastAsiaTheme"]:
                    if f"{W}{attr}" in rfonts.attrib:
                        del rfonts.attrib[f"{W}{attr}"]
            for sz_tag in ["sz", "szCs"]:
                s = doc_defaults.find(f".//{W}{sz_tag}")
                if s is not None:
                    s.set(f"{W}val", "19")  # 9.5 pt

        def style_node(style_id):
            return root.find(f"{W}style[@{W}styleId='{style_id}']")

        def set_rpr(st, font=None, size_half=None, bold=None, italic=None, color=None, shade=None):
            if st is None:
                return
            rpr = st.find(f"{W}rPr")
            if rpr is None:
                rpr = el(f"{W}rPr", parent=st)
            if font:
                rf = rpr.find(f"{W}rFonts")
                if rf is None:
                    rf = el(f"{W}rFonts", parent=rpr)
                for attr in ["ascii", "hAnsi", "cs", "eastAsia"]:
                    rf.set(f"{W}{attr}", font)
                for attr in ["asciiTheme", "hAnsiTheme", "cstheme", "eastAsiaTheme"]:
                    if f"{W}{attr}" in rf.attrib:
                        del rf.attrib[f"{W}{attr}"]
            if size_half is not None:
                for tag in ["sz", "szCs"]:
                    n = rpr.find(f"{W}{tag}")
                    if n is None:
                        n = el(f"{W}{tag}", parent=rpr)
                    n.set(f"{W}val", str(size_half))
            if bold is not None:
                for tag in ["b", "bCs"]:
                    old = rpr.find(f"{W}{tag}")
                    if bold and old is None:
                        el(f"{W}{tag}", parent=rpr)
                    elif not bold and old is not None:
                        rpr.remove(old)
            if italic is not None:
                for tag in ["i", "iCs"]:
                    old = rpr.find(f"{W}{tag}")
                    if italic and old is None:
                        el(f"{W}{tag}", parent=rpr)
                    elif not italic and old is not None:
                        rpr.remove(old)
            if color:
                c = rpr.find(f"{W}color")
                if c is None:
                    c = el(f"{W}color", parent=rpr)
                c.set(f"{W}val", color)
                if f"{W}themeColor" in c.attrib:
                    del c.attrib[f"{W}themeColor"]
            if shade:
                sh = rpr.find(f"{W}shd")
                if sh is None:
                    sh = el(f"{W}shd", parent=rpr)
                sh.set(f"{W}val", "clear")
                sh.set(f"{W}color", "auto")
                sh.set(f"{W}fill", shade)

        def set_ppr(st, before=None, after=None, line=None, keep_next=False, pbdr=None, shd=None, ind_left=None, ind_right=None):
            if st is None:
                return
            ppr = st.find(f"{W}pPr")
            if ppr is None:
                ppr = el(f"{W}pPr", parent=st)
            if before is not None or after is not None or line is not None:
                sp = ppr.find(f"{W}spacing")
                if sp is None:
                    sp = el(f"{W}spacing", parent=ppr)
                if before is not None:
                    sp.set(f"{W}before", str(before))
                if after is not None:
                    sp.set(f"{W}after", str(after))
                if line is not None:
                    sp.set(f"{W}line", str(line))
                    sp.set(f"{W}lineRule", "auto")
            if keep_next and ppr.find(f"{W}keepNext") is None:
                el(f"{W}keepNext", parent=ppr)
            if pbdr:
                old = ppr.find(f"{W}pBdr")
                if old is not None:
                    ppr.remove(old)
                bdr = el(f"{W}pBdr", parent=ppr)
                for side, cfg in pbdr.items():
                    el(f"{W}{side}", cfg, parent=bdr)
            if shd:
                old = ppr.find(f"{W}shd")
                if old is not None:
                    ppr.remove(old)
                el(f"{W}shd", {f"{W}val": "clear", f"{W}color": "auto", f"{W}fill": shd}, parent=ppr)
            if ind_left is not None or ind_right is not None:
                ind = ppr.find(f"{W}ind")
                if ind is None:
                    ind = el(f"{W}ind", parent=ppr)
                if ind_left is not None:
                    ind.set(f"{W}left", str(ind_left))
                if ind_right is not None:
                    ind.set(f"{W}right", str(ind_right))

        set_rpr(style_node("Normal"), font="Noto Sans", size_half=19, color="1E293B")
        set_ppr(style_node("Normal"), before=0, after=90, line=290)

        set_rpr(style_node("BodyText"), font="Noto Sans", size_half=19, color="1E293B")
        set_ppr(style_node("BodyText"), before=0, after=90, line=290)

        set_rpr(style_node("FirstParagraph"), font="Noto Sans", size_half=19, color="1E293B")
        set_ppr(style_node("FirstParagraph"), before=0, after=90, line=290)

        set_rpr(style_node("Compact"), font="Noto Sans", size_half=18, color="1E293B")
        set_ppr(style_node("Compact"), before=20, after=45, line=270)

        set_rpr(style_node("Heading1"), font="Noto Sans", size_half=30, bold=True, color="0F172A")
        set_ppr(
            style_node("Heading1"), before=300, after=120, line=260, keep_next=True,
            pbdr={"bottom": {f"{W}val": "single", f"{W}sz": "12", f"{W}space": "4", f"{W}color": "2563EB"}}
        )

        set_rpr(style_node("Heading2"), font="Noto Sans", size_half=24, bold=True, color="1E40AF")
        set_ppr(style_node("Heading2"), before=220, after=80, line=255, keep_next=True)

        set_rpr(style_node("Heading3"), font="Noto Sans", size_half=21, bold=True, color="334155")
        set_ppr(style_node("Heading3"), before=160, after=60, line=250, keep_next=True)

        set_rpr(style_node("TOCHeading"), font="Noto Sans", size_half=28, bold=True, color="0F172A")
        set_ppr(
            style_node("TOCHeading"), before=240, after=140, keep_next=True,
            pbdr={"bottom": {f"{W}val": "single", f"{W}sz": "12", f"{W}space": "4", f"{W}color": "2563EB"}}
        )

        set_rpr(style_node("BlockText"), font="Noto Sans", size_half=18, italic=False, color="1E3A8A")
        set_ppr(
            style_node("BlockText"), before=120, after=120, line=275, shd="EFF6FF", ind_left=200, ind_right=160,
            pbdr={
                "left": {f"{W}val": "single", f"{W}sz": "24", f"{W}space": "10", f"{W}color": "2563EB"},
                "top": {f"{W}val": "single", f"{W}sz": "4", f"{W}space": "6", f"{W}color": "DBEAFE"},
                "bottom": {f"{W}val": "single", f"{W}sz": "4", f"{W}space": "6", f"{W}color": "DBEAFE"},
                "right": {f"{W}val": "single", f"{W}sz": "4", f"{W}space": "8", f"{W}color": "DBEAFE"},
            }
        )

        set_rpr(style_node("SourceCode"), font="JetBrains Mono", size_half=15, color="0F172A")
        set_ppr(
            style_node("SourceCode"), before=100, after=120, line=240, shd="F1F5F9", ind_left=120, ind_right=100,
            pbdr={
                "left": {f"{W}val": "single", f"{W}sz": "18", f"{W}space": "8", f"{W}color": "3B82F6"},
                "top": {f"{W}val": "single", f"{W}sz": "4", f"{W}space": "6", f"{W}color": "CBD5E1"},
                "bottom": {f"{W}val": "single", f"{W}sz": "4", f"{W}space": "6", f"{W}color": "CBD5E1"},
                "right": {f"{W}val": "single", f"{W}sz": "4", f"{W}space": "6", f"{W}color": "CBD5E1"},
            }
        )

        set_rpr(style_node("VerbatimChar"), font="JetBrains Mono", size_half=16, color="0F172A", shade="EEF2F6")
        set_rpr(style_node("Hyperlink"), font="Noto Sans", color="2563EB")
        set_rpr(style_node("ImageCaption"), font="Noto Sans", size_half=17, italic=True, color="475569")
        set_rpr(style_node("Caption"), font="Noto Sans", size_half=17, italic=True, color="475569")

        tree.write(str(styles_path), xml_declaration=True, encoding="UTF-8", standalone=True)

        # Ensure A4 page size & clean margins on default sectPr
        doc_path = tdir / "word" / "document.xml"
        dtree = etree.parse(str(doc_path))
        sect = dtree.find(f".//{W}sectPr")
        if sect is not None:
            pgSz = sect.find(f"{W}pgSz")
            if pgSz is None:
                pgSz = el(f"{W}pgSz", parent=sect)
            pgSz.set(f"{W}w", "11906")
            pgSz.set(f"{W}h", "16838")
            pgMar = sect.find(f"{W}pgMar")
            if pgMar is None:
                pgMar = el(f"{W}pgMar", parent=sect)
            pgMar.set(f"{W}top", "1080")
            pgMar.set(f"{W}bottom", "1020")
            pgMar.set(f"{W}left", "1020")
            pgMar.set(f"{W}right", "1020")
            pgMar.set(f"{W}header", "460")
            pgMar.set(f"{W}footer", "460")
            pgMar.set(f"{W}gutter", "0")
        dtree.write(str(doc_path), xml_declaration=True, encoding="UTF-8", standalone=True)

        with zipfile.ZipFile(ref_docx, "w", zipfile.ZIP_DEFLATED) as zf:
            for p in tdir.rglob("*"):
                if p.is_file():
                    zf.write(p, p.relative_to(tdir))


def make_run(text, size_half=19, bold=False, italic=False, color="1E293B", font="Noto Sans", shade=None):
    r = el(f"{W}r")
    rpr = el(f"{W}rPr", parent=r)
    el(f"{W}rFonts", {f"{W}ascii": font, f"{W}hAnsi": font, f"{W}cs": font, f"{W}eastAsia": font}, parent=rpr)
    el(f"{W}sz", {f"{W}val": str(size_half)}, parent=rpr)
    el(f"{W}szCs", {f"{W}val": str(size_half)}, parent=rpr)
    if bold:
        el(f"{W}b", parent=rpr)
        el(f"{W}bCs", parent=rpr)
    if italic:
        el(f"{W}i", parent=rpr)
    el(f"{W}color", {f"{W}val": color}, parent=rpr)
    if shade:
        el(f"{W}shd", {f"{W}val": "clear", f"{W}color": "auto", f"{W}fill": shade}, parent=rpr)
    t = el(f"{W}t", parent=r, text=text)
    if text.startswith(" ") or text.endswith(" "):
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    return r


def make_field_run(instr_text, size_half=16, color="64748B"):
    nodes = []
    r1 = el(f"{W}r")
    rpr1 = el(f"{W}rPr", parent=r1)
    el(f"{W}rFonts", {f"{W}ascii": "Noto Sans", f"{W}hAnsi": "Noto Sans"}, parent=rpr1)
    el(f"{W}sz", {f"{W}val": str(size_half)}, parent=rpr1)
    el(f"{W}color", {f"{W}val": color}, parent=rpr1)
    el(f"{W}fldChar", {f"{W}fldCharType": "begin"}, parent=r1)
    nodes.append(r1)

    r2 = el(f"{W}r")
    el(f"{W}instrText", {"{http://www.w3.org/XML/1998/namespace}space": "preserve"}, parent=r2, text=f" {instr_text} ")
    nodes.append(r2)

    r3 = el(f"{W}r")
    el(f"{W}fldChar", {f"{W}fldCharType": "separate"}, parent=r3)
    nodes.append(r3)

    nodes.append(make_run("1", size_half=size_half, color=color))

    r4 = el(f"{W}r")
    el(f"{W}fldChar", {f"{W}fldCharType": "end"}, parent=r4)
    nodes.append(r4)
    return nodes


def make_image_para(rel_id, cx_emu, cy_emu, docpr_id=9001, space_before=0, space_after=180):
    p = el(f"{W}p")
    ppr = el(f"{W}pPr", parent=p)
    el(f"{W}jc", {f"{W}val": "center"}, parent=ppr)
    el(f"{W}spacing", {f"{W}before": str(space_before), f"{W}after": str(space_after)}, parent=ppr)
    r = el(f"{W}r", parent=p)
    drawing = el(f"{W}drawing", parent=r)
    inline = el(f"{WP}inline", {"distT": "0", "distB": "0", "distL": "0", "distR": "0"}, parent=drawing)
    el(f"{WP}extent", {"cx": str(cx_emu), "cy": str(cy_emu)}, parent=inline)
    el(f"{WP}docPr", {"id": str(docpr_id), "name": f"CoverImage{docpr_id}"}, parent=inline)
    graphic = el(f"{A}graphic", parent=inline)
    gdata = el(f"{A}graphicData", {"uri": PIC_NS}, parent=graphic)
    pic = el(f"{PIC}pic", parent=gdata)
    nv = el(f"{PIC}nvPicPr", parent=pic)
    el(f"{PIC}cNvPr", {"id": "0", "name": "keylume_cover_emblem.png"}, parent=nv)
    el(f"{PIC}cNvPicPr", parent=nv)
    bf = el(f"{PIC}blipFill", parent=pic)
    el(f"{A}blip", {f"{R}embed": rel_id}, parent=bf)
    stretch = el(f"{A}stretch", parent=bf)
    el(f"{A}fillRect", parent=stretch)
    sp = el(f"{PIC}spPr", parent=pic)
    xfrm = el(f"{A}xfrm", parent=sp)
    el(f"{A}off", {"x": "0", "y": "0"}, parent=xfrm)
    el(f"{A}ext", {"cx": str(cx_emu), "cy": str(cy_emu)}, parent=xfrm)
    prst = el(f"{A}prstGeom", {"prst": "rect"}, parent=sp)
    el(f"{A}avLst", parent=prst)
    return p


def style_table(tbl):
    tbl_pr = tbl.find(f"{W}tblPr")
    if tbl_pr is None:
        tbl_pr = el(f"{W}tblPr")
        tbl.insert(0, tbl_pr)
    for tag in ["tblW", "tblBorders", "tblCellMar", "tblLook"]:
        old = tbl_pr.find(f"{W}{tag}")
        if old is not None:
            tbl_pr.remove(old)

    el(f"{W}tblW", {f"{W}w": "5000", f"{W}type": "pct"}, parent=tbl_pr)
    bdr = el(f"{W}tblBorders", parent=tbl_pr)
    el(f"{W}top", {f"{W}val": "single", f"{W}sz": "8", f"{W}space": "0", f"{W}color": "0F172A"}, parent=bdr)
    el(f"{W}bottom", {f"{W}val": "single", f"{W}sz": "8", f"{W}space": "0", f"{W}color": "0F172A"}, parent=bdr)
    el(f"{W}left", {f"{W}val": "none"}, parent=bdr)
    el(f"{W}right", {f"{W}val": "none"}, parent=bdr)
    el(f"{W}insideH", {f"{W}val": "single", f"{W}sz": "4", f"{W}space": "0", f"{W}color": "CBD5E1"}, parent=bdr)
    el(f"{W}insideV", {f"{W}val": "none"}, parent=bdr)

    mar = el(f"{W}tblCellMar", parent=tbl_pr)
    el(f"{W}top", {f"{W}w": "95", f"{W}type": "dxa"}, parent=mar)
    el(f"{W}bottom", {f"{W}w": "95", f"{W}type": "dxa"}, parent=mar)
    el(f"{W}left", {f"{W}w": "120", f"{W}type": "dxa"}, parent=mar)
    el(f"{W}right", {f"{W}w": "120", f"{W}type": "dxa"}, parent=mar)

    rows = tbl.findall(f"{W}tr")
    for r_idx, tr in enumerate(rows):
        tr_pr = tr.find(f"{W}trPr")
        if tr_pr is None:
            tr_pr = el(f"{W}trPr")
            tr.insert(0, tr_pr)
        if tr_pr.find(f"{W}cantSplit") is None:
            el(f"{W}cantSplit", parent=tr_pr)
        if r_idx == 0:
            if tr_pr.find(f"{W}tblHeader") is None:
                el(f"{W}tblHeader", parent=tr_pr)
            for tc in tr.findall(f"{W}tc"):
                tc_pr = tc.find(f"{W}tcPr")
                if tc_pr is None:
                    tc_pr = el(f"{W}tcPr")
                    tc.insert(0, tc_pr)
                old_sh = tc_pr.find(f"{W}shd")
                if old_sh is not None:
                    tc_pr.remove(old_sh)
                el(f"{W}shd", {f"{W}val": "clear", f"{W}color": "auto", f"{W}fill": "0F172A"}, parent=tc_pr)
                for p in tc.findall(f"{W}p"):
                    ppr = p.find(f"{W}pPr")
                    if ppr is None:
                        ppr = el(f"{W}pPr")
                        p.insert(0, ppr)
                    sp = ppr.find(f"{W}spacing")
                    if sp is None:
                        sp = el(f"{W}spacing", parent=ppr)
                    sp.set(f"{W}before", "20")
                    sp.set(f"{W}after", "20")
                    sp.set(f"{W}line", "240")
                    for run in p.findall(f".//{W}r"):
                        rpr = run.find(f"{W}rPr")
                        if rpr is None:
                            rpr = el(f"{W}rPr")
                            run.insert(0, rpr)
                        c = rpr.find(f"{W}color")
                        if c is None:
                            c = el(f"{W}color", parent=rpr)
                        c.set(f"{W}val", "FFFFFF")
                        if rpr.find(f"{W}b") is None:
                            el(f"{W}b", parent=rpr)
                        for sz in ["sz", "szCs"]:
                            n = rpr.find(f"{W}{sz}")
                            if n is None:
                                n = el(f"{W}{sz}", parent=rpr)
                            n.set(f"{W}val", "17")
        else:
            fill = "F8FAFC" if r_idx % 2 == 0 else "FFFFFF"
            for tc in tr.findall(f"{W}tc"):
                tc_pr = tc.find(f"{W}tcPr")
                if tc_pr is None:
                    tc_pr = el(f"{W}tcPr")
                    tc.insert(0, tc_pr)
                old_sh = tc_pr.find(f"{W}shd")
                if old_sh is not None:
                    tc_pr.remove(old_sh)
                el(f"{W}shd", {f"{W}val": "clear", f"{W}color": "auto", f"{W}fill": fill}, parent=tc_pr)
                for p in tc.findall(f"{W}p"):
                    ppr = p.find(f"{W}pPr")
                    if ppr is None:
                        ppr = el(f"{W}pPr")
                        p.insert(0, ppr)
                    sp = ppr.find(f"{W}spacing")
                    if sp is None:
                        sp = el(f"{W}spacing", parent=ppr)
                    sp.set(f"{W}before", "18")
                    sp.set(f"{W}after", "18")
                    sp.set(f"{W}line", "250")
                    for run in p.findall(f".//{W}r"):
                        rpr = run.find(f"{W}rPr")
                        if rpr is None:
                            rpr = el(f"{W}rPr")
                            run.insert(0, rpr)
                        rf = rpr.find(f"{W}rFonts")
                        is_mono = rf is not None and "Mono" in (rf.get(f"{W}ascii") or "")
                        val = "15" if is_mono else "17"
                        for sz in ["sz", "szCs"]:
                            n = rpr.find(f"{W}{sz}")
                            if n is None:
                                n = el(f"{W}{sz}", parent=rpr)
                            n.set(f"{W}val", val)


def build_cover_nodes(emblem_rel_id: str):
    """Build executive cover page XML elements ending with a section break (no header/footer on cover)."""
    nodes = []

    # Top thin navy accent rule spacer
    p_top = el(f"{W}p")
    ppr = el(f"{W}pPr", parent=p_top)
    el(f"{W}spacing", {f"{W}before": "0", f"{W}after": "140"}, parent=ppr)
    el(f"{W}jc", {f"{W}val": "both"}, parent=ppr)
    p_top.append(make_run("KEYLUME PROJECT", size_half=17, bold=True, color="2563EB"))
    p_top.append(make_run("   •   TÀI LIỆU KỸ THUẬT & LỘ TRÌNH DÀI HẠN", size_half=16, bold=True, color="64748B"))
    nodes.append(p_top)

    # Full-width emblem hero banner (17.2 cm wide x 6.59 cm tall)
    nodes.append(make_image_para(emblem_rel_id, cx_emu=6192000, cy_emu=2373600, docpr_id=9001, space_before=80, space_after=480))

    # Version pill badge table (left-aligned sleek pill)
    badge = el(f"{W}tbl")
    bpr = el(f"{W}tblPr", parent=badge)
    el(f"{W}tblW", {f"{W}w": "3100", f"{W}type": "dxa"}, parent=bpr)
    bbdr = el(f"{W}tblBorders", parent=bpr)
    for side in ["top", "bottom", "left", "right", "insideH", "insideV"]:
        el(f"{W}{side}", {f"{W}val": "none"}, parent=bbdr)
    tr = el(f"{W}tr", parent=badge)
    tc = el(f"{W}tc", parent=tr)
    tcpr = el(f"{W}tcPr", parent=tc)
    el(f"{W}shd", {f"{W}val": "clear", f"{W}color": "auto", f"{W}fill": "EFF6FF"}, parent=tcpr)
    tmar = el(f"{W}tcMar", parent=tcpr)
    for side, w in [("top", "80"), ("bottom", "80"), ("left", "160"), ("right", "160")]:
        el(f"{W}{side}", {f"{W}w": w, f"{W}type": "dxa"}, parent=tmar)
    bp = el(f"{W}p", parent=tc)
    bppr = el(f"{W}pPr", parent=bp)
    el(f"{W}spacing", {f"{W}before": "0", f"{W}after": "0"}, parent=bppr)
    bp.append(make_run(f"●  PHIÊN BẢN  {VERSION}   •   BASELINE", size_half=17, bold=True, color="1D4ED8"))
    nodes.append(badge)

    # Huge Title
    p_title = el(f"{W}p")
    tppr = el(f"{W}pPr", parent=p_title)
    el(f"{W}spacing", {f"{W}before": "260", f"{W}after": "80", f"{W}line": "240"}, parent=tppr)
    p_title.append(make_run("KEYLUME", size_half=84, bold=True, color="0F172A"))
    nodes.append(p_title)

    # Subtitle
    p_sub = el(f"{W}p")
    sppr = el(f"{W}pPr", parent=p_sub)
    el(f"{W}spacing", {f"{W}before": "0", f"{W}after": "180", f"{W}line": "300"}, parent=sppr)
    p_sub.append(make_run("Kế hoạch Dài hạn & Đặc tả Nền tảng", size_half=38, bold=True, color="1E40AF"))
    nodes.append(p_sub)

    # Description line with accent bottom border
    p_desc = el(f"{W}p")
    dppr = el(f"{W}pPr", parent=p_desc)
    el(f"{W}spacing", {f"{W}before": "0", f"{W}after": "680", f"{W}line": "310"}, parent=dppr)
    pbdr = el(f"{W}pBdr", parent=dppr)
    el(f"{W}bottom", {f"{W}val": "single", f"{W}sz": "18", f"{W}space": "16", f"{W}color": "F59E0B"}, parent=pbdr)
    p_desc.append(make_run(
        "Ứng dụng học Piano cơ, nhận diện nốt & hợp âm thời gian thực, "
        "phân tích Sheet Music / MIDI trực quan và luyện tập theo từng nhịp — "
        "xây dựng hoàn toàn bằng 100% Rust (Web Offline PWA → Android).",
        size_half=22, color="475569"
    ))
    nodes.append(p_desc)

    # Metadata Card Table
    meta = el(f"{W}tbl")
    mpr = el(f"{W}tblPr", parent=meta)
    el(f"{W}tblW", {f"{W}w": "5000", f"{W}type": "pct"}, parent=mpr)
    mbdr = el(f"{W}tblBorders", parent=mpr)
    el(f"{W}top", {f"{W}val": "single", f"{W}sz": "8", f"{W}space": "0", f"{W}color": "0F172A"}, parent=mbdr)
    el(f"{W}bottom", {f"{W}val": "single", f"{W}sz": "8", f"{W}space": "0", f"{W}color": "0F172A"}, parent=mbdr)
    el(f"{W}left", {f"{W}val": "none"}, parent=mbdr)
    el(f"{W}right", {f"{W}val": "none"}, parent=mbdr)
    el(f"{W}insideH", {f"{W}val": "single", f"{W}sz": "4", f"{W}space": "0", f"{W}color": "E2E8F0"}, parent=mbdr)
    el(f"{W}insideV", {f"{W}val": "none"}, parent=mbdr)
    mmar = el(f"{W}tblCellMar", parent=mpr)
    for side, w in [("top", "105"), ("bottom", "105"), ("left", "140"), ("right", "140")]:
        el(f"{W}{side}", {f"{W}w": w, f"{W}type": "dxa"}, parent=mmar)

    meta_rows = [
        ("Mã tài liệu", "KEYLUME-DOC-PLAN-001"),
        ("Phiên bản", f"{VERSION}  (Chính sách tăng chậm: v0.0.1 → v0.0.1.1 → v0.0.2 → ...)"),
        ("Trạng thái", "Baseline — Sẵn sàng khởi động Phase 0"),
        ("Đàn mục tiêu", "Piano cơ (Acoustic Piano — Microphone-first)"),
        ("Chiến lược nền tảng", "100% Rust · Web Offline PWA (Dioxus) → Android (cpal AAudio)"),
        ("Môi trường phát triển", "CachyOS Linux (fish) · Ubuntu/Debian (bash)"),
        ("Nguồn chuẩn (SoT)", "docs/dev/00-master-plan.md"),
        ("Ngày phát hành", "26 / 12 / 2026"),
    ]
    for i, (k, v) in enumerate(meta_rows):
        row = el(f"{W}tr", parent=meta)
        bg = "F8FAFC" if i % 2 == 0 else "FFFFFF"
        c1 = el(f"{W}tc", parent=row)
        c1pr = el(f"{W}tcPr", parent=c1)
        el(f"{W}tcW", {f"{W}w": "1700", f"{W}type": "pct"}, parent=c1pr)
        el(f"{W}shd", {f"{W}val": "clear", f"{W}color": "auto", f"{W}fill": bg}, parent=c1pr)
        pk = el(f"{W}p", parent=c1)
        el(f"{W}spacing", {f"{W}before": "0", f"{W}after": "0"}, parent=el(f"{W}pPr", parent=pk))
        pk.append(make_run(k, size_half=18, bold=True, color="0F172A"))

        c2 = el(f"{W}tc", parent=row)
        c2pr = el(f"{W}tcPr", parent=c2)
        el(f"{W}tcW", {f"{W}w": "3300", f"{W}type": "pct"}, parent=c2pr)
        el(f"{W}shd", {f"{W}val": "clear", f"{W}color": "auto", f"{W}fill": bg}, parent=c2pr)
        pv = el(f"{W}p", parent=c2)
        el(f"{W}spacing", {f"{W}before": "0", f"{W}after": "0"}, parent=el(f"{W}pPr", parent=pv))
        pv.append(make_run(v, size_half=18, color="334155"))
    nodes.append(meta)

    # Bottom footer caption on cover
    p_bot = el(f"{W}p")
    bot_ppr = el(f"{W}pPr", parent=p_bot)
    el(f"{W}spacing", {f"{W}before": "860", f"{W}after": "0"}, parent=bot_ppr)
    el(f"{W}jc", {f"{W}val": "center"}, parent=bot_ppr)
    p_bot.append(make_run(
        "100% On-Device  •  Zero Cloud Tracking  •  MIT OR Apache-2.0  •  /home/richardmelvin52/PROJECTS/Keylume",
        size_half=15, color="64748B"
    ))
    nodes.append(p_bot)

    # Section break paragraph (ends Cover section with NO header/footer)
    p_brk = el(f"{W}p")
    brk_ppr = el(f"{W}pPr", parent=p_brk)
    sect_cover = el(f"{W}sectPr", parent=brk_ppr)
    el(f"{W}type", {f"{W}val": "nextPage"}, parent=sect_cover)
    el(f"{W}pgSz", {f"{W}w": "11906", f"{W}h": "16838"}, parent=sect_cover)
    el(f"{W}pgMar", {f"{W}top": "900", f"{W}bottom": "800", f"{W}left": "1020", f"{W}right": "1020", f"{W}header": "300", f"{W}footer": "300", f"{W}gutter": "0"}, parent=sect_cover)
    nodes.append(p_brk)

    return nodes


def create_header_xml():
    hdr = el(f"{W}hdr", nsmap={"w": W_NS})
    p = el(f"{W}p", parent=hdr)
    ppr = el(f"{W}pPr", parent=p)
    el(f"{W}spacing", {f"{W}before": "0", f"{W}after": "60"}, parent=ppr)
    pbdr = el(f"{W}pBdr", parent=ppr)
    el(f"{W}bottom", {f"{W}val": "single", f"{W}sz": "6", f"{W}space": "4", f"{W}color": "CBD5E1"}, parent=pbdr)
    tabs = el(f"{W}tabs", parent=ppr)
    el(f"{W}tab", {f"{W}val": "right", f"{W}pos": "9866"}, parent=tabs)
    p.append(make_run("KEYLUME — Kế hoạch dài hạn", size_half=16, bold=True, color="64748B"))
    el(f"{W}tab", parent=el(f"{W}r", parent=p))
    p.append(make_run(VERSION, size_half=16, bold=True, color="64748B"))
    return etree.tostring(hdr, xml_declaration=True, encoding="UTF-8", standalone=True)


def create_footer_xml():
    ftr = el(f"{W}ftr", nsmap={"w": W_NS})
    p = el(f"{W}p", parent=ftr)
    ppr = el(f"{W}pPr", parent=p)
    el(f"{W}spacing", {f"{W}before": "60", f"{W}after": "0"}, parent=ppr)
    pbdr = el(f"{W}pBdr", parent=ppr)
    el(f"{W}top", {f"{W}val": "single", f"{W}sz": "6", f"{W}space": "4", f"{W}color": "CBD5E1"}, parent=pbdr)
    tabs = el(f"{W}tabs", parent=ppr)
    el(f"{W}tab", {f"{W}val": "right", f"{W}pos": "9866"}, parent=tabs)
    p.append(make_run("KEYLUME-DOC-PLAN-001", size_half=15, color="64748B"))
    el(f"{W}tab", parent=el(f"{W}r", parent=p))
    p.append(make_run("Trang ", size_half=15, color="64748B"))
    for node in make_field_run("PAGE", size_half=15, color="0F172A"):
        p.append(node)
    p.append(make_run(" / ", size_half=15, color="64748B"))
    for node in make_field_run("NUMPAGES", size_half=15, color="64748B"):
        p.append(node)
    return etree.tostring(ftr, xml_declaration=True, encoding="UTF-8", standalone=True)


def build_clickable_toc(body):
    """Replace pandoc's empty TOC field with pre-populated, clickable TOC entries.

    Every entry uses a unique ASCII bookmark (_TocKeylume_NNN) on the target
    heading + an internal <w:hyperlink w:anchor="..."> + dot leader + PAGEREF.
    Works immediately in Word, LibreOffice, Google Docs and PDF export without F9.
    """
    toc_sdt = body.find(f"{W}sdt")
    if toc_sdt is None:
        raise RuntimeError("Pandoc TOC SDT not found in document.xml")
    toc_pos = list(body).index(toc_sdt)

    # Collect Heading1 / Heading2 paragraphs (after --shift-heading-level-by=-1)
    headings = []
    for p in body.findall(f"{W}p"):
        st = p.find(f".//{W}pStyle")
        if st is None or st.get(f"{W}val") not in ("Heading1", "Heading2"):
            continue
        txt = "".join(t.text or "" for t in p.findall(f".//{W}t")).strip()
        if txt:
            headings.append((st.get(f"{W}val"), txt, p))

    existing_ids = [
        int(b.get(f"{W}id")) for b in body.findall(f".//{W}bookmarkStart")
        if (b.get(f"{W}id") or "").isdigit()
    ]
    next_bm_id = max(existing_ids, default=0) + 100

    toc_nodes = []
    toc_title = el(f"{W}p")
    tt_ppr = el(f"{W}pPr", parent=toc_title)
    el(f"{W}pStyle", {f"{W}val": "TOCHeading"}, parent=tt_ppr)
    el(f"{W}spacing", {f"{W}before": "240", f"{W}after": "160"}, parent=tt_ppr)
    pbdr = el(f"{W}pBdr", parent=tt_ppr)
    el(f"{W}bottom", {f"{W}val": "single", f"{W}sz": "12", f"{W}space": "4", f"{W}color": "2563EB"}, parent=pbdr)
    toc_title.append(make_run("Mục lục", size_half=28, bold=True, color="0F172A"))
    toc_nodes.append(toc_title)

    for idx, (style, title, heading_p) in enumerate(headings, start=1):
        anchor = f"_TocKeylume_{idx:03d}"
        bm_id = str(next_bm_id)
        next_bm_id += 1

        # Attach bookmark directly around the target heading paragraph
        bm_start = el(f"{W}bookmarkStart", {f"{W}id": bm_id, f"{W}name": anchor})
        bm_end = el(f"{W}bookmarkEnd", {f"{W}id": bm_id})
        hp = list(body).index(heading_p)
        body.insert(hp, bm_start)
        body.insert(hp + 2, bm_end)

        is_h1 = style == "Heading1"
        p = el(f"{W}p")
        ppr = el(f"{W}pPr", parent=p)
        el(f"{W}spacing", {
            f"{W}before": "90" if is_h1 else "25",
            f"{W}after": "45" if is_h1 else "25",
            f"{W}line": "250",
        }, parent=ppr)
        if not is_h1:
            el(f"{W}ind", {f"{W}left": "340"}, parent=ppr)
        tabs = el(f"{W}tabs", parent=ppr)
        el(f"{W}tab", {f"{W}val": "right", f"{W}leader": "dot", f"{W}pos": "9866"}, parent=tabs)

        hl = el(f"{W}hyperlink", {f"{W}anchor": anchor, f"{W}history": "1"}, parent=p)
        hl.append(make_run(
            title,
            size_half=19 if is_h1 else 18,
            bold=is_h1,
            color="0F172A" if is_h1 else "334155",
            font="Noto Sans",
        ))
        tab_run = el(f"{W}r", parent=hl)
        el(f"{W}tab", parent=tab_run)
        for node in make_field_run(f"PAGEREF {anchor} \\h", size_half=18, color="64748B"):
            hl.append(node)
        toc_nodes.append(p)

    # Replace the original SDT with our pre-populated TOC paragraphs
    body.remove(toc_sdt)
    for offset, node in enumerate(toc_nodes):
        body.insert(toc_pos + offset, node)
    return len(headings)


def postprocess_docx(raw_docx: Path, final_docx: Path, emblem_png: Path):
    final_docx.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        with zipfile.ZipFile(raw_docx, "r") as zf:
            zf.extractall(tdir)

        # Copy cover emblem into word/media/
        media_dir = tdir / "word" / "media"
        media_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(emblem_png, media_dir / "keylume_cover_emblem.png")

        # Write header2.xml & footer2.xml (unique names so no conflict)
        (tdir / "word" / "header_kl.xml").write_bytes(create_header_xml())
        (tdir / "word" / "footer_kl.xml").write_bytes(create_footer_xml())

        # Register in [Content_Types].xml
        ct_path = tdir / "[Content_Types].xml"
        ct_tree = etree.parse(str(ct_path))
        ct_root = ct_tree.getroot()
        def add_override(part, ctype):
            if ct_root.find(f"{{{CT_NS}}}Override[@PartName='{part}']") is None:
                etree.SubElement(ct_root, f"{{{CT_NS}}}Override", {"PartName": part, "ContentType": ctype})
        if ct_root.find(f"{{{CT_NS}}}Default[@Extension='png']") is None:
            etree.SubElement(ct_root, f"{{{CT_NS}}}Default", {"Extension": "png", "ContentType": "image/png"})
        add_override("/word/header_kl.xml", "application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml")
        add_override("/word/footer_kl.xml", "application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml")
        ct_tree.write(str(ct_path), xml_declaration=True, encoding="UTF-8", standalone=True)

        # Register relationships in word/_rels/document.xml.rels
        rels_path = tdir / "word" / "_rels" / "document.xml.rels"
        rels_tree = etree.parse(str(rels_path))
        rels_root = rels_tree.getroot()
        existing_ids = {r.get("Id") for r in rels_root.findall(f"{{{REL_NS}}}Relationship")}
        def next_rid(prefix="rIdKl"):
            i = 1
            while f"{prefix}{i}" in existing_ids:
                i += 1
            rid = f"{prefix}{i}"
            existing_ids.add(rid)
            return rid

        emblem_rid = next_rid()
        hdr_rid = next_rid()
        ftr_rid = next_rid()

        etree.SubElement(rels_root, f"{{{REL_NS}}}Relationship", {
            "Id": emblem_rid,
            "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image",
            "Target": "media/keylume_cover_emblem.png",
        })
        etree.SubElement(rels_root, f"{{{REL_NS}}}Relationship", {
            "Id": hdr_rid,
            "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/header",
            "Target": "header_kl.xml",
        })
        etree.SubElement(rels_root, f"{{{REL_NS}}}Relationship", {
            "Id": ftr_rid,
            "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer",
            "Target": "footer_kl.xml",
        })
        rels_tree.write(str(rels_path), xml_declaration=True, encoding="UTF-8", standalone=True)

        # Edit word/document.xml
        doc_path = tdir / "word" / "document.xml"
        doc_tree = etree.parse(str(doc_path))
        doc_root = doc_tree.getroot()
        body = doc_root.find(f"{W}body")

        # Style all existing pandoc tables cleanly
        for tbl in body.findall(f"{W}tbl"):
            style_table(tbl)

        # Build pre-populated clickable TOC (ISO 2145 + KEYLUME-DOC-STD-010)
        toc_entries = build_clickable_toc(body)
        print(f"  TOC: {toc_entries} clickable entries with ASCII bookmarks + PAGEREF")

        # Insert cover page at very beginning of body
        cover_nodes = build_cover_nodes(emblem_rid)
        for idx, node in enumerate(cover_nodes):
            body.insert(idx, node)

        # Wire header/footer + clean A4 margins to final body section
        sect = body.find(f"{W}sectPr")
        if sect is not None:
            for tag in ["headerReference", "footerReference", "titlePg", "pgNumType"]:
                old = sect.find(f"{W}{tag}")
                if old is not None:
                    sect.remove(old)
            sect.insert(0, el(f"{W}footerReference", {f"{W}type": "default", f"{R}id": ftr_rid}))
            sect.insert(0, el(f"{W}headerReference", {f"{W}type": "default", f"{R}id": hdr_rid}))
            el(f"{W}pgNumType", {f"{W}start": "1"}, parent=sect)
            pgSz = sect.find(f"{W}pgSz")
            if pgSz is None:
                pgSz = el(f"{W}pgSz", parent=sect)
            pgSz.set(f"{W}w", "11906")
            pgSz.set(f"{W}h", "16838")
            pgMar = sect.find(f"{W}pgMar")
            if pgMar is None:
                pgMar = el(f"{W}pgMar", parent=sect)
            pgMar.set(f"{W}top", "1080")
            pgMar.set(f"{W}bottom", "1020")
            pgMar.set(f"{W}left", "1020")
            pgMar.set(f"{W}right", "1020")
            pgMar.set(f"{W}header", "460")
            pgMar.set(f"{W}footer", "460")

        doc_tree.write(str(doc_path), xml_declaration=True, encoding="UTF-8", standalone=True)

        # Enable automatic page-number field refresh on open
        settings_path = tdir / "word" / "settings.xml"
        if settings_path.exists():
            s_tree = etree.parse(str(settings_path))
            s_root = s_tree.getroot()
            uf = s_root.find(f"{W}updateFields")
            if uf is None:
                uf = el(f"{W}updateFields", parent=s_root)
            uf.set(f"{W}val", "true")
            s_tree.write(str(settings_path), xml_declaration=True, encoding="UTF-8", standalone=True)

        # Update core.xml metadata
        core_path = tdir / "docProps" / "core.xml"
        if core_path.exists():
            c_tree = etree.parse(str(core_path))
            c_root = c_tree.getroot()
            DC = "{http://purl.org/dc/elements/1.1/}"
            for tag, val in [
                (f"{DC}title", f"Keylume — Master Plan {VERSION}"),
                (f"{DC}subject", "Kế hoạch dài hạn 100% Rust (Web Offline PWA → Android, Acoustic Piano)"),
                (f"{DC}creator", "Keylume Project"),
                (f"{DC}description", f"KEYLUME-DOC-PLAN-001 {VERSION} Baseline"),
            ]:
                n = c_root.find(tag)
                if n is None:
                    n = etree.SubElement(c_root, tag)
                n.text = val
            c_tree.write(str(core_path), xml_declaration=True, encoding="UTF-8", standalone=True)

        with zipfile.ZipFile(final_docx, "w", zipfile.ZIP_DEFLATED) as zf:
            for p in tdir.rglob("*"):
                if p.is_file():
                    zf.write(p, p.relative_to(tdir))


def main():
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    emblem_svg = WORK_DIR / "cover_emblem.svg"
    emblem_png = WORK_DIR / "cover_emblem.png"
    arch_svg = WORK_DIR / "arch_diagram.svg"
    arch_png = WORK_DIR / "arch_diagram.png"
    rm_svg = WORK_DIR / "roadmap_diagram.svg"
    rm_png = WORK_DIR / "roadmap_diagram.png"
    loop_svg = WORK_DIR / "cicd_loop_diagram.svg"
    loop_png = WORK_DIR / "cicd_loop_diagram.png"
    md_tmp = WORK_DIR / "plan_for_docx.md"
    ref_docx = WORK_DIR / "reference.docx"
    raw_docx = WORK_DIR / "raw_pandoc.docx"

    make_svg_emblem(emblem_svg)
    make_svg_architecture(arch_svg)
    make_svg_roadmap(rm_svg)
    make_svg_cicd_loop(loop_svg)

    svg_to_png(emblem_svg, emblem_png, zoom=2.0)
    svg_to_png(arch_svg, arch_png, zoom=1.6)
    svg_to_png(rm_svg, rm_png, zoom=1.6)
    svg_to_png(loop_svg, loop_png, zoom=1.6)

    prepare_markdown(arch_png, rm_png, loop_png, md_tmp)
    build_reference_docx(ref_docx)

    subprocess.run(
        [
            "pandoc",
            str(md_tmp),
            "--from=markdown+lists_without_preceding_blankline+raw_attribute-implicit_header_references",
            "--to=docx",
            f"--reference-doc={ref_docx}",
            "--toc",
            "--toc-depth=2",
            "--shift-heading-level-by=-1",
            "-V", "toc-title=Mục lục",
            "--syntax-highlighting=pygments",
            "--resource-path=" + str(WORK_DIR),
            "-o", str(raw_docx),
        ],
        check=True,
    )

    postprocess_docx(raw_docx, OUT_DOCX, emblem_png)
    print(f"SUCCESS: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
