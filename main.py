#!/usr/bin/env python3
"""
DJ BOOKING WEBSITE - Single File Flask App
Full-featured DJ event booking platform with admin panel
"""

import os
import json
import uuid
import base64
import hashlib
import sys
import re
import time
import shutil
import signal
import socket
import platform
import subprocess
import threading
import urllib.request
from datetime import datetime
from functools import wraps

# Auto-install Flask if it is missing.
# If this fails because internet is off, run: python -m pip install flask
try:
    from flask import (Flask, render_template_string, request, jsonify,
                       session, redirect, url_for, send_from_directory)
    from werkzeug.utils import secure_filename
except ModuleNotFoundError:
    import subprocess
    import sys
    print("Flask not found. Installing Flask now...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "flask"])
    from flask import (Flask, render_template_string, request, jsonify,
                       session, redirect, url_for, send_from_directory)
    from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dj-neon-secret-2024")

UPLOAD_FOLDER = "uploads"
ALLOWED_VIDEO = {"mp4", "webm", "avi", "mov", "mkv"}
ALLOWED_IMAGE = {"jpg", "jpeg", "png", "gif", "webp"}
ALLOWED_AUDIO = {"mp3", "wav", "ogg", "flac"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(f"{UPLOAD_FOLDER}/videos", exist_ok=True)
os.makedirs(f"{UPLOAD_FOLDER}/images", exist_ok=True)
os.makedirs(f"{UPLOAD_FOLDER}/audio", exist_ok=True)
os.makedirs(f"{UPLOAD_FOLDER}/banners", exist_ok=True)

DATA_FILE = "data.json"

DEFAULT_DATA = {
    "djs": [
        {
            "id": "dj1",
            "name": "DJ ASH",
            "location": "BATLAGUNDU, Tamil Nadu",
            "phone": "+91 76049 73059",
            "whatsapp": "+91 76049 73059",
            "genres": ["EDM", "Hip-Hop", "Trap"],
            "rating": 4.9,
            "events": 320,
            "price": "₹5,000",
            "available": True,
            "color": "#ff2bd6",
            "bio": "Premier EDM & Hip-Hop DJ with 8+ years of experience rocking stages across Tamil Nadu.",
            "image": ""
        },
        {
            "id": "dj2",
            "name": "DJ VORTEX",
            "location": "Chennai, Tamil Nadu",
            "phone": "+91 98765 43211",
            "whatsapp": "+91 98765 43211",
            "genres": ["House", "Techno", "Trance"],
            "rating": 4.8,
            "events": 280,
            "price": "₹18,000",
            "available": True,
            "color": "#ffe600",
            "bio": "House & Techno specialist bringing underground vibes to mainstream parties.",
            "image": ""
        },
        {
            "id": "dj3",
            "name": "DJ NOVA",
            "location": "Bangalore, Karnataka",
            "phone": "+91 98765 43212",
            "whatsapp": "+91 98765 43212",
            "genres": ["Bollywood", "Bhangra", "Pop"],
            "rating": 4.7,
            "events": 410,
            "price": "₹12,000",
            "available": False,
            "color": "#ff2bd6",
            "bio": "Bollywood & Bhangra queen — guaranteed to get every desi crowd moving.",
            "image": ""
        },
        {
            "id": "dj4",
            "name": "DJ PHANTOM",
            "location": "Mumbai, Maharashtra",
            "phone": "+91 98765 43213",
            "whatsapp": "+91 98765 43213",
            "genres": ["Dubstep", "Bass", "Metal"],
            "rating": 4.9,
            "events": 195,
            "price": "₹22,000",
            "available": True,
            "color": "#009dff",
            "bio": "Heavy bass & dubstep destroyer for those who like it loud and hard.",
            "image": ""
        },
        {
            "id": "dj5",
            "name": "DJ BLAZE",
            "location": "Hyderabad, Telangana",
            "phone": "+91 98765 43214",
            "whatsapp": "+91 98765 43214",
            "genres": ["Reggaeton", "Latin", "Afrobeats"],
            "rating": 4.6,
            "events": 230,
            "price": "₹14,000",
            "available": True,
            "color": "#ff5bea",
            "bio": "Latin rhythms and Afrobeats fusion — bringing international flavor to Indian parties.",
            "image": ""
        },
        {
            "id": "dj6",
            "name": "DJ CIPHER",
            "location": "Pune, Maharashtra",
            "phone": "+91 98765 43215",
            "whatsapp": "+91 98765 43215",
            "genres": ["R&B", "Soul", "Chill"],
            "rating": 4.8,
            "events": 175,
            "price": "₹16,000",
            "available": True,
            "color": "#009dff",
            "bio": "Smooth R&B and soul vibes for weddings, corporate events & private parties.",
            "image": ""
        }
    ],
    "packages": [
        {
            "id": "pkg1",
            "name": "STARTER SPARK",
            "price": "₹8,000",
            "duration": "3 Hours",
            "features": ["1 DJ", "Basic Sound System", "Wired Mic", "Music Library Access", "Setup & Breakdown"],
            "popular": False,
            "color": "#ff2bd6"
        },
        {
            "id": "pkg2",
            "name": "NEON NIGHT",
            "price": "₹18,000",
            "duration": "5 Hours",
            "features": ["1 Premium DJ", "Pro Sound System", "LED Lighting", "Wireless Mics x2", "Smoke Machine", "Custom Playlist", "Setup & Breakdown"],
            "popular": True,
            "color": "#ffe600"
        },
        {
            "id": "pkg3",
            "name": "INFERNO ELITE",
            "price": "₹35,000",
            "duration": "8 Hours",
            "features": ["2 DJs", "Concert Sound System", "Full LED Stage Lighting", "Wireless Mics x4", "Smoke + Confetti", "Laser Show", "Live Mixing", "Custom Branding", "Setup & Breakdown"],
            "popular": False,
            "color": "#ff2bd6"
        }
    ],
    "events": [
        {
            "id": "evt1",
            "name": "NEON RAVE 2024",
            "date": "2024-12-21",
            "venue": "The Venue, Batlagundu",
            "lineup": "DJ ASH + DJ VORTEX",
            "tickets": "₹800",
            "status": "upcoming",
            "link": "#"
        },
        {
            "id": "evt2",
            "name": "CHRISTMAS BASH",
            "date": "2024-12-25",
            "venue": "Grand Ballroom, Chennai",
            "lineup": "DJ NOVA + DJ BLAZE",
            "tickets": "₹1,200",
            "status": "upcoming",
            "link": "#"
        },
        {
            "id": "evt3",
            "name": "NEW YEAR INFERNO",
            "date": "2024-12-31",
            "venue": "Sky Lounge, Bangalore",
            "lineup": "DJ PHANTOM + DJ CIPHER",
            "tickets": "₹2,000",
            "status": "upcoming",
            "link": "#"
        },
        {
            "id": "evt4",
            "name": "BEATS & BASS FESTIVAL",
            "date": "2025-01-15",
            "venue": "Outdoor Arena, Mumbai",
            "lineup": "ALL DJs",
            "tickets": "₹1,500",
            "status": "upcoming",
            "link": "#"
        }
    ],
    "bookings": [],
    "gallery": [],
    "settings": {
        "brand_name": "DJ ASH",
        "phone": "+91 76049 73059",
        "whatsapp": "917604973059",
        "email": "booking@djash.in",
        "location": "Batlagundu, Tamil Nadu",
        "map_url": "https://maps.google.com/?q=Batlagundu,Tamil+Nadu",
        "tagline": "TURNING EVENTS INTO EXPERIENCES SINCE 2016"
    },
    "bg_music": "",
    "banner_image": ""
}


def merge_defaults(data, defaults):
    """Keep old data.json working when new settings/fields are added."""
    for key, value in defaults.items():
        if key not in data:
            data[key] = value
        elif isinstance(value, dict) and isinstance(data.get(key), dict):
            merge_defaults(data[key], value)
    return data


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        data = merge_defaults(data, DEFAULT_DATA.copy())
        save_data(data)
        return data
    save_data(DEFAULT_DATA)
    return DEFAULT_DATA


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("admin"):
            return jsonify({"error": "Unauthorized"}), 401
        return f(*args, **kwargs)
    return decorated


def allowed_file(filename, allowed_set):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_set


# ─── HTML TEMPLATE ───────────────────────────────────────────────────────────

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title id="page-title">DJ ASH — Premier DJ Booking Platform</title>
<link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@300;400;600;700&family=Share+Tech+Mono&display=swap" rel="stylesheet">
<style>
:root {
  --red: #ff1a00;
  --red2: #ff3c00;
  --yellow: #ffd700;
  --yellow2: #ffaa00;
  --dark: #0a0000;
  --dark2: #110500;
  --dark3: #1a0800;
  --panel: rgba(20,5,0,0.95);
  --glass: rgba(255,26,0,0.08);
  --border: rgba(255,58,0,0.25);
  --text: #fff5e6;
  --muted: #aa8866;
  --glow-red: 0 0 20px rgba(255,26,0,0.6), 0 0 40px rgba(255,26,0,0.3);
  --glow-yellow: 0 0 20px rgba(255,215,0,0.6), 0 0 40px rgba(255,215,0,0.3);
}

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html { scroll-behavior: smooth; }

body {
  background: var(--dark);
  color: var(--text);
  font-family: 'Rajdhani', sans-serif;
  font-size: 16px;
  overflow-x: hidden;
  cursor: none;
}

/* CUSTOM CURSOR */
#cursor { position: fixed; width: 10px; height: 10px; background: var(--yellow); border-radius: 50%; pointer-events: none; z-index: 99999; transform: translate(-50%,-50%); transition: transform .1s; box-shadow: var(--glow-yellow); }
#cursor-ring { position: fixed; width: 36px; height: 36px; border: 2px solid var(--red); border-radius: 50%; pointer-events: none; z-index: 99998; transform: translate(-50%,-50%); transition: all .15s ease; }

/* NOISE OVERLAY */
body::before {
  content: '';
  position: fixed; inset: 0; z-index: 1;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.04'/%3E%3C/svg%3E");
  pointer-events: none;
  opacity: 0.4;
}

/* SCANLINES */
body::after {
  content: '';
  position: fixed; inset: 0; z-index: 2;
  background: repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(0,0,0,0.03) 2px, rgba(0,0,0,0.03) 4px);
  pointer-events: none;
}

/* SCROLLBAR */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--dark); }
::-webkit-scrollbar-thumb { background: var(--red); border-radius: 3px; }

/* ── NAVBAR ── */
#navbar {
  position: fixed; top: 0; left: 0; right: 0; z-index: 1000;
  display: flex; align-items: center; justify-content: space-between;
  padding: 0 3rem;
  height: 70px;
  background: rgba(10,0,0,0.85);
  backdrop-filter: blur(20px);
  border-bottom: 1px solid var(--border);
  box-shadow: 0 4px 30px rgba(255,26,0,0.15);
}

.nav-logo {
  font-family: 'Orbitron', sans-serif;
  font-size: 1.4rem;
  font-weight: 900;
  color: var(--yellow);
  text-shadow: var(--glow-yellow);
  letter-spacing: 3px;
  text-decoration: none;
}

.nav-links { display: flex; gap: 2rem; list-style: none; }
.nav-links a {
  color: var(--text);
  text-decoration: none;
  font-family: 'Rajdhani', sans-serif;
  font-weight: 600;
  font-size: 0.85rem;
  letter-spacing: 2px;
  text-transform: uppercase;
  transition: color .3s;
}
.nav-links a:hover { color: var(--yellow); }

.nav-cta {
  background: linear-gradient(135deg, var(--red), var(--yellow));
  color: #000 !important;
  padding: .5rem 1.4rem;
  clip-path: polygon(8px 0%, 100% 0%, calc(100% - 8px) 100%, 0% 100%);
  font-weight: 700;
  letter-spacing: 2px;
  transition: all .3s !important;
}
.nav-cta:hover { box-shadow: var(--glow-red); transform: translateY(-2px); color: #000 !important; }

.nav-admin { margin-left: 1rem; display: none !important; }
.nav-admin a {
  color: var(--red) !important;
  font-size: 0.75rem !important;
  border: 1px solid var(--red);
  padding: .3rem .8rem;
}

.hamburger { display: none; flex-direction: column; gap: 5px; cursor: pointer; background: none; border: none; }
.hamburger span { width: 25px; height: 2px; background: var(--yellow); transition: .3s; }

/* ── HERO ── */
#hero {
  position: relative;
  min-height: 100vh;
  display: flex; align-items: center; justify-content: center;
  overflow: hidden;
  padding-top: 70px;
}

.hero-grid {
  position: absolute; inset: 0;
  background-image:
    linear-gradient(rgba(255,26,0,0.07) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,26,0,0.07) 1px, transparent 1px);
  background-size: 60px 60px;
  animation: gridMove 20s linear infinite;
}
@keyframes gridMove { from { transform: translateY(0); } to { transform: translateY(60px); } }

.hero-glow {
  position: absolute;
  width: 600px; height: 600px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(255,26,0,0.15) 0%, transparent 70%);
  top: 50%; left: 50%; transform: translate(-50%,-50%);
  animation: pulse 4s ease-in-out infinite;
}
@keyframes pulse { 0%,100% { transform: translate(-50%,-50%) scale(1); } 50% { transform: translate(-50%,-50%) scale(1.1); } }

.hero-content {
  position: relative; z-index: 10;
  text-align: center;
  padding: 2rem;
  max-width: 900px;
}

.hero-badge {
  display: inline-block;
  background: var(--glass);
  border: 1px solid var(--border);
  padding: .4rem 1.2rem;
  font-size: .75rem;
  letter-spacing: 4px;
  color: var(--yellow);
  margin-bottom: 1.5rem;
  text-transform: uppercase;
  font-family: 'Share Tech Mono', monospace;
}

.hero-title {
  font-family: 'Orbitron', sans-serif;
  font-size: clamp(2.5rem, 8vw, 7rem);
  font-weight: 900;
  line-height: 0.95;
  text-transform: uppercase;
  margin-bottom: 1rem;
}

.hero-title .line1 { display: block; color: var(--yellow); text-shadow: var(--glow-yellow); }
.hero-title .line2 { display: block; color: var(--red); text-shadow: var(--glow-red); }
.hero-title .line3 { display: block; color: var(--text); }

.hero-sub {
  font-size: 1.1rem;
  color: var(--muted);
  letter-spacing: 3px;
  text-transform: uppercase;
  margin-bottom: 2.5rem;
}

.hero-btns { display: flex; gap: 1rem; justify-content: center; flex-wrap: wrap; }

.btn-primary {
  background: linear-gradient(135deg, var(--red), var(--yellow2));
  color: #000;
  border: none;
  padding: .9rem 2.5rem;
  font-family: 'Orbitron', sans-serif;
  font-size: .8rem;
  font-weight: 700;
  letter-spacing: 2px;
  clip-path: polygon(10px 0%, 100% 0%, calc(100% - 10px) 100%, 0% 100%);
  cursor: pointer;
  transition: all .3s;
  text-decoration: none;
  display: inline-block;
}
.btn-primary:hover { box-shadow: var(--glow-red); transform: translateY(-3px); }

.btn-outline {
  background: transparent;
  color: var(--yellow);
  border: 2px solid var(--yellow);
  padding: .85rem 2.5rem;
  font-family: 'Orbitron', sans-serif;
  font-size: .8rem;
  font-weight: 700;
  letter-spacing: 2px;
  clip-path: polygon(10px 0%, 100% 0%, calc(100% - 10px) 100%, 0% 100%);
  cursor: pointer;
  transition: all .3s;
  text-decoration: none;
  display: inline-block;
}
.btn-outline:hover { background: var(--yellow); color: #000; box-shadow: var(--glow-yellow); }

/* EQ BARS */
.eq-container {
  position: absolute; bottom: 0; left: 0; right: 0;
  display: flex; align-items: flex-end; justify-content: center;
  gap: 3px; height: 120px; padding: 0 2rem;
  overflow: hidden;
}
.eq-bar {
  width: 6px;
  border-radius: 3px 3px 0 0;
  animation: eqAnim var(--dur, .5s) ease-in-out infinite alternate;
}
@keyframes eqAnim { from { height: var(--min, 10px); } to { height: var(--max, 80px); } }

/* ── STATS ── */
#stats {
  background: linear-gradient(90deg, rgba(255,26,0,0.1), rgba(255,215,0,0.1), rgba(255,26,0,0.1));
  border-top: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
  padding: 1.5rem 0;
  overflow: hidden;
}

.stats-inner {
  display: flex; justify-content: center; align-items: center;
  gap: 4rem; flex-wrap: wrap; padding: 0 2rem;
}

.stat-item { text-align: center; }
.stat-num {
  font-family: 'Orbitron', sans-serif;
  font-size: 2rem;
  font-weight: 900;
  color: var(--yellow);
  text-shadow: var(--glow-yellow);
}
.stat-label {
  font-size: .75rem;
  letter-spacing: 3px;
  color: var(--muted);
  text-transform: uppercase;
}

/* TICKER */
.ticker-wrap {
  background: rgba(255,26,0,0.12);
  border-top: 1px solid rgba(255,26,0,0.2);
  border-bottom: 1px solid rgba(255,26,0,0.2);
  padding: .6rem 0;
  overflow: hidden;
}
.ticker {
  display: flex; animation: ticker 30s linear infinite;
  white-space: nowrap;
}
@keyframes ticker { from { transform: translateX(0); } to { transform: translateX(-50%); } }
.ticker span {
  padding: 0 2rem;
  font-family: 'Share Tech Mono', monospace;
  font-size: .8rem;
  letter-spacing: 3px;
  color: var(--red);
  text-transform: uppercase;
}
.ticker-dot { color: var(--yellow) !important; padding: 0 .5rem !important; }

/* ── SECTIONS ── */
.section {
  padding: 5rem 2rem;
  max-width: 1200px;
  margin: 0 auto;
}

.section-header { text-align: center; margin-bottom: 4rem; }

.section-badge {
  display: inline-block;
  font-family: 'Share Tech Mono', monospace;
  font-size: .7rem;
  letter-spacing: 4px;
  color: var(--red);
  text-transform: uppercase;
  margin-bottom: .8rem;
}

.section-title {
  font-family: 'Orbitron', sans-serif;
  font-size: clamp(1.8rem, 4vw, 3rem);
  font-weight: 900;
  text-transform: uppercase;
  line-height: 1.1;
}

.section-title .accent { color: var(--yellow); text-shadow: var(--glow-yellow); }

/* ── PACKAGES ── */
.packages-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 2rem; }

.package-card {
  background: var(--panel);
  border: 1px solid var(--border);
  padding: 2.5rem 2rem;
  position: relative;
  overflow: hidden;
  transition: all .3s;
  clip-path: polygon(0 0, calc(100% - 20px) 0, 100% 20px, 100% 100%, 20px 100%, 0 calc(100% - 20px));
}
.package-card::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0;
  height: 3px;
  background: linear-gradient(90deg, var(--red), var(--yellow));
}
.package-card:hover { border-color: var(--red); box-shadow: var(--glow-red); transform: translateY(-5px); }
.package-card.popular { border-color: var(--yellow); }
.package-card.popular::before { background: linear-gradient(90deg, var(--yellow), var(--red)); }

.popular-badge {
  position: absolute; top: 1rem; right: 1rem;
  background: linear-gradient(135deg, var(--yellow), var(--red));
  color: #000;
  font-size: .65rem;
  font-weight: 700;
  letter-spacing: 2px;
  padding: .25rem .7rem;
  text-transform: uppercase;
}

.pkg-name {
  font-family: 'Orbitron', sans-serif;
  font-size: 1.1rem;
  font-weight: 700;
  color: var(--yellow);
  letter-spacing: 2px;
  margin-bottom: .5rem;
}
.pkg-price {
  font-family: 'Orbitron', sans-serif;
  font-size: 2.2rem;
  font-weight: 900;
  color: var(--red);
  text-shadow: var(--glow-red);
  margin-bottom: .25rem;
}
.pkg-duration { font-size: .8rem; color: var(--muted); letter-spacing: 2px; margin-bottom: 1.5rem; }
.pkg-features { list-style: none; margin-bottom: 2rem; }
.pkg-features li {
  padding: .5rem 0;
  border-bottom: 1px solid rgba(255,58,0,0.1);
  font-size: .9rem;
  display: flex; align-items: center; gap: .5rem;
}
.pkg-features li::before { content: '▶'; color: var(--yellow); font-size: .6rem; }

/* ── DJs ── */
.djs-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 2rem; }

.dj-card {
  background: var(--panel);
  border: 1px solid var(--border);
  padding: 2rem;
  transition: all .3s;
  position: relative;
  overflow: hidden;
  clip-path: polygon(0 0, calc(100% - 15px) 0, 100% 15px, 100% 100%, 15px 100%, 0 calc(100% - 15px));
}
.dj-card::before {
  content: '';
  position: absolute; top: 0; left: 0;
  width: 4px; height: 100%;
}
.dj-card:hover { transform: translateY(-5px); }

.dj-header { display: flex; align-items: center; gap: 1rem; margin-bottom: 1rem; }
.dj-avatar {
  width: 70px; height: 70px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--red), var(--yellow));
  display: flex; align-items: center; justify-content: center;
  font-family: 'Orbitron', sans-serif;
  font-weight: 900;
  font-size: 1.2rem;
  color: #000;
  flex-shrink: 0;
  overflow: hidden;
  position: relative;
}
.dj-avatar img { width: 100%; height: 100%; object-fit: cover; }

.dj-name {
  font-family: 'Orbitron', sans-serif;
  font-size: 1rem;
  font-weight: 700;
  letter-spacing: 1px;
  margin-bottom: .2rem;
}
.dj-location { font-size: .8rem; color: var(--muted); }
.dj-avail {
  position: absolute; top: 1rem; right: 1rem;
  font-size: .65rem;
  letter-spacing: 2px;
  padding: .2rem .6rem;
  border-radius: 10px;
  text-transform: uppercase;
}
.dj-avail.available { background: rgba(0,255,100,0.15); color: #00ff64; border: 1px solid #00ff64; }
.dj-avail.booked { background: rgba(255,26,0,0.15); color: var(--red); border: 1px solid var(--red); }

.dj-genres { display: flex; flex-wrap: wrap; gap: .4rem; margin-bottom: 1rem; }
.genre-tag {
  font-size: .65rem;
  letter-spacing: 1px;
  padding: .2rem .6rem;
  border: 1px solid var(--border);
  color: var(--muted);
  text-transform: uppercase;
}

.dj-meta { display: flex; justify-content: space-between; margin-bottom: 1.2rem; }
.dj-meta-item { text-align: center; }
.dj-meta-val { font-family: 'Orbitron', sans-serif; font-size: 1.1rem; font-weight: 700; }
.dj-meta-lbl { font-size: .65rem; color: var(--muted); letter-spacing: 2px; text-transform: uppercase; }

.dj-price {
  font-family: 'Orbitron', sans-serif;
  font-size: 1.3rem;
  font-weight: 900;
  color: var(--yellow);
  text-shadow: var(--glow-yellow);
  margin-bottom: 1rem;
}

/* ── EVENTS ── */
.events-table-wrap { overflow-x: auto; }
.events-table {
  width: 100%;
  border-collapse: collapse;
  font-size: .9rem;
}
.events-table th {
  background: rgba(255,26,0,0.15);
  color: var(--yellow);
  font-family: 'Orbitron', sans-serif;
  font-size: .7rem;
  letter-spacing: 2px;
  padding: 1rem 1.5rem;
  text-align: left;
  border-bottom: 1px solid var(--border);
  text-transform: uppercase;
}
.events-table td {
  padding: 1rem 1.5rem;
  border-bottom: 1px solid rgba(255,58,0,0.08);
  color: var(--text);
  vertical-align: middle;
}
.events-table tr:hover td { background: rgba(255,26,0,0.05); }
.event-date { font-family: 'Share Tech Mono', monospace; color: var(--red); }
.event-status {
  font-size: .65rem;
  letter-spacing: 2px;
  padding: .2rem .7rem;
  border: 1px solid;
  text-transform: uppercase;
  border-radius: 10px;
}
.status-upcoming { color: var(--yellow); border-color: var(--yellow); }

/* ── BOOKING FORM ── */
#booking { background: rgba(10,3,0,0.8); }
.booking-wrap {
  max-width: 800px;
  margin: 0 auto;
  background: var(--panel);
  border: 1px solid var(--border);
  padding: 3rem;
  position: relative;
  clip-path: polygon(0 0, calc(100% - 25px) 0, 100% 25px, 100% 100%, 25px 100%, 0 calc(100% - 25px));
}
.booking-wrap::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0;
  height: 3px;
  background: linear-gradient(90deg, var(--red), var(--yellow), var(--red));
}

.form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; }
.form-full { grid-column: 1 / -1; }

.form-group { display: flex; flex-direction: column; gap: .5rem; }
.form-label {
  font-size: .75rem;
  letter-spacing: 2px;
  color: var(--yellow);
  text-transform: uppercase;
  font-family: 'Share Tech Mono', monospace;
}

.form-input, .form-select, .form-textarea {
  background: rgba(255,26,0,0.05);
  border: 1px solid var(--border);
  color: var(--text);
  padding: .85rem 1rem;
  font-family: 'Rajdhani', sans-serif;
  font-size: 1rem;
  outline: none;
  transition: all .3s;
  width: 100%;
  appearance: none;
}
.form-input:focus, .form-select:focus, .form-textarea:focus {
  border-color: var(--red);
  box-shadow: 0 0 15px rgba(255,26,0,0.2);
}
.form-select option { background: #1a0800; }
.form-textarea { resize: vertical; min-height: 100px; }

/* ── VIDEO UPLOAD ── */
.upload-zone {
  border: 2px dashed var(--border);
  padding: 4rem 2rem;
  text-align: center;
  cursor: pointer;
  transition: all .3s;
  position: relative;
  background: rgba(255,26,0,0.02);
}
.upload-zone:hover, .upload-zone.dragover { border-color: var(--yellow); background: rgba(255,215,0,0.03); }
.upload-icon { font-size: 3rem; margin-bottom: 1rem; }
.upload-title { font-family: 'Orbitron', sans-serif; font-size: 1.1rem; color: var(--yellow); margin-bottom: .5rem; }
.upload-sub { color: var(--muted); font-size: .85rem; margin-bottom: 1rem; }
.format-badges { display: flex; gap: .5rem; justify-content: center; flex-wrap: wrap; }
.format-badge {
  background: rgba(255,26,0,0.15);
  border: 1px solid rgba(255,26,0,0.3);
  color: var(--red);
  font-size: .65rem;
  padding: .2rem .6rem;
  letter-spacing: 1px;
  text-transform: uppercase;
  font-family: 'Share Tech Mono', monospace;
}

.upload-tabs { display: flex; gap: 1rem; margin-bottom: 2rem; }
.upload-tab {
  flex: 1;
  background: transparent;
  border: 1px solid var(--border);
  color: var(--muted);
  padding: .7rem;
  cursor: pointer;
  font-family: 'Rajdhani', sans-serif;
  font-size: .9rem;
  font-weight: 600;
  letter-spacing: 1px;
  transition: all .3s;
  clip-path: polygon(6px 0%, 100% 0%, calc(100% - 6px) 100%, 0% 100%);
}
.upload-tab.active { background: rgba(255,215,0,0.15); border-color: var(--yellow); color: var(--yellow); }

.progress-bar-wrap {
  background: rgba(255,26,0,0.1);
  height: 4px;
  border-radius: 2px;
  overflow: hidden;
  margin-top: 1rem;
  display: none;
}
.progress-bar-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--red), var(--yellow));
  width: 0%;
  transition: width .3s;
  border-radius: 2px;
}

.gallery-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 1rem; margin-top: 2rem; }
.gallery-item {
  aspect-ratio: 16/9;
  background: rgba(255,26,0,0.1);
  border: 1px solid var(--border);
  position: relative;
  cursor: pointer;
  overflow: hidden;
  transition: all .3s;
}
.gallery-item:hover { border-color: var(--yellow); box-shadow: var(--glow-yellow); }
.gallery-item video, .gallery-item img { width: 100%; height: 100%; object-fit: cover; }
.gallery-play {
  position: absolute; inset: 0;
  display: flex; align-items: center; justify-content: center;
  background: rgba(0,0,0,0.4);
  font-size: 2rem;
  opacity: 0;
  transition: opacity .3s;
}
.gallery-item:hover .gallery-play { opacity: 1; }

/* MODAL */
.modal-overlay {
  position: fixed; inset: 0; z-index: 10000;
  background: rgba(0,0,0,0.92);
  display: flex; align-items: center; justify-content: center;
  display: none;
}
.modal-overlay.active { display: flex; }
.modal-content {
  background: var(--panel);
  border: 1px solid var(--border);
  padding: 2rem;
  max-width: 800px;
  width: 90%;
  position: relative;
}
.modal-close {
  position: absolute; top: 1rem; right: 1rem;
  background: var(--red);
  border: none;
  color: #fff;
  width: 32px; height: 32px;
  cursor: pointer;
  font-size: 1.1rem;
  display: flex; align-items: center; justify-content: center;
}
.modal-content video { width: 100%; max-height: 60vh; }

/* ── CONTACT ── */
.contact-cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 2rem; }
.contact-card {
  background: var(--panel);
  border: 1px solid var(--border);
  padding: 2.5rem 2rem;
  text-align: center;
  transition: all .3s;
  clip-path: polygon(0 0, calc(100% - 15px) 0, 100% 15px, 100% 100%, 0 100%);
}
.contact-card:hover { border-color: var(--yellow); transform: translateY(-5px); box-shadow: var(--glow-yellow); }
.contact-icon { font-size: 2.5rem; margin-bottom: 1rem; }
.contact-name { font-family: 'Orbitron', sans-serif; font-size: 1rem; color: var(--yellow); margin-bottom: .5rem; }
.contact-val { color: var(--text); font-size: 1.1rem; }
.contact-btn {
  display: inline-block;
  margin-top: 1.5rem;
  padding: .7rem 1.8rem;
  clip-path: polygon(8px 0%, 100% 0%, calc(100% - 8px) 100%, 0% 100%);
  text-decoration: none;
  font-family: 'Rajdhani', sans-serif;
  font-weight: 700;
  font-size: .9rem;
  letter-spacing: 2px;
  text-transform: uppercase;
  transition: all .3s;
}
.contact-btn.wa { background: linear-gradient(135deg, #25d366, #128c7e); color: #fff; }
.contact-btn.em { background: linear-gradient(135deg, var(--red), var(--yellow)); color: #000; }
.contact-btn:hover { transform: translateY(-2px); box-shadow: 0 5px 20px rgba(0,0,0,0.3); }

/* ── FOOTER ── */
footer {
  background: #050000;
  border-top: 1px solid var(--border);
  padding: 3rem 2rem 2rem;
  text-align: center;
}
.footer-logo {
  font-family: 'Orbitron', sans-serif;
  font-size: 2rem;
  font-weight: 900;
  color: var(--yellow);
  text-shadow: var(--glow-yellow);
  margin-bottom: .5rem;
}
.footer-tagline { color: var(--muted); font-size: .85rem; letter-spacing: 3px; margin-bottom: 2rem; }
.footer-links { display: flex; gap: 2rem; justify-content: center; flex-wrap: wrap; margin-bottom: 2rem; }
.footer-links a { color: var(--muted); text-decoration: none; font-size: .85rem; letter-spacing: 1px; transition: color .3s; }
.footer-links a:hover { color: var(--yellow); }
.social-icons { display: flex; gap: 1rem; justify-content: center; margin-bottom: 2rem; }
.social-icon {
  width: 42px; height: 42px;
  border: 1px solid var(--border);
  display: flex; align-items: center; justify-content: center;
  color: var(--muted);
  text-decoration: none;
  font-size: 1.1rem;
  transition: all .3s;
  clip-path: polygon(5px 0%, 100% 0%, calc(100% - 5px) 100%, 0% 100%);
}
.social-icon:hover { border-color: var(--yellow); color: var(--yellow); background: rgba(255,215,0,0.1); }
.footer-copy { color: var(--muted); font-size: .75rem; letter-spacing: 2px; }

/* ── MUSIC PLAYER ── */
#music-player {
  position: fixed; bottom: 2rem; left: 2rem; z-index: 999;
  background: var(--panel);
  border: 1px solid var(--border);
  padding: .8rem 1.2rem;
  display: flex; align-items: center; gap: 1rem;
  clip-path: polygon(8px 0%, 100% 0%, calc(100% - 8px) 100%, 0% 100%);
  box-shadow: var(--glow-red);
  display: none;
}
#music-player.active { display: flex; }
.player-title {
  font-family: 'Share Tech Mono', monospace;
  font-size: .7rem;
  color: var(--yellow);
  letter-spacing: 2px;
  white-space: nowrap;
  overflow: hidden;
  max-width: 120px;
  text-overflow: ellipsis;
}
.player-btn {
  background: none; border: none;
  color: var(--red);
  cursor: pointer;
  font-size: 1.1rem;
  transition: color .3s;
}
.player-btn:hover { color: var(--yellow); }
.volume-slider {
  -webkit-appearance: none;
  width: 80px;
  height: 3px;
  background: var(--border);
  border-radius: 2px;
}
.volume-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 12px; height: 12px;
  background: var(--yellow);
  border-radius: 50%;
}

/* ── NOTIFICATION ── */
.notif {
  position: fixed; top: 80px; right: 2rem; z-index: 9999;
  background: var(--panel);
  border-left: 4px solid var(--red);
  padding: 1rem 1.5rem;
  min-width: 280px;
  box-shadow: var(--glow-red);
  animation: slideIn .3s ease;
  display: none;
}
.notif.success { border-color: var(--yellow); box-shadow: var(--glow-yellow); }
.notif.active { display: block; }
@keyframes slideIn { from { transform: translateX(100px); opacity: 0; } to { transform: translateX(0); opacity: 1; } }
.notif-title { font-family: 'Orbitron', sans-serif; font-size: .8rem; color: var(--yellow); margin-bottom: .25rem; }
.notif-msg { font-size: .85rem; color: var(--muted); }

/* ── ADMIN PANEL ── */
#admin-panel {
  display: none;
  position: fixed; inset: 0; z-index: 50000;
  background: #0d0000;
  overflow-y: auto;
}
#admin-panel.active { display: block; }

.admin-nav {
  background: #1a0000;
  border-bottom: 2px solid var(--red);
  padding: 1rem 2rem;
  display: flex; align-items: center; justify-content: space-between;
  position: sticky; top: 0; z-index: 100;
}
.admin-title {
  font-family: 'Orbitron', sans-serif;
  font-size: 1.2rem;
  font-weight: 900;
  color: var(--red);
  text-shadow: var(--glow-red);
  letter-spacing: 3px;
}
.admin-close {
  background: linear-gradient(135deg, var(--red), var(--yellow));
  color: #000;
  border: none;
  padding: .5rem 1.2rem;
  font-family: 'Orbitron', sans-serif;
  font-size: .7rem;
  font-weight: 700;
  cursor: pointer;
  letter-spacing: 2px;
  clip-path: polygon(6px 0%, 100% 0%, calc(100% - 6px) 100%, 0% 100%);
}

.admin-tabs {
  display: flex; gap: .5rem; padding: 1.5rem 2rem;
  border-bottom: 1px solid rgba(255,26,0,0.2);
  flex-wrap: wrap;
}
.admin-tab {
  background: transparent;
  border: 1px solid rgba(255,26,0,0.3);
  color: var(--muted);
  padding: .5rem 1.2rem;
  cursor: pointer;
  font-family: 'Rajdhani', sans-serif;
  font-size: .85rem;
  font-weight: 600;
  letter-spacing: 1px;
  text-transform: uppercase;
  transition: all .3s;
  clip-path: polygon(5px 0%, 100% 0%, calc(100% - 5px) 100%, 0% 100%);
}
.admin-tab.active { background: rgba(255,26,0,0.2); border-color: var(--red); color: var(--yellow); }

.admin-content { padding: 2rem; }
.admin-section { display: none; }
.admin-section.active { display: block; }

.admin-table-wrap { overflow-x: auto; }
.admin-table {
  width: 100%; border-collapse: collapse;
  font-size: .85rem;
}
.admin-table th {
  background: rgba(255,26,0,0.2);
  color: var(--yellow);
  font-family: 'Orbitron', sans-serif;
  font-size: .65rem;
  letter-spacing: 2px;
  padding: .8rem 1rem;
  text-align: left;
  border-bottom: 1px solid var(--border);
  text-transform: uppercase;
}
.admin-table td {
  padding: .8rem 1rem;
  border-bottom: 1px solid rgba(255,26,0,0.1);
  vertical-align: middle;
}
.admin-table tr:hover td { background: rgba(255,26,0,0.04); }

.admin-btn {
  background: transparent;
  border: 1px solid;
  padding: .3rem .7rem;
  cursor: pointer;
  font-size: .7rem;
  letter-spacing: 1px;
  font-family: 'Rajdhani', sans-serif;
  font-weight: 700;
  transition: all .3s;
  text-transform: uppercase;
  clip-path: polygon(4px 0%, 100% 0%, calc(100% - 4px) 100%, 0% 100%);
}
.admin-btn.edit { border-color: var(--yellow); color: var(--yellow); }
.admin-btn.edit:hover { background: rgba(255,215,0,0.15); }
.admin-btn.del { border-color: var(--red); color: var(--red); }
.admin-btn.del:hover { background: rgba(255,26,0,0.15); }
.admin-btn.save { border-color: #00ff64; color: #00ff64; }
.admin-btn.save:hover { background: rgba(0,255,100,0.1); }

.status-badge {
  font-size: .65rem;
  letter-spacing: 1px;
  padding: .15rem .5rem;
  border-radius: 3px;
  text-transform: uppercase;
  border: 1px solid;
}
.status-pending { color: var(--yellow); border-color: var(--yellow); background: rgba(255,215,0,0.1); }
.status-confirmed { color: #00ff64; border-color: #00ff64; background: rgba(0,255,100,0.1); }
.status-cancelled { color: var(--red); border-color: var(--red); background: rgba(255,26,0,0.1); }

.admin-form-group { display: flex; flex-direction: column; gap: .4rem; margin-bottom: 1rem; }
.admin-label { font-size: .7rem; letter-spacing: 2px; color: var(--yellow); text-transform: uppercase; }
.admin-input, .admin-select, .admin-textarea {
  background: rgba(255,26,0,0.05);
  border: 1px solid rgba(255,26,0,0.3);
  color: var(--text);
  padding: .6rem .8rem;
  font-family: 'Rajdhani', sans-serif;
  font-size: .95rem;
  outline: none;
  width: 100%;
}
.admin-input:focus, .admin-select:focus, .admin-textarea:focus {
  border-color: var(--red);
  box-shadow: 0 0 10px rgba(255,26,0,0.2);
}
.admin-select option { background: #1a0000; }
.admin-textarea { resize: vertical; min-height: 80px; }
.admin-grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }

/* SCROLL REVEAL */
.reveal { opacity: 0; transform: translateY(30px); transition: all .7s ease; }
.reveal.visible { opacity: 1; transform: translateY(0); }

/* MOBILE */
@media (max-width: 768px) {
  #navbar { padding: 0 1.5rem; }
  .nav-links { display: none; }
  .nav-links.open {
    display: flex; flex-direction: column;
    position: fixed; top: 70px; left: 0; right: 0;
    background: rgba(10,0,0,0.97);
    padding: 2rem;
    border-bottom: 1px solid var(--border);
    gap: 1.5rem;
    z-index: 999;
  }
  .nav-links a { font-size: 1rem; }
  .hamburger { display: flex; }
  .hero-title { font-size: clamp(2rem, 12vw, 4rem); }
  .form-grid { grid-template-columns: 1fr; }
  .admin-grid2 { grid-template-columns: 1fr; }
  .stats-inner { gap: 2rem; }
  .booking-wrap { padding: 1.5rem; }
  .section { padding: 3rem 1rem; }
  #music-player { left: 1rem; bottom: 1rem; }
  .admin-tabs { gap: .3rem; }
  .admin-tab { font-size: .75rem; padding: .4rem .8rem; }
  .hero-btns { flex-direction: column; align-items: center; }
}

/* WAVEFORM */
.waveform-container {
  display: flex; align-items: center; gap: 2px;
  height: 40px;
  margin: 1rem 0;
  justify-content: center;
}
.wave-bar {
  width: 3px;
  background: var(--red);
  border-radius: 2px;
  animation: wave var(--dur,.5s) ease-in-out infinite alternate;
  box-shadow: 0 0 5px rgba(255,26,0,0.5);
}
@keyframes wave { from { height: var(--min,4px); } to { height: var(--max,30px); } }

/* YouTube embed input */
.yt-input-wrap { display: flex; gap: 1rem; }
.yt-input-wrap .form-input { flex: 1; }
.yt-preview { margin-top: 1rem; }
.yt-preview iframe { width: 100%; aspect-ratio: 16/9; border: 1px solid var(--border); }


/* ── CUSTOM THEME OVERRIDE: Yellow panel outline + Blue inner + Pink elements ── */
:root {
  --red: #ff2bd6;          /* pink main element color */
  --red2: #ff5bea;
  --yellow: #ffe600;       /* yellow outlines / headings */
  --yellow2: #ffd000;
  --blue: #009dff;         /* blue inner glow */
  --blue2: #003cff;
  --dark: #040014;
  --dark2: #050024;
  --dark3: #09003a;
  --panel: linear-gradient(145deg, rgba(0, 44, 120, 0.92), rgba(6, 0, 38, 0.96));
  --glass: rgba(0, 157, 255, 0.12);
  --border: rgba(255, 230, 0, 0.78);
  --text: #fff7ff;
  --muted: #b9d8ff;
  --glow-red: 0 0 18px rgba(255, 43, 214, 0.75), 0 0 42px rgba(255, 43, 214, 0.38);
  --glow-yellow: 0 0 18px rgba(255, 230, 0, 0.75), 0 0 42px rgba(255, 230, 0, 0.35);
  --glow-blue: 0 0 20px rgba(0, 157, 255, 0.75), inset 0 0 22px rgba(0, 157, 255, 0.28);
}

body {
  background:
    radial-gradient(circle at top left, rgba(255, 43, 214, 0.22), transparent 32%),
    radial-gradient(circle at top right, rgba(0, 157, 255, 0.28), transparent 34%),
    linear-gradient(135deg, #040014, #050024 45%, #09003a);
}

#navbar, .package-card, .dj-card, .booking-wrap, .contact-card,
.modal-content, #music-player, .notif, .admin-nav, #admin-panel,
.admin-table th, .admin-table td, .events-table th, .events-table td,
.upload-zone, .gallery-item, .admin-input, .admin-select, .admin-textarea,
.form-input, .form-select, .form-textarea {
  border-color: var(--yellow) !important;
  box-shadow: var(--glow-blue) !important;
}

#navbar, #admin-panel, .admin-nav, footer,
.package-card, .dj-card, .booking-wrap, .contact-card, .modal-content,
#music-player, .notif {
  background: var(--panel) !important;
}

.form-input, .form-select, .form-textarea,
.admin-input, .admin-select, .admin-textarea,
.upload-zone, .gallery-item {
  background: rgba(0, 157, 255, 0.14) !important;
  color: var(--text) !important;
}

.btn-primary, .nav-cta, .admin-close, .popular-badge,
.contact-btn.em, .progress-bar-fill, .package-card::before, .booking-wrap::before {
  background: linear-gradient(135deg, var(--red), var(--blue), var(--yellow)) !important;
  color: #050014 !important;
}

.btn-outline, .upload-tab, .admin-tab, .admin-btn,
.genre-tag, .event-status, .status-badge {
  border-color: var(--yellow) !important;
  color: var(--red) !important;
  box-shadow: inset 0 0 14px rgba(0, 157, 255, 0.18);
}

.btn-outline:hover, .upload-tab.active, .admin-tab.active,
.contact-card:hover, .package-card:hover, .dj-card:hover, .gallery-item:hover {
  border-color: var(--yellow) !important;
  background: rgba(0, 157, 255, 0.20) !important;
  box-shadow: var(--glow-yellow), var(--glow-blue) !important;
}

.nav-logo, .section-title .accent, .pkg-name, .dj-price,
.form-label, .admin-label, .contact-name, .footer-logo,
.upload-title, .notif-title, .player-title, .stat-num {
  color: var(--yellow) !important;
  text-shadow: var(--glow-yellow) !important;
}

.hero-title .line1, .hero-title .line3, .section-badge,
.hero-title .line2, .pkg-price, .event-date, .ticker span,
.admin-title, .player-btn, .format-badge, .nav-links a:hover {
  color: var(--red) !important;
  text-shadow: var(--glow-red) !important;
}

.hero-grid {
  background-image:
    linear-gradient(rgba(255, 230, 0, 0.16) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0, 157, 255, 0.16) 1px, transparent 1px) !important;
}
.hero-glow {
  background: radial-gradient(circle, rgba(0, 157, 255, 0.27) 0%, rgba(255, 43, 214, 0.14) 40%, transparent 72%) !important;
}

.dj-avatar {
  background: linear-gradient(135deg, var(--red), var(--blue), var(--yellow)) !important;
  color: #050014 !important;
  border-color: var(--yellow) !important;
}

.dj-card[style], .dj-avatar[style], .dj-name[style], .dj-meta-val[style] {
  border-color: var(--yellow) !important;
  color: var(--red) !important;
}

::-webkit-scrollbar-thumb { background: var(--red) !important; }
#cursor { background: var(--red) !important; box-shadow: var(--glow-red) !important; }
#cursor-ring { border-color: var(--yellow) !important; box-shadow: var(--glow-blue) !important; }

</style>
</head>
<body>

<!-- CURSOR -->
<div id="cursor"></div>
<div id="cursor-ring"></div>

<!-- NOTIFICATION -->
<div class="notif" id="notif">
  <div class="notif-title" id="notif-title">SUCCESS</div>
  <div class="notif-msg" id="notif-msg"></div>
</div>

<!-- MUSIC PLAYER -->
<div id="music-player">
  <button class="player-btn" id="play-pause-btn" onclick="toggleMusic()">▶</button>
  <span class="player-title" id="player-title">DJ ASH MIX</span>
  <input type="range" class="volume-slider" id="vol-slider" min="0" max="1" step="0.05" value="0.5" oninput="setVolume(this.value)">
  <audio id="bg-audio"></audio>
</div>

<!-- NAVBAR -->
<nav id="navbar">
  <a href="#hero" class="nav-logo" id="brand-logo">🔥 DJ ASH</a>
  <ul class="nav-links" id="nav-links">
    <li><a href="#djs">DJs</a></li>
    <li><a href="#packages">Packages</a></li>
    <li><a href="#events">Events</a></li>
    <li><a href="#gallery">Gallery</a></li>
    <li><a href="#contact">Contact</a></li>
    <li><a href="#booking" class="nav-cta">BOOK NOW</a></li>
  </ul>
  <button class="hamburger" id="hamburger" onclick="toggleMenu()">
    <span></span><span></span><span></span>
  </button>
</nav>

<!-- HERO -->
<section id="hero">
  <div class="hero-grid"></div>
  <div class="hero-glow"></div>
  <div class="hero-content">
    <div class="hero-badge">🔴 INDIA'S PREMIER DJ BOOKING PLATFORM</div>
    <h1 class="hero-title">
      <span class="line1">FEEL THE</span>
      <span class="line2">FIRE &amp;</span>
      <span class="line3">BEAT</span>
    </h1>
    <p class="hero-sub">Book Top DJs for Weddings · Clubs · Corporate · Festivals</p>
    <div class="hero-btns">
      <a href="#booking" class="btn-primary">🎵 BOOK A DJ NOW</a>
      <a href="#djs" class="btn-outline">EXPLORE DJs</a>
    </div>
  </div>
  <!-- EQ BARS -->
  <div class="eq-container" id="eq-bars"></div>
</section>

<!-- STATS -->
<div id="stats">
  <div class="stats-inner">
    <div class="stat-item">
      <div class="stat-num" data-target="200">0</div>
      <div class="stat-label">+ DJs</div>
    </div>
    <div class="stat-item">
      <div class="stat-num" data-target="50000">0</div>
      <div class="stat-label">Events Rocked</div>
    </div>
    <div class="stat-item">
      <div class="stat-num" data-target="38">0</div>
      <div class="stat-label">Cities Covered</div>
    </div>
    <div class="stat-item">
      <div class="stat-num" data-target="99">0</div>
      <div class="stat-label">% Satisfaction</div>
    </div>
  </div>
</div>

<!-- GENRE TICKER -->
<div class="ticker-wrap">
  <div class="ticker" id="genre-ticker"></div>
</div>

<!-- PACKAGES -->
<section id="packages" style="padding: 5rem 2rem; max-width: 1200px; margin: 0 auto;">
  <div class="section-header reveal">
    <div class="section-badge">// 02 — PACKAGES</div>
    <h2 class="section-title">CHOOSE YOUR <span class="accent">FIRE PACKAGE</span></h2>
  </div>
  <div class="packages-grid" id="packages-grid"></div>
</section>

<!-- DJs -->
<section id="djs" style="padding: 5rem 2rem; max-width: 1200px; margin: 0 auto; background: rgba(10,3,0,0.5);">
  <div class="section-header reveal">
    <div class="section-badge">// 03 — ARTISTS</div>
    <h2 class="section-title">FEATURED <span class="accent">DJs</span></h2>
  </div>
  <div class="djs-grid" id="djs-grid"></div>
</section>

<!-- EVENTS -->
<section id="events" style="padding: 5rem 2rem; max-width: 1200px; margin: 0 auto;">
  <div class="section-header reveal">
    <div class="section-badge">// 04 — CALENDAR</div>
    <h2 class="section-title">UPCOMING <span class="accent">EVENTS</span></h2>
  </div>
  <div class="events-table-wrap reveal">
    <table class="events-table">
      <thead>
        <tr>
          <th>Date</th>
          <th>Event</th>
          <th>Venue</th>
          <th>Lineup</th>
          <th>Tickets</th>
          <th>Action</th>
        </tr>
      </thead>
      <tbody id="events-tbody"></tbody>
    </table>
  </div>
</section>

<!-- BOOKING FORM -->
<section id="booking" style="padding: 5rem 2rem;">
  <div style="max-width: 1200px; margin: 0 auto;">
    <div class="section-header reveal">
      <div class="section-badge">// 05 — BOOK NOW</div>
      <h2 class="section-title">BOOK YOUR <span class="accent">DJ</span></h2>
    </div>
    <div class="booking-wrap reveal">
      <form id="booking-form" onsubmit="submitBooking(event)">
        <div class="form-grid">
          <div class="form-group">
            <label class="form-label">Full Name *</label>
            <input type="text" class="form-input" id="b-name" required placeholder="Your Name">
          </div>
          <div class="form-group">
            <label class="form-label">Phone / WhatsApp *</label>
            <input type="tel" class="form-input" id="b-phone" required placeholder="+91 76049 73059">
          </div>
          <div class="form-group">
            <label class="form-label">Email</label>
            <input type="email" class="form-input" id="b-email" placeholder="your@email.com">
          </div>
          <div class="form-group">
            <label class="form-label">Event Date *</label>
            <input type="date" class="form-input" id="b-date" required>
          </div>
          <div class="form-group">
            <label class="form-label">Event Type *</label>
            <select class="form-select" id="b-type" required>
              <option value="">Select Event Type</option>
              <option>Wedding</option>
              <option>Birthday Party</option>
              <option>Corporate Event</option>
              <option>Club Night</option>
              <option>Festival</option>
              <option>Engagement</option>
              <option>Anniversary</option>
              <option>Private Party</option>
              <option>Other</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">Number of Guests</label>
            <input type="number" class="form-input" id="b-guests" placeholder="100">
          </div>
          <div class="form-group">
            <label class="form-label">Preferred DJ</label>
            <select class="form-select" id="b-dj">
              <option value="">Any Available DJ</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">Genre Preference</label>
            <select class="form-select" id="b-genre">
              <option value="">No Preference</option>
              <option>EDM / Electronic</option>
              <option>Hip-Hop / Trap</option>
              <option>Bollywood / Hindi</option>
              <option>House / Techno</option>
              <option>Bhangra / Punjabi</option>
              <option>R&amp;B / Soul</option>
              <option>Dubstep / Bass</option>
              <option>Latin / Afrobeats</option>
              <option>Classical / Lounge</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">Package</label>
            <select class="form-select" id="b-package">
              <option value="">Choose Package</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">Venue / Location</label>
            <input type="text" class="form-input" id="b-venue" placeholder="Event venue or city">
          </div>
          <div class="form-group form-full">
            <label class="form-label">Additional Notes</label>
            <textarea class="form-textarea" id="b-notes" placeholder="Special requirements, theme, etc."></textarea>
          </div>
        </div>
        <div style="display: flex; gap: 1rem; flex-wrap: wrap; margin-top: 1rem;">
          <button type="submit" class="btn-primary">🔥 SUBMIT BOOKING</button>
          <a id="wa-booking-btn" href="#" target="_blank" class="btn-outline" style="line-height:1.2; padding-top:.9rem;">💬 BOOK VIA WHATSAPP</a>
        </div>
      </form>
    </div>
  </div>
</section>

<!-- VIDEO GALLERY -->
<section id="gallery" style="padding: 5rem 2rem; max-width: 1200px; margin: 0 auto;">
  <div class="section-header reveal">
    <div class="section-badge">// 06 — GALLERY</div>
    <h2 class="section-title">DJ SET <span class="accent">VIDEOS</span></h2>
    <p style="color:var(--muted); margin-top:1rem; letter-spacing:2px; text-transform:uppercase; font-size:.85rem;">
      Gallery videos and images are managed only from the Admin Panel.
    </p>
  </div>

  <!-- Public users can only view gallery media. Upload is available only inside Admin → Gallery. -->
  <div class="gallery-grid" id="gallery-grid"></div>
</section>

<!-- CONTACT -->
<section id="contact" style="padding: 5rem 2rem; background: rgba(10,3,0,0.6);">
  <div style="max-width: 1200px; margin: 0 auto;">
    <div class="section-header reveal">
      <div class="section-badge">// 07 — CONTACT</div>
      <h2 class="section-title">GET IN <span class="accent">TOUCH</span></h2>
    </div>
    <div class="contact-cards">
      <div class="contact-card reveal">
        <div class="contact-icon">💬</div>
        <div class="contact-name">WHATSAPP</div>
        <div class="contact-val" id="contact-phone">+91 76049 73059</div>
        <a href="https://wa.me/917604973059?text=Hi! I want to book a DJ" target="_blank" class="contact-btn wa" id="contact-wa-btn">CHAT NOW</a>
      </div>
      <div class="contact-card reveal">
        <div class="contact-icon">📧</div>
        <div class="contact-name">EMAIL</div>
        <div class="contact-val" id="contact-email">booking@djash.in</div>
        <a href="mailto:booking@djash.in" class="contact-btn em" id="contact-email-btn">SEND EMAIL</a>
      </div>
      <div class="contact-card reveal">
        <div class="contact-icon">📍</div>
        <div class="contact-name">LOCATION</div>
        <div class="contact-val" id="contact-location">Batlagundu, Tamil Nadu</div>
        <a href="https://maps.google.com/?q=Batlagundu,Tamil+Nadu" target="_blank" class="contact-btn em" id="contact-map-btn" style="background: linear-gradient(135deg, #ff3c00, #ffd700);">VIEW MAP</a>
      </div>
    </div>

    <!-- Waveform decoration -->
    <div class="waveform-container" id="waveform"></div>
  </div>
</section>

<!-- FOOTER -->
<footer>
  <div class="footer-logo" id="footer-logo">🔥 DJ ASH</div>
  <div class="footer-tagline" id="footer-tagline">TURNING EVENTS INTO EXPERIENCES SINCE 2016</div>
  <div class="footer-links">
    <a href="#hero">Home</a>
    <a href="#djs">DJs</a>
    <a href="#packages">Packages</a>
    <a href="#events">Events</a>
    <a href="#booking">Booking</a>
    <a href="#contact">Contact</a>
  </div>
  <div class="social-icons">
    <a href="#" class="social-icon">📘</a>
    <a href="#" class="social-icon">📸</a>
    <a href="#" class="social-icon">🎵</a>
    <a href="#" class="social-icon">▶️</a>
    <a href="#" class="social-icon">🐦</a>
  </div>
  <div class="footer-copy" id="footer-copy">© 2024 DJ ASH — ALL RIGHTS RESERVED &nbsp;|&nbsp; BATLAGUNDU, TAMIL NADU</div>
</footer>

<!-- ADMIN PANEL -->
<div id="admin-panel">
  <div class="admin-nav">
    <span class="admin-title">⚙ ADMIN CONTROL PANEL</span>
    <button class="admin-close" onclick="closeAdmin()">✕ CLOSE</button>
  </div>
  <div class="admin-tabs" id="admin-tabs">
    <button class="admin-tab active" onclick="adminTab('bookings',this)">📋 Bookings</button>
    <button class="admin-tab" onclick="adminTab('djs',this)">🎧 DJs</button>
    <button class="admin-tab" onclick="adminTab('packages',this)">📦 Packages</button>
    <button class="admin-tab" onclick="adminTab('events',this)">📅 Events</button>
    <button class="admin-tab" onclick="adminTab('gallery',this)">🎬 Gallery</button>
    <button class="admin-tab" onclick="adminTab('media',this)">🎵 Media</button>
    <button class="admin-tab" onclick="adminTab('settings',this)">⚙️ Settings</button>
  </div>
  <div class="admin-content">

    <!-- BOOKINGS -->
    <div class="admin-section active" id="admin-bookings">
      <h3 style="font-family:'Orbitron',sans-serif; color:var(--yellow); margin-bottom:1.5rem; font-size:1rem; letter-spacing:2px;">BOOKING MANAGEMENT</h3>
      <div class="admin-table-wrap">
        <table class="admin-table" id="admin-bookings-table">
          <thead><tr>
            <th>ID</th><th>Name</th><th>Phone</th><th>Date</th><th>Event Type</th><th>Guests</th><th>DJ</th><th>Status</th><th>Actions</th>
          </tr></thead>
          <tbody id="bookings-tbody"></tbody>
        </table>
      </div>
    </div>

    <!-- DJs -->
    <div class="admin-section" id="admin-djs">
      <h3 style="font-family:'Orbitron',sans-serif; color:var(--yellow); margin-bottom:1.5rem; font-size:1rem; letter-spacing:2px;">DJ PROFILES</h3>
      <button class="btn-primary" style="margin-bottom:1.5rem; font-size:.75rem;" onclick="addDJForm()">+ ADD NEW DJ</button>
      <div id="admin-djs-list"></div>
    </div>

    <!-- PACKAGES -->
    <div class="admin-section" id="admin-packages">
      <h3 style="font-family:'Orbitron',sans-serif; color:var(--yellow); margin-bottom:1.5rem; font-size:1rem; letter-spacing:2px;">EVENT PACKAGES</h3>
      <button class="btn-primary" style="margin-bottom:1.5rem; font-size:.75rem;" onclick="addPackageForm()">+ ADD PACKAGE</button>
      <div id="admin-packages-list"></div>
    </div>

    <!-- EVENTS -->
    <div class="admin-section" id="admin-events">
      <h3 style="font-family:'Orbitron',sans-serif; color:var(--yellow); margin-bottom:1.5rem; font-size:1rem; letter-spacing:2px;">UPCOMING EVENTS</h3>
      <button class="btn-primary" style="margin-bottom:1.5rem; font-size:.75rem;" onclick="addEventForm()">+ ADD EVENT</button>
      <div id="admin-events-list"></div>
    </div>

    <!-- GALLERY -->
    <div class="admin-section" id="admin-gallery">
      <h3 style="font-family:'Orbitron',sans-serif; color:var(--yellow); margin-bottom:1.5rem; font-size:1rem; letter-spacing:2px;">GALLERY MANAGEMENT</h3>
      <div style="margin-bottom:1.5rem;">
        <div class="upload-zone" onclick="document.getElementById('admin-gallery-input').click()">
          <div class="upload-icon">🔒</div>
          <div class="upload-title">ADMIN GALLERY UPLOAD</div>
          <div class="upload-sub">Video or Image files</div>
          <div class="progress-bar-wrap" id="prog-admin"><div class="progress-bar-fill" id="prog-admin-fill"></div></div>
        </div>
        <input type="file" id="admin-gallery-input" accept="video/*,image/*" style="display:none" onchange="adminGalleryUpload(event)">
      </div>
      <div class="gallery-grid" id="admin-gallery-grid"></div>
    </div>

    <!-- MEDIA -->
    <div class="admin-section" id="admin-media">
      <h3 style="font-family:'Orbitron',sans-serif; color:var(--yellow); margin-bottom:1.5rem; font-size:1rem; letter-spacing:2px;">MEDIA MANAGEMENT</h3>
      <div style="display: grid; gap: 2rem;">
        <div>
          <div class="admin-form-group">
            <label class="admin-label">Background Music Upload</label>
            <input type="file" id="bg-music-input" accept="audio/*" class="admin-input" onchange="uploadBgMusic(event)">
          </div>
          <div id="bg-music-status" style="color:var(--muted); font-size:.8rem; margin-top:.5rem;"></div>
        </div>
        <div>
          <div class="admin-form-group">
            <label class="admin-label">Banner Image Upload</label>
            <input type="file" id="banner-input" accept="image/*" class="admin-input" onchange="uploadBanner(event)">
          </div>
          <div id="banner-status" style="color:var(--muted); font-size:.8rem; margin-top:.5rem;"></div>
        </div>
        <div>
          <div class="admin-form-group">
            <label class="admin-label">DJ Profile Image Upload</label>
            <select class="admin-select" id="dj-img-select" style="margin-bottom:.5rem;">
              <option value="">Select DJ</option>
            </select>
            <input type="file" id="dj-img-input" accept="image/*" class="admin-input" onchange="uploadDJImage(event)">
          </div>
        </div>
      </div>
    </div>

    <!-- SETTINGS -->
    <div class="admin-section" id="admin-settings">
      <h3 style="font-family:'Orbitron',sans-serif; color:var(--yellow); margin-bottom:1.5rem; font-size:1rem; letter-spacing:2px;">SITE SETTINGS</h3>
      <div style="background:rgba(255,26,0,0.05);border:1px solid var(--border);padding:1.5rem;margin-bottom:1rem;">
        <div class="admin-grid2">
          <div class="admin-form-group"><label class="admin-label">Panel / Brand Name</label><input class="admin-input" id="set-brand" placeholder="DJ ASH"></div>
          <div class="admin-form-group"><label class="admin-label">WhatsApp Number With Country Code</label><input class="admin-input" id="set-whatsapp" placeholder="917604973059"></div>
          <div class="admin-form-group"><label class="admin-label">Display Phone</label><input class="admin-input" id="set-phone" placeholder="+91 76049 73059"></div>
          <div class="admin-form-group"><label class="admin-label">Email</label><input class="admin-input" id="set-email" placeholder="booking@djash.in"></div>
          <div class="admin-form-group"><label class="admin-label">Location</label><input class="admin-input" id="set-location" placeholder="Batlagundu, Tamil Nadu"></div>
          <div class="admin-form-group"><label class="admin-label">Map URL</label><input class="admin-input" id="set-map" placeholder="https://maps.google.com/?q=Batlagundu,Tamil+Nadu"></div>
        </div>
        <div class="admin-form-group"><label class="admin-label">Footer Tagline</label><input class="admin-input" id="set-tagline" placeholder="TURNING EVENTS INTO EXPERIENCES SINCE 2016"></div>
        <button class="admin-btn save" onclick="saveSettings()" style="margin-top:.5rem">SAVE SITE SETTINGS</button>
      </div>
      <p style="color:var(--muted);font-size:.85rem;line-height:1.5;">Change name, WhatsApp, phone, email and location here. It updates navbar, contact section, footer, WhatsApp booking link and browser title.</p>
    </div>

  </div>
</div>

<!-- VIDEO MODAL -->
<div class="modal-overlay" id="video-modal">
  <div class="modal-content">
    <button class="modal-close" onclick="closeModal()">✕</button>
    <div id="modal-body"></div>
  </div>
</div>

<!-- ADMIN LOGIN MODAL -->
<div class="modal-overlay" id="login-modal">
  <div class="modal-content" style="max-width:400px;">
    <button class="modal-close" onclick="document.getElementById('login-modal').classList.remove('active')">✕</button>
    <h3 style="font-family:'Orbitron',sans-serif; color:var(--yellow); margin-bottom:1.5rem; letter-spacing:2px;">ADMIN LOGIN</h3>
    <div class="admin-form-group">
      <label class="admin-label">Username</label>
      <input type="text" class="admin-input" id="admin-user" placeholder="admin">
    </div>
    <div class="admin-form-group">
      <label class="admin-label">Password</label>
      <input type="password" class="admin-input" id="admin-pass" placeholder="••••••••">
    </div>
    <button class="btn-primary" onclick="doLogin()" style="width:100%; margin-top:1rem;">LOGIN</button>
  </div>
</div>

<script>
// ── DATA ──
let siteData = {{ data|tojson }};
let isAdmin = {{ 'true' if admin else 'false' }};

function getSettings() {
  if (!siteData.settings) siteData.settings = {};
  return Object.assign({
    brand_name: 'DJ ASH',
    phone: '+91 76049 73059',
    whatsapp: '917604973059',
    email: 'booking@djash.in',
    location: 'Batlagundu, Tamil Nadu',
    map_url: 'https://maps.google.com/?q=Batlagundu,Tamil+Nadu',
    tagline: 'TURNING EVENTS INTO EXPERIENCES SINCE 2016'
  }, siteData.settings);
}
function cleanWhatsAppNumber(v) { return String(v || '').replace(/\D/g, ''); }
function applySiteSettings() {
  const st = getSettings();
  const brand = st.brand_name || 'DJ ASH';
  const wa = cleanWhatsAppNumber(st.whatsapp || st.phone);
  document.title = `${brand} — Premier DJ Booking Platform`;
  const setText = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
  setText('brand-logo', `🔥 ${brand}`);
  setText('footer-logo', `🔥 ${brand}`);
  setText('footer-tagline', st.tagline || '');
  setText('footer-copy', `© 2024 ${brand} — ALL RIGHTS RESERVED  |  ${String(st.location || '').toUpperCase()}`);
  setText('contact-phone', st.phone || '');
  setText('contact-email', st.email || '');
  setText('contact-location', st.location || '');
  const waBtn = document.getElementById('contact-wa-btn');
  if (waBtn) waBtn.href = `https://wa.me/${wa}?text=${encodeURIComponent('Hi! I want to book a DJ')}`;
  const emailBtn = document.getElementById('contact-email-btn');
  if (emailBtn) emailBtn.href = `mailto:${st.email || ''}`;
  const mapBtn = document.getElementById('contact-map-btn');
  if (mapBtn) mapBtn.href = st.map_url || `https://maps.google.com/?q=${encodeURIComponent(st.location || '')}`;
  updateWALink();
}
function loadSettingsForm() {
  const st = getSettings();
  const vals = { 'set-brand': st.brand_name, 'set-whatsapp': st.whatsapp, 'set-phone': st.phone, 'set-email': st.email, 'set-location': st.location, 'set-map': st.map_url, 'set-tagline': st.tagline };
  Object.entries(vals).forEach(([id, val]) => { const el = document.getElementById(id); if (el) el.value = val || ''; });
}
async function saveSettings() {
  const settings = {
    brand_name: document.getElementById('set-brand').value.trim() || 'DJ ASH',
    whatsapp: cleanWhatsAppNumber(document.getElementById('set-whatsapp').value),
    phone: document.getElementById('set-phone').value.trim(),
    email: document.getElementById('set-email').value.trim(),
    location: document.getElementById('set-location').value.trim(),
    map_url: document.getElementById('set-map').value.trim(),
    tagline: document.getElementById('set-tagline').value.trim()
  };
  const res = await fetch('/admin/settings/update', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(settings) });
  const r = await res.json();
  if (r.success) {
    siteData.settings = r.settings;
    applySiteSettings();
    showNotif('✅ SAVED', 'Site settings updated', true);
  } else showNotif('ERROR', r.error || 'Settings not saved', false);
}


// ── CURSOR ──
const cur = document.getElementById('cursor');
const ring = document.getElementById('cursor-ring');
document.addEventListener('mousemove', e => {
  cur.style.left = e.clientX + 'px';
  cur.style.top = e.clientY + 'px';
  setTimeout(() => {
    ring.style.left = e.clientX + 'px';
    ring.style.top = e.clientY + 'px';
  }, 80);
});
document.querySelectorAll('a,button,.dj-card,.package-card').forEach(el => {
  el.addEventListener('mouseenter', () => { cur.style.transform = 'translate(-50%,-50%) scale(2)'; ring.style.transform = 'translate(-50%,-50%) scale(1.5)'; });
  el.addEventListener('mouseleave', () => { cur.style.transform = 'translate(-50%,-50%) scale(1)'; ring.style.transform = 'translate(-50%,-50%) scale(1)'; });
});

// ── EQ BARS ──
function buildEQ() {
  const c = document.getElementById('eq-bars');
  const bars = 80;
  const colors = ['#ff1a00','#ff3c00','#ff6600','#ffd700','#ffaa00','#ff1a00'];
  for (let i = 0; i < bars; i++) {
    const b = document.createElement('div');
    b.className = 'eq-bar';
    const h = Math.random() * 70 + 10;
    const min = Math.random() * 15 + 5;
    const dur = (Math.random() * .6 + .3).toFixed(2);
    const color = colors[Math.floor(Math.random() * colors.length)];
    b.style.cssText = `--min:${min}px; --max:${h}px; --dur:${dur}s; background:${color}; box-shadow: 0 0 6px ${color}66;`;
    c.appendChild(b);
  }
}
buildEQ();

// ── WAVEFORM ──
function buildWave() {
  const c = document.getElementById('waveform');
  for (let i = 0; i < 60; i++) {
    const b = document.createElement('div');
    b.className = 'wave-bar';
    const mn = Math.random() * 4 + 2, mx = Math.random() * 28 + 6;
    const dur = (Math.random() * .5 + .3).toFixed(2);
    const col = Math.random() > .5 ? '#ff1a00' : '#ffd700';
    b.style.cssText = `--min:${mn}px; --max:${mx}px; --dur:${dur}s; background:${col};`;
    c.appendChild(b);
  }
}
buildWave();

// ── TICKER ──
function buildTicker() {
  const genres = ['EDM','Hip-Hop','Bollywood','House','Techno','Trance','Dubstep','R&B','Bhangra','Latin','Afrobeats','Trap','Bass','Soul','Reggaeton'];
  const t = document.getElementById('genre-ticker');
  const content = genres.map(g => `<span>${g}</span><span class="ticker-dot">◆</span>`).join('');
  t.innerHTML = content + content;
}
buildTicker();

// ── STATS COUNTER ──
function animateCounters() {
  document.querySelectorAll('[data-target]').forEach(el => {
    const target = parseInt(el.dataset.target);
    let current = 0;
    const step = target / 60;
    const timer = setInterval(() => {
      current += step;
      if (current >= target) { current = target; clearInterval(timer); }
      el.textContent = target >= 1000 ? Math.floor(current).toLocaleString() : Math.floor(current);
    }, 25);
  });
}
setTimeout(animateCounters, 500);

// ── SCROLL REVEAL ──
const revealObs = new IntersectionObserver(entries => {
  entries.forEach(e => { if (e.isIntersecting) e.target.classList.add('visible'); });
}, { threshold: 0.1 });
document.querySelectorAll('.reveal').forEach(el => revealObs.observe(el));

// ── RENDER PACKAGES ──
function renderPackages() {
  const g = document.getElementById('packages-grid');
  g.innerHTML = siteData.packages.map(p => `
    <div class="package-card ${p.popular ? 'popular' : ''} reveal" style="border-top-color:${p.color||'var(--red)'}">
      ${p.popular ? '<span class="popular-badge">🔥 MOST POPULAR</span>' : ''}
      <div class="pkg-name">${p.name}</div>
      <div class="pkg-price">${p.price}</div>
      <div class="pkg-duration">⏱ ${p.duration}</div>
      <ul class="pkg-features">${p.features.map(f=>`<li>${f}</li>`).join('')}</ul>
      <button class="btn-primary" style="width:100%;font-size:.75rem;" onclick="bookPackage('${p.id}')">BOOK THIS PACKAGE</button>
    </div>
  `).join('');
  document.querySelectorAll('.reveal').forEach(el => revealObs.observe(el));
}

// ── RENDER DJs ──
function renderDJs() {
  const g = document.getElementById('djs-grid');
  g.innerHTML = siteData.djs.map(dj => `
    <div class="dj-card reveal" style="border-left-color:${dj.color}; --dj-color:${dj.color};">
      <div class="dj-avail ${dj.available ? 'available' : 'booked'}">${dj.available ? '● AVAILABLE' : '● BOOKED'}</div>
      <div class="dj-header">
        <div class="dj-avatar" style="border:2px solid ${dj.color}">
          ${dj.image ? `<img src="${dj.image}" alt="${dj.name}">` : dj.name.replace('DJ ','').substring(0,2)}
        </div>
        <div>
          <div class="dj-name" style="color:${dj.color}">${dj.name}</div>
          <div class="dj-location">📍 ${dj.location}</div>
        </div>
      </div>
      <div class="dj-genres">${dj.genres.map(g=>`<span class="genre-tag">${g}</span>`).join('')}</div>
      <div class="dj-meta">
        <div class="dj-meta-item"><div class="dj-meta-val" style="color:${dj.color}">${dj.rating}</div><div class="dj-meta-lbl">Rating</div></div>
        <div class="dj-meta-item"><div class="dj-meta-val" style="color:${dj.color}">${dj.events}+</div><div class="dj-meta-lbl">Events</div></div>
        <div class="dj-meta-item"><div class="dj-meta-val" style="color:${dj.color}">★★★★★</div><div class="dj-meta-lbl">Reviews</div></div>
      </div>
      <div class="dj-price">From ${dj.price}</div>
      <button class="btn-primary" style="width:100%;font-size:.75rem;" onclick="bookDJ('${dj.id}')">BOOK ${dj.name}</button>
    </div>
  `).join('');
  // Update DJ select in booking form
  const sel = document.getElementById('b-dj');
  sel.innerHTML = '<option value="">Any Available DJ</option>' +
    siteData.djs.map(d => `<option value="${d.id}">${d.name} - ${d.price}</option>`).join('');
  document.querySelectorAll('.reveal').forEach(el => revealObs.observe(el));
}

// ── RENDER EVENTS ──
function renderEvents() {
  const tbody = document.getElementById('events-tbody');
  tbody.innerHTML = siteData.events.map(ev => `
    <tr>
      <td class="event-date">${ev.date}</td>
      <td style="font-weight:700;color:var(--yellow)">${ev.name}</td>
      <td>📍 ${ev.venue}</td>
      <td style="color:var(--muted)">${ev.lineup}</td>
      <td style="color:var(--red);font-weight:700">${ev.tickets}</td>
      <td><a href="${ev.link}" class="btn-outline" style="font-size:.7rem; padding:.4rem 1rem;">GET TICKETS</a></td>
    </tr>
  `).join('');
}

// ── RENDER GALLERY ──
function renderGallery() {
  const g = document.getElementById('gallery-grid');
  g.innerHTML = siteData.gallery.map((item, i) => `
    <div class="gallery-item" onclick="openModal('${item.type}','${item.url}')">
      ${item.type === 'video' ? `<video src="${item.url}" muted></video>` :
        item.type === 'image' ? `<img src="${item.url}" alt="Gallery">` :
        `<div style="display:flex;align-items:center;justify-content:center;height:100%;flex-direction:column;gap:.5rem"><div style="font-size:2rem">▶️</div><div style="font-size:.7rem;color:var(--muted);letter-spacing:1px">YOUTUBE</div></div>`}
      <div class="gallery-play">▶</div>
    </div>
  `).join('');
}

// ── PACKAGES IN FORM ──
function renderPackageSelect() {
  const sel = document.getElementById('b-package');
  sel.innerHTML = '<option value="">Choose Package</option>' +
    siteData.packages.map(p => `<option value="${p.id}">${p.name} — ${p.price}</option>`).join('');
}

// ── INIT ──
function init() {
  applySiteSettings();
  renderPackages();
  renderDJs();
  renderEvents();
  renderGallery();
  renderPackageSelect();
  loadBgMusic();
  // Admin button is hidden from main panel. Open /admin directly to access the admin login/panel.
  if (window.location.pathname.replace(/\/+$/, '') === '/admin') {
    setTimeout(openAdmin, 250);
  }
}
init();

// ── BOOKING ──
function bookDJ(id) {
  const dj = siteData.djs.find(d => d.id === id);
  if (dj) {
    document.getElementById('b-dj').value = id;
    document.getElementById('booking').scrollIntoView({ behavior: 'smooth' });
    updateWALink();
  }
}
function bookPackage(id) {
  document.getElementById('b-package').value = id;
  document.getElementById('booking').scrollIntoView({ behavior: 'smooth' });
}

function updateWALink() {
  const name = document.getElementById('b-name').value;
  const phone = document.getElementById('b-phone').value;
  const date = document.getElementById('b-date').value;
  const type = document.getElementById('b-type').value;
  const djSel = document.getElementById('b-dj');
  const djName = djSel.options[djSel.selectedIndex]?.text || 'Any DJ';
  const msg = encodeURIComponent(`Hi ${getSettings().brand_name || 'DJ ASH'}! I want to book a DJ.\nName: ${name || 'N/A'}\nPhone: ${phone || 'N/A'}\nDate: ${date || 'N/A'}\nEvent: ${type || 'N/A'}\nDJ Preference: ${djName}`);
  document.getElementById('wa-booking-btn').href = `https://wa.me/${cleanWhatsAppNumber(getSettings().whatsapp || getSettings().phone)}?text=${msg}`;
}
document.querySelectorAll('#b-name,#b-phone,#b-date,#b-type,#b-dj').forEach(el => el.addEventListener('input', updateWALink));

async function submitBooking(e) {
  e.preventDefault();
  const data = {
    name: document.getElementById('b-name').value,
    phone: document.getElementById('b-phone').value,
    email: document.getElementById('b-email').value,
    date: document.getElementById('b-date').value,
    type: document.getElementById('b-type').value,
    guests: document.getElementById('b-guests').value,
    dj: document.getElementById('b-dj').value,
    genre: document.getElementById('b-genre').value,
    package: document.getElementById('b-package').value,
    venue: document.getElementById('b-venue').value,
    notes: document.getElementById('b-notes').value
  };
  try {
    const res = await fetch('/api/booking', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(data) });
    const r = await res.json();
    if (r.success) {
      showNotif('🔥 BOOKING RECEIVED!', `Thank you ${data.name}! We'll contact you at ${data.phone} shortly.`, true);
      document.getElementById('booking-form').reset();
      siteData.bookings = r.bookings;
    } else {
      showNotif('ERROR', r.error || 'Booking failed', false);
    }
  } catch { showNotif('ERROR', 'Network error. Please try again.', false); }
}

// ── PUBLIC UPLOAD DISABLED ──
// Upload controls were removed from the public Gallery section.
// Only Admin → Gallery can upload/delete media using the protected /admin/gallery/upload route.
function switchUploadTab() { showNotif('ADMIN ONLY', 'Upload is available only inside the Admin Panel.', false); }
function handleDrag(e) { if (e) e.preventDefault(); }
function handleDrop(e) { if (e) e.preventDefault(); showNotif('ADMIN ONLY', 'Upload is available only inside the Admin Panel.', false); }
function handleFileSelect() { showNotif('ADMIN ONLY', 'Upload is available only inside the Admin Panel.', false); }
function simulateUpload() { showNotif('ADMIN ONLY', 'Upload is available only inside the Admin Panel.', false); }
function addYouTube() { showNotif('ADMIN ONLY', 'Add videos from Admin → Gallery.', false); }
function extractYTId(url) {
  const m = String(url || '').match(/(?:youtube\.com\/watch\?v=|youtu\.be\/)([a-zA-Z0-9_-]{11})/);
  return m ? m[1] : null;
}

// ── MODAL ──
function openModal(type, url) {
  const body = document.getElementById('modal-body');
  if (type === 'video') body.innerHTML = `<video src="${url}" controls autoplay style="width:100%;max-height:60vh;"></video>`;
  else if (type === 'image') body.innerHTML = `<img src="${url}" style="width:100%;max-height:70vh;object-fit:contain;">`;
  else body.innerHTML = `<iframe src="${url}" frameborder="0" allowfullscreen style="width:100%;aspect-ratio:16/9;"></iframe>`;
  document.getElementById('video-modal').classList.add('active');
}
function closeModal() {
  document.getElementById('video-modal').classList.remove('active');
  document.getElementById('modal-body').innerHTML = '';
}

// ── NOTIFICATION ──
let notifTimer;
function showNotif(title, msg, success) {
  const n = document.getElementById('notif');
  document.getElementById('notif-title').textContent = title;
  document.getElementById('notif-msg').textContent = msg;
  n.className = 'notif active' + (success ? ' success' : '');
  clearTimeout(notifTimer);
  notifTimer = setTimeout(() => n.classList.remove('active'), 4000);
}

// ── MUSIC ──
let musicPlaying = false;
function loadBgMusic() {
  if (siteData.bg_music) {
    const audio = document.getElementById('bg-audio');
    audio.src = siteData.bg_music;
    audio.loop = true;
    audio.volume = .5;
    document.getElementById('music-player').classList.add('active');
    document.getElementById('player-title').textContent = (getSettings().brand_name || 'DJ ASH') + ' MIX';
  }
}
function toggleMusic() {
  const audio = document.getElementById('bg-audio');
  const btn = document.getElementById('play-pause-btn');
  if (musicPlaying) { audio.pause(); btn.textContent = '▶'; musicPlaying = false; }
  else { audio.play(); btn.textContent = '⏸'; musicPlaying = true; }
}
function setVolume(v) { document.getElementById('bg-audio').volume = v; }

// ── NAVBAR ──
function toggleMenu() {
  document.getElementById('nav-links').classList.toggle('open');
}
window.addEventListener('scroll', () => {
  const nav = document.getElementById('navbar');
  nav.style.background = window.scrollY > 50 ? 'rgba(5,0,0,0.97)' : 'rgba(10,0,0,0.85)';
});

// ── ADMIN ──
function openAdmin() {
  if (isAdmin) {
    document.getElementById('admin-panel').classList.add('active');
    loadAdminData();
  } else {
    document.getElementById('login-modal').classList.add('active');
  }
}
function closeAdmin() { document.getElementById('admin-panel').classList.remove('active'); }

async function doLogin() {
  const u = document.getElementById('admin-user').value;
  const p = document.getElementById('admin-pass').value;
  const res = await fetch('/admin/login', { method: 'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({username:u,password:p}) });
  const r = await res.json();
  if (r.success) {
    isAdmin = true;
    document.getElementById('login-modal').classList.remove('active');
    document.getElementById('admin-panel').classList.add('active');
    loadAdminData();
  } else {
    showNotif('ERROR', 'Invalid credentials', false);
  }
}

function adminTab(tab, btn) {
  document.querySelectorAll('.admin-section').forEach(s => s.classList.remove('active'));
  document.querySelectorAll('.admin-tab').forEach(t => t.classList.remove('active'));
  document.getElementById('admin-' + tab).classList.add('active');
  btn.classList.add('active');
}

function loadAdminData() {
  renderAdminBookings();
  renderAdminDJs();
  renderAdminPackages();
  renderAdminEvents();
  renderAdminGallery();
  // populate DJ select in media tab
  const sel = document.getElementById('dj-img-select');
  sel.innerHTML = '<option value="">Select DJ</option>' + siteData.djs.map(d => `<option value="${d.id}">${d.name}</option>`).join('');
  loadSettingsForm();
}

// ADMIN BOOKINGS
function renderAdminBookings() {
  const tbody = document.getElementById('bookings-tbody');
  if (!siteData.bookings || !siteData.bookings.length) {
    tbody.innerHTML = '<tr><td colspan="9" style="text-align:center;color:var(--muted);padding:2rem;">No bookings yet</td></tr>';
    return;
  }
  tbody.innerHTML = siteData.bookings.map(b => `
    <tr id="brow-${b.id}">
      <td style="font-size:.7rem;color:var(--muted)">#${b.id.substring(0,6)}</td>
      <td><input class="admin-input" style="padding:.3rem;width:120px;" value="${b.name}" onchange="updateBooking('${b.id}','name',this.value)"></td>
      <td><input class="admin-input" style="padding:.3rem;width:120px;" value="${b.phone}" onchange="updateBooking('${b.id}','phone',this.value)"></td>
      <td><input type="date" class="admin-input" style="padding:.3rem;" value="${b.date}" onchange="updateBooking('${b.id}','date',this.value)"></td>
      <td><input class="admin-input" style="padding:.3rem;width:100px;" value="${b.type}" onchange="updateBooking('${b.id}','type',this.value)"></td>
      <td><input type="number" class="admin-input" style="padding:.3rem;width:60px;" value="${b.guests||''}" onchange="updateBooking('${b.id}','guests',this.value)"></td>
      <td><input class="admin-input" style="padding:.3rem;width:100px;" value="${b.dj||''}" onchange="updateBooking('${b.id}','dj',this.value)"></td>
      <td>
        <select class="admin-select" style="padding:.3rem;" onchange="updateBooking('${b.id}','status',this.value)">
          <option ${b.status==='pending'?'selected':''}>pending</option>
          <option ${b.status==='confirmed'?'selected':''}>confirmed</option>
          <option ${b.status==='cancelled'?'selected':''}>cancelled</option>
        </select>
      </td>
      <td style="display:flex;gap:.4rem;flex-wrap:wrap;">
        <button class="admin-btn save" onclick="saveBooking('${b.id}')">SAVE</button>
        <button class="admin-btn del" onclick="deleteBooking('${b.id}')">DEL</button>
      </td>
    </tr>
  `).join('');
}

async function updateBooking(id, field, value) {
  const b = siteData.bookings.find(b => b.id === id);
  if (b) b[field] = value;
}

async function saveBooking(id) {
  const b = siteData.bookings.find(b => b.id === id);
  const res = await fetch('/admin/booking/update', { method: 'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(b) });
  const r = await res.json();
  if (r.success) showNotif('✅ SAVED', 'Booking updated successfully', true);
  else showNotif('ERROR', r.error, false);
}

async function deleteBooking(id) {
  if (!confirm('Delete this booking?')) return;
  const res = await fetch('/admin/booking/delete', { method: 'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({id}) });
  const r = await res.json();
  if (r.success) {
    siteData.bookings = siteData.bookings.filter(b => b.id !== id);
    renderAdminBookings();
    showNotif('🗑 DELETED', 'Booking removed', true);
  }
}

// ADMIN DJs
function renderAdminDJs() {
  const list = document.getElementById('admin-djs-list');
  list.innerHTML = siteData.djs.map(dj => `
    <div style="background:rgba(255,26,0,0.05);border:1px solid var(--border);padding:1.5rem;margin-bottom:1rem;border-left:3px solid ${dj.color}">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:1rem">
        <span style="font-family:'Orbitron',sans-serif;font-size:.9rem;color:${dj.color}">${dj.name}</span>
        <button class="admin-btn del" onclick="deleteDJ('${dj.id}')">DELETE</button>
      </div>
      <div class="admin-grid2">
        <div class="admin-form-group"><label class="admin-label">Name</label><input class="admin-input" value="${dj.name}" onchange="updateDJ('${dj.id}','name',this.value)"></div>
        <div class="admin-form-group"><label class="admin-label">Location</label><input class="admin-input" value="${dj.location}" onchange="updateDJ('${dj.id}','location',this.value)"></div>
        <div class="admin-form-group"><label class="admin-label">Phone</label><input class="admin-input" value="${dj.phone}" onchange="updateDJ('${dj.id}','phone',this.value)"></div>
        <div class="admin-form-group"><label class="admin-label">Price From</label><input class="admin-input" value="${dj.price}" onchange="updateDJ('${dj.id}','price',this.value)"></div>
        <div class="admin-form-group"><label class="admin-label">Genres (comma separated)</label><input class="admin-input" value="${dj.genres.join(',')}" onchange="updateDJ('${dj.id}','genres',this.value.split(','))"></div>
        <div class="admin-form-group"><label class="admin-label">Color</label><input type="color" class="admin-input" value="${dj.color}" onchange="updateDJ('${dj.id}','color',this.value)" style="height:42px;cursor:pointer;"></div>
        <div class="admin-form-group"><label class="admin-label">Rating</label><input type="number" step="0.1" min="0" max="5" class="admin-input" value="${dj.rating}" onchange="updateDJ('${dj.id}','rating',parseFloat(this.value))"></div>
        <div class="admin-form-group"><label class="admin-label">Available</label><select class="admin-select" onchange="updateDJ('${dj.id}','available',this.value==='true')"><option ${dj.available?'selected':''} value="true">Yes</option><option ${!dj.available?'selected':''} value="false">No</option></select></div>
      </div>
      <div class="admin-form-group"><label class="admin-label">Bio</label><textarea class="admin-textarea" onchange="updateDJ('${dj.id}','bio',this.value)">${dj.bio}</textarea></div>
      <button class="admin-btn save" onclick="saveDJ('${dj.id}')" style="margin-top:.5rem">SAVE CHANGES</button>
    </div>
  `).join('');
}

function updateDJ(id, field, value) {
  const dj = siteData.djs.find(d => d.id === id);
  if (dj) dj[field] = value;
}

async function saveDJ(id) {
  const dj = siteData.djs.find(d => d.id === id);
  const res = await fetch('/admin/dj/update', { method: 'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(dj) });
  const r = await res.json();
  if (r.success) { renderDJs(); showNotif('✅ SAVED', 'DJ profile updated', true); }
  else showNotif('ERROR', r.error, false);
}

async function deleteDJ(id) {
  if (!confirm('Delete DJ?')) return;
  const res = await fetch('/admin/dj/delete', { method: 'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({id}) });
  const r = await res.json();
  if (r.success) {
    siteData.djs = siteData.djs.filter(d => d.id !== id);
    renderAdminDJs(); renderDJs();
    showNotif('🗑 DELETED', 'DJ removed', true);
  }
}

function addDJForm() {
  const id = 'dj_' + Date.now();
  const newDJ = { id, name: 'NEW DJ', location: '', phone: '', whatsapp: '', genres: ['EDM'], rating: 4.5, events: 0, price: '₹10,000', available: true, color: '#ff3c00', bio: '', image: '' };
  siteData.djs.push(newDJ);
  renderAdminDJs();
  saveDJ(id);
}

// ADMIN PACKAGES
function renderAdminPackages() {
  const list = document.getElementById('admin-packages-list');
  list.innerHTML = siteData.packages.map(p => `
    <div style="background:rgba(255,26,0,0.05);border:1px solid var(--border);padding:1.5rem;margin-bottom:1rem;border-left:3px solid ${p.color||'var(--red)'}">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:1rem">
        <span style="font-family:'Orbitron',sans-serif;font-size:.9rem;color:var(--yellow)">${p.name}</span>
        <button class="admin-btn del" onclick="deletePkg('${p.id}')">DELETE</button>
      </div>
      <div class="admin-grid2">
        <div class="admin-form-group"><label class="admin-label">Name</label><input class="admin-input" value="${p.name}" onchange="updatePkg('${p.id}','name',this.value)"></div>
        <div class="admin-form-group"><label class="admin-label">Price</label><input class="admin-input" value="${p.price}" onchange="updatePkg('${p.id}','price',this.value)"></div>
        <div class="admin-form-group"><label class="admin-label">Duration</label><input class="admin-input" value="${p.duration}" onchange="updatePkg('${p.id}','duration',this.value)"></div>
        <div class="admin-form-group"><label class="admin-label">Popular</label><select class="admin-select" onchange="updatePkg('${p.id}','popular',this.value==='true')"><option ${p.popular?'selected':''} value="true">Yes</option><option ${!p.popular?'selected':''} value="false">No</option></select></div>
      </div>
      <div class="admin-form-group"><label class="admin-label">Features (one per line)</label><textarea class="admin-textarea" onchange="updatePkg('${p.id}','features',this.value.split('\\n').filter(f=>f.trim()))">${p.features.join('\n')}</textarea></div>
      <button class="admin-btn save" onclick="savePkg('${p.id}')" style="margin-top:.5rem">SAVE CHANGES</button>
    </div>
  `).join('');
}

function updatePkg(id, field, value) {
  const p = siteData.packages.find(p => p.id === id);
  if (p) p[field] = value;
}

async function savePkg(id) {
  const p = siteData.packages.find(p => p.id === id);
  const res = await fetch('/admin/package/update', { method: 'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(p) });
  const r = await res.json();
  if (r.success) { renderPackages(); renderPackageSelect(); showNotif('✅ SAVED', 'Package updated', true); }
}

async function deletePkg(id) {
  if (!confirm('Delete package?')) return;
  const res = await fetch('/admin/package/delete', { method: 'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({id}) });
  const r = await res.json();
  if (r.success) {
    siteData.packages = siteData.packages.filter(p => p.id !== id);
    renderAdminPackages(); renderPackages(); renderPackageSelect();
    showNotif('🗑 DELETED', 'Package removed', true);
  }
}

function addPackageForm() {
  const id = 'pkg_' + Date.now();
  const p = { id, name: 'NEW PACKAGE', price: '₹10,000', duration: '4 Hours', features: ['1 DJ', 'Sound System'], popular: false, color: '#ff3c00' };
  siteData.packages.push(p);
  renderAdminPackages();
  savePkg(id);
}

// ADMIN EVENTS
function renderAdminEvents() {
  const list = document.getElementById('admin-events-list');
  list.innerHTML = siteData.events.map(ev => `
    <div style="background:rgba(255,26,0,0.05);border:1px solid var(--border);padding:1.5rem;margin-bottom:1rem;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:1rem">
        <span style="font-family:'Orbitron',sans-serif;font-size:.9rem;color:var(--yellow)">${ev.name}</span>
        <button class="admin-btn del" onclick="deleteEvent('${ev.id}')">DELETE</button>
      </div>
      <div class="admin-grid2">
        <div class="admin-form-group"><label class="admin-label">Event Name</label><input class="admin-input" value="${ev.name}" onchange="updateEvent('${ev.id}','name',this.value)"></div>
        <div class="admin-form-group"><label class="admin-label">Date</label><input type="date" class="admin-input" value="${ev.date}" onchange="updateEvent('${ev.id}','date',this.value)"></div>
        <div class="admin-form-group"><label class="admin-label">Venue</label><input class="admin-input" value="${ev.venue}" onchange="updateEvent('${ev.id}','venue',this.value)"></div>
        <div class="admin-form-group"><label class="admin-label">Lineup</label><input class="admin-input" value="${ev.lineup}" onchange="updateEvent('${ev.id}','lineup',this.value)"></div>
        <div class="admin-form-group"><label class="admin-label">Ticket Price</label><input class="admin-input" value="${ev.tickets}" onchange="updateEvent('${ev.id}','tickets',this.value)"></div>
        <div class="admin-form-group"><label class="admin-label">Ticket Link</label><input class="admin-input" value="${ev.link}" onchange="updateEvent('${ev.id}','link',this.value)"></div>
      </div>
      <button class="admin-btn save" onclick="saveEvent('${ev.id}')" style="margin-top:.5rem">SAVE CHANGES</button>
    </div>
  `).join('');
}

function updateEvent(id, field, value) {
  const ev = siteData.events.find(e => e.id === id);
  if (ev) ev[field] = value;
}

async function saveEvent(id) {
  const ev = siteData.events.find(e => e.id === id);
  const res = await fetch('/admin/event/update', { method: 'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(ev) });
  const r = await res.json();
  if (r.success) { renderEvents(); showNotif('✅ SAVED', 'Event updated', true); }
}

async function deleteEvent(id) {
  if (!confirm('Delete event?')) return;
  const res = await fetch('/admin/event/delete', { method: 'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({id}) });
  const r = await res.json();
  if (r.success) {
    siteData.events = siteData.events.filter(e => e.id !== id);
    renderAdminEvents(); renderEvents();
    showNotif('🗑 DELETED', 'Event removed', true);
  }
}

function addEventForm() {
  const id = 'evt_' + Date.now();
  const ev = { id, name: 'NEW EVENT', date: new Date().toISOString().split('T')[0], venue: '', lineup: '', tickets: '₹500', status: 'upcoming', link: '#' };
  siteData.events.push(ev);
  renderAdminEvents();
  saveEvent(id);
}

// ADMIN GALLERY
function renderAdminGallery() {
  const g = document.getElementById('admin-gallery-grid');
  g.innerHTML = siteData.gallery.map((item, i) => `
    <div class="gallery-item">
      ${item.type === 'video' ? `<video src="${item.url}" muted></video>` :
        item.type === 'image' ? `<img src="${item.url}" alt="">` :
        `<div style="display:flex;align-items:center;justify-content:center;height:100%">▶️ YT</div>`}
      <div class="gallery-play" onclick="deleteGalleryItem(${i})" style="background:rgba(255,0,0,0.5)">🗑</div>
    </div>
  `).join('');
}

async function adminGalleryUpload(e) {
  const file = e.target.files[0];
  if (!file) return;
  const fd = new FormData();
  fd.append('file', file);
  fd.append('type', file.type.startsWith('video') ? 'video' : 'image');
  const wrap = document.getElementById('prog-admin');
  const fill = document.getElementById('prog-admin-fill');
  wrap.style.display = 'block';
  // Simulate progress
  let pct = 0;
  const sim = setInterval(() => { pct = Math.min(pct + 10, 90); fill.style.width = pct + '%'; }, 200);
  try {
    const res = await fetch('/admin/gallery/upload', { method: 'POST', body: fd });
    const r = await res.json();
    clearInterval(sim);
    fill.style.width = '100%';
    setTimeout(() => { wrap.style.display = 'none'; fill.style.width = '0%'; }, 500);
    if (r.success) {
      siteData.gallery = r.gallery;
      renderAdminGallery(); renderGallery();
      showNotif('✅ UPLOADED!', 'Media added to gallery', true);
    }
  } catch { clearInterval(sim); }
}

async function deleteGalleryItem(idx) {
  if (!confirm('Remove from gallery?')) return;
  const res = await fetch('/admin/gallery/delete', { method: 'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({index: idx}) });
  const r = await res.json();
  if (r.success) {
    siteData.gallery = r.gallery;
    renderAdminGallery(); renderGallery();
    showNotif('🗑 REMOVED', 'Gallery item deleted', true);
  }
}

// MEDIA UPLOADS
async function uploadBgMusic(e) {
  const file = e.target.files[0];
  if (!file) return;
  const fd = new FormData();
  fd.append('file', file);
  const res = await fetch('/admin/upload/music', { method: 'POST', body: fd });
  const r = await res.json();
  if (r.success) {
    siteData.bg_music = r.url;
    document.getElementById('bg-music-status').textContent = '✅ Music uploaded: ' + file.name;
    loadBgMusic();
    showNotif('✅ MUSIC UPLOADED', file.name, true);
  }
}

async function uploadBanner(e) {
  const file = e.target.files[0];
  if (!file) return;
  const fd = new FormData();
  fd.append('file', file);
  const res = await fetch('/admin/upload/banner', { method: 'POST', body: fd });
  const r = await res.json();
  if (r.success) {
    siteData.banner_image = r.url;
    document.getElementById('banner-status').textContent = '✅ Banner uploaded: ' + file.name;
    showNotif('✅ BANNER UPLOADED', file.name, true);
  }
}

async function uploadDJImage(e) {
  const file = e.target.files[0];
  const djId = document.getElementById('dj-img-select').value;
  if (!file || !djId) { showNotif('ERROR', 'Select a DJ first', false); return; }
  const fd = new FormData();
  fd.append('file', file);
  fd.append('dj_id', djId);
  const res = await fetch('/admin/upload/dj-image', { method: 'POST', body: fd });
  const r = await res.json();
  if (r.success) {
    const dj = siteData.djs.find(d => d.id === djId);
    if (dj) dj.image = r.url;
    renderDJs();
    showNotif('✅ IMAGE UPLOADED', 'DJ profile photo updated', true);
  }
}
</script>
</body>
</html>"""


# ─── ROUTES ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    data = load_data()
    admin = session.get("admin", False)
    return render_template_string(HTML, data=data, admin=admin)


@app.route("/admin")
def admin_page():
    # Opens the same single-page website, then JavaScript opens the admin login/panel.
    data = load_data()
    admin = session.get("admin", False)
    return render_template_string(HTML, data=data, admin=admin)


@app.route("/api/booking", methods=["POST"])
def create_booking():
    data = load_data()
    body = request.json
    booking = {
        "id": str(uuid.uuid4()),
        "name": body.get("name", ""),
        "phone": body.get("phone", ""),
        "email": body.get("email", ""),
        "date": body.get("date", ""),
        "type": body.get("type", ""),
        "guests": body.get("guests", ""),
        "dj": body.get("dj", ""),
        "genre": body.get("genre", ""),
        "package": body.get("package", ""),
        "venue": body.get("venue", ""),
        "notes": body.get("notes", ""),
        "status": "pending",
        "created": datetime.now().isoformat()
    }
    data["bookings"].append(booking)
    save_data(data)
    return jsonify({"success": True, "bookings": data["bookings"]})


@app.route("/admin/login", methods=["POST"])
def admin_login():
    body = request.json
    admin_user = os.environ.get("ADMIN_USERNAME", "admin")
    admin_pass = os.environ.get("ADMIN_PASSWORD", "djash2024")
    if body.get("username") == admin_user and body.get("password") == admin_pass:
        session["admin"] = True
        return jsonify({"success": True})
    return jsonify({"success": False, "error": "Invalid credentials"})


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect("/")


@app.route("/admin/booking/update", methods=["POST"])
@admin_required
def update_booking():
    data = load_data()
    body = request.json
    for i, b in enumerate(data["bookings"]):
        if b["id"] == body["id"]:
            data["bookings"][i].update(body)
            save_data(data)
            return jsonify({"success": True})
    return jsonify({"success": False, "error": "Booking not found"})


@app.route("/admin/booking/delete", methods=["POST"])
@admin_required
def delete_booking():
    data = load_data()
    body = request.json
    data["bookings"] = [b for b in data["bookings"] if b["id"] != body["id"]]
    save_data(data)
    return jsonify({"success": True})


@app.route("/admin/dj/update", methods=["POST"])
@admin_required
def update_dj():
    data = load_data()
    body = request.json
    found = False
    for i, dj in enumerate(data["djs"]):
        if dj["id"] == body["id"]:
            data["djs"][i].update(body)
            found = True
            break
    if not found:
        data["djs"].append(body)
    save_data(data)
    return jsonify({"success": True})


@app.route("/admin/dj/delete", methods=["POST"])
@admin_required
def delete_dj():
    data = load_data()
    data["djs"] = [d for d in data["djs"] if d["id"] != request.json["id"]]
    save_data(data)
    return jsonify({"success": True})


@app.route("/admin/package/update", methods=["POST"])
@admin_required
def update_package():
    data = load_data()
    body = request.json
    found = False
    for i, p in enumerate(data["packages"]):
        if p["id"] == body["id"]:
            data["packages"][i].update(body)
            found = True
            break
    if not found:
        data["packages"].append(body)
    save_data(data)
    return jsonify({"success": True})


@app.route("/admin/package/delete", methods=["POST"])
@admin_required
def delete_package():
    data = load_data()
    data["packages"] = [p for p in data["packages"] if p["id"] != request.json["id"]]
    save_data(data)
    return jsonify({"success": True})


@app.route("/admin/event/update", methods=["POST"])
@admin_required
def update_event():
    data = load_data()
    body = request.json
    found = False
    for i, ev in enumerate(data["events"]):
        if ev["id"] == body["id"]:
            data["events"][i].update(body)
            found = True
            break
    if not found:
        data["events"].append(body)
    save_data(data)
    return jsonify({"success": True})


@app.route("/admin/event/delete", methods=["POST"])
@admin_required
def delete_event():
    data = load_data()
    data["events"] = [e for e in data["events"] if e["id"] != request.json["id"]]
    save_data(data)
    return jsonify({"success": True})


@app.route("/admin/gallery/upload", methods=["POST"])
@admin_required
def gallery_upload():
    data = load_data()
    if "file" not in request.files:
        return jsonify({"success": False, "error": "No file"})
    f = request.files["file"]
    ftype = request.form.get("type", "image")
    if f.filename == "":
        return jsonify({"success": False, "error": "No filename"})
    fname = secure_filename(f.filename)
    uid = str(uuid.uuid4())[:8]
    fname = uid + "_" + fname
    subfolder = "videos" if ftype == "video" else "images"
    fpath = os.path.join(UPLOAD_FOLDER, subfolder, fname)
    f.save(fpath)
    url = f"/uploads/{subfolder}/{fname}"
    data["gallery"].append({"type": ftype, "url": url, "name": fname})
    save_data(data)
    return jsonify({"success": True, "gallery": data["gallery"]})


@app.route("/admin/gallery/delete", methods=["POST"])
@admin_required
def gallery_delete():
    data = load_data()
    idx = request.json.get("index", -1)
    if 0 <= idx < len(data["gallery"]):
        data["gallery"].pop(idx)
        save_data(data)
        return jsonify({"success": True, "gallery": data["gallery"]})
    return jsonify({"success": False, "error": "Invalid index"})


@app.route("/admin/settings/update", methods=["POST"])
@admin_required
def update_settings_route():
    data = load_data()
    body = request.json or {}
    clean = {
        "brand_name": str(body.get("brand_name", "DJ ASH")).strip() or "DJ ASH",
        "phone": str(body.get("phone", "")).strip(),
        "whatsapp": re.sub(r"\D", "", str(body.get("whatsapp", "") or body.get("phone", ""))),
        "email": str(body.get("email", "")).strip(),
        "location": str(body.get("location", "")).strip(),
        "map_url": str(body.get("map_url", "")).strip(),
        "tagline": str(body.get("tagline", "")).strip(),
    }
    data["settings"] = merge_defaults(clean, DEFAULT_DATA["settings"].copy())
    save_data(data)
    return jsonify({"success": True, "settings": data["settings"]})


@app.route("/admin/upload/music", methods=["POST"])
@admin_required
def upload_music():
    if "file" not in request.files:
        return jsonify({"success": False})
    f = request.files["file"]
    if not allowed_file(f.filename, ALLOWED_AUDIO):
        return jsonify({"success": False, "error": "Invalid audio format"})
    fname = secure_filename(f.filename)
    fpath = os.path.join(UPLOAD_FOLDER, "audio", fname)
    f.save(fpath)
    url = f"/uploads/audio/{fname}"
    data = load_data()
    data["bg_music"] = url
    save_data(data)
    return jsonify({"success": True, "url": url})


@app.route("/admin/upload/banner", methods=["POST"])
@admin_required
def upload_banner():
    if "file" not in request.files:
        return jsonify({"success": False})
    f = request.files["file"]
    fname = secure_filename(f.filename)
    fpath = os.path.join(UPLOAD_FOLDER, "banners", fname)
    f.save(fpath)
    url = f"/uploads/banners/{fname}"
    data = load_data()
    data["banner_image"] = url
    save_data(data)
    return jsonify({"success": True, "url": url})


@app.route("/admin/upload/dj-image", methods=["POST"])
@admin_required
def upload_dj_image():
    if "file" not in request.files:
        return jsonify({"success": False})
    f = request.files["file"]
    dj_id = request.form.get("dj_id")
    fname = secure_filename(f.filename)
    uid = str(uuid.uuid4())[:8]
    fname = uid + "_" + fname
    fpath = os.path.join(UPLOAD_FOLDER, "images", fname)
    f.save(fpath)
    url = f"/uploads/images/{fname}"
    data = load_data()
    for dj in data["djs"]:
        if dj["id"] == dj_id:
            dj["image"] = url
    save_data(data)
    return jsonify({"success": True, "url": url})


@app.route("/uploads/<path:filename>")
def serve_upload(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


# ─── CLOUDFLARED PUBLIC TUNNEL FOR MOBILE NETWORK ───────────────────────────
# This makes the website work on Airtel/Jio/other mobile data.
# Mobile data cannot open a private LAN IP like 192.168.x.x. Use the printed
# https://xxxx.trycloudflare.com link instead.
TUNNEL_URL = ""
TUNNEL_ERROR = ""
TUNNEL_LAST_LOG = ""
TUNNEL_ATTEMPT = ""
CLOUDFLARED_PROCESS = None
FIXED_CLOUDFLARE_LINK = "https://actor-cargo-tribunal-student.trycloudflare.com"
FIXED_ADMIN_LINK = FIXED_CLOUDFLARE_LINK + "/admin"


def get_local_ip():
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.connect(("8.8.8.8", 80))
        ip = sock.getsockname()[0]
        sock.close()
        return ip
    except Exception:
        return "127.0.0.1"


def print_start_banner(port):
    print("\n" + "=" * 78)
    print("DJ ASH WEBSITE STARTING")
    print(f"LOCAL PC LINK:        http://127.0.0.1:{port}")
    print(f"SAME WIFI/HOTSPOT:    http://{get_local_ip()}:{port}")
    print(f"OLD LINK KEPT:        {FIXED_CLOUDFLARE_LINK}")
    print(f"OLD ADMIN KEPT:       {FIXED_ADMIN_LINK}")
    print("IMPORTANT:            old fixed trycloudflare links can expire/show Error 1033")
    print("MOBILE DATA LINK:     STARTING... wait for FRESH WORKING MOBILE LINK below")
    print("ADMIN HIDDEN PATH:    open the fresh /admin link printed below")
    print(f"STATUS PAGE:          http://127.0.0.1:{port}/mobile-link")
    print("=" * 78 + "\n")


def cloudflared_download_url():
    system = platform.system().lower()
    machine = platform.machine().lower()
    is_arm = "arm" in machine or "aarch64" in machine

    if system == "windows":
        return "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe", "cloudflared.exe"
    if system == "linux":
        if is_arm:
            return "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-arm64", "cloudflared"
        return "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64", "cloudflared"
    if system == "darwin":
        # macOS auto-download is a tar file, so install with brew for best results.
        return None, "cloudflared"
    return None, "cloudflared"


def ensure_cloudflared():
    # 1) Already installed in PATH
    exe = shutil.which("cloudflared") or shutil.which("cloudflared.exe")
    if exe:
        print(f"[cloudflared] Found installed cloudflared: {exe}")
        return exe

    # 2) Already downloaded beside this script
    base_dir = os.path.dirname(os.path.abspath(__file__)) or os.getcwd()
    local_exe = os.path.join(base_dir, "cloudflared.exe" if platform.system().lower() == "windows" else "cloudflared")
    if os.path.exists(local_exe):
        try:
            if platform.system().lower() != "windows":
                os.chmod(local_exe, 0o755)
        except Exception:
            pass
        print(f"[cloudflared] Using local cloudflared: {local_exe}")
        return local_exe

    # 3) Download automatically on Windows/Linux
    url, filename = cloudflared_download_url()
    if not url:
        print("[cloudflared] Auto-download is not available for this OS. Install cloudflared manually.")
        return None

    local_exe = os.path.join(base_dir, filename)
    print("\n[cloudflared] Not found. Downloading cloudflared...")
    print(f"[cloudflared] {url}")
    try:
        urllib.request.urlretrieve(url, local_exe)
        if platform.system().lower() != "windows":
            os.chmod(local_exe, 0o755)
        print(f"[cloudflared] Downloaded: {local_exe}")
        return local_exe
    except Exception as e:
        print(f"[cloudflared] Auto-download failed: {e}")
        print("[cloudflared] Manual fix: install cloudflared, then run this script again.")
        print("[cloudflared] Windows command: winget install --id Cloudflare.cloudflared")
        return None


def _build_cloudflared_cmd(exe, port, protocol):
    cmd = [exe, "tunnel", "--url", f"http://127.0.0.1:{port}", "--no-autoupdate"]
    if protocol:
        cmd += ["--protocol", protocol]
    return cmd


def _read_cloudflared_output(proc):
    global TUNNEL_URL, TUNNEL_ERROR, TUNNEL_LAST_LOG
    assert proc.stdout
    for raw in proc.stdout:
        line = raw.strip()
        if not line:
            continue
        TUNNEL_LAST_LOG = line
        print(f"[cloudflared] {line}")
        urls = re.findall(r"https://[-a-zA-Z0-9]+\.trycloudflare\.com", line)
        if urls:
            TUNNEL_URL = urls[-1]
            TUNNEL_ERROR = ""
            print("\n" + "🔥" * 24)
            print("PUBLIC MOBILE DATA LINK READY")
            print("FRESH WORKING MOBILE LINK: " + TUNNEL_URL)
            print("FRESH WORKING ADMIN LINK:  " + TUNNEL_URL + "/admin")
            print("Use this link on Airtel/Jio/any mobile data.")
            print("Keep this Python window running. If you close it, the link stops.")
            print("🔥" * 24 + "\n")
        low = line.lower()
        if any(x in low for x in ("error", "failed", "unable", "timeout", "refused")):
            TUNNEL_ERROR = line


def start_cloudflared_tunnel(port):
    global CLOUDFLARED_PROCESS, TUNNEL_URL, TUNNEL_ERROR, TUNNEL_ATTEMPT
    TUNNEL_URL = ""
    TUNNEL_ERROR = ""
    TUNNEL_ATTEMPT = "STARTING"

    print_start_banner(port)

    if os.environ.get("DISABLE_TUNNEL", "").lower() in ("1", "true", "yes"):
        TUNNEL_ERROR = "Tunnel disabled by DISABLE_TUNNEL=1"
        print("[cloudflared] " + TUNNEL_ERROR)
        return

    exe = ensure_cloudflared()
    if not exe:
        TUNNEL_ERROR = "cloudflared not found/download failed. Install it with: winget install --id Cloudflare.cloudflared"
        print("[cloudflared] " + TUNNEL_ERROR)
        return

    def manager():
        global CLOUDFLARED_PROCESS, TUNNEL_ERROR, TUNNEL_ATTEMPT
        # http2 works on most mobile/college/office networks because it uses TCP/443.
        # If it does not print a URL, the script automatically retries default and QUIC.
        attempts = []
        forced = os.environ.get("CLOUDFLARED_PROTOCOL", "").strip().lower()
        if forced in ("http2", "quic"):
            attempts.append((forced, 45))
        attempts.extend([("http2", 45), (None, 35), ("quic", 35)])

        seen = set()
        clean_attempts = []
        for protocol, timeout_s in attempts:
            key = protocol or "default"
            if key not in seen:
                seen.add(key)
                clean_attempts.append((protocol, timeout_s))

        for protocol, timeout_s in clean_attempts:
            if TUNNEL_URL:
                return
            proto_name = protocol or "default"
            TUNNEL_ATTEMPT = proto_name
            cmd = _build_cloudflared_cmd(exe, port, protocol)
            print(f"[cloudflared] Starting tunnel attempt: {proto_name}")
            try:
                creationflags = 0
                if platform.system().lower() == "windows":
                    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
                CLOUDFLARED_PROCESS = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    bufsize=1,
                    creationflags=creationflags,
                )
            except Exception as e:
                TUNNEL_ERROR = f"Could not start cloudflared ({proto_name}): {e}"
                print("[cloudflared] " + TUNNEL_ERROR)
                continue

            reader = threading.Thread(target=_read_cloudflared_output, args=(CLOUDFLARED_PROCESS,), daemon=True)
            reader.start()

            start_time = time.time()
            while time.time() - start_time < timeout_s:
                if TUNNEL_URL:
                    return
                if CLOUDFLARED_PROCESS.poll() is not None:
                    break
                time.sleep(1)

            if TUNNEL_URL:
                return

            try:
                if CLOUDFLARED_PROCESS and CLOUDFLARED_PROCESS.poll() is None:
                    print(f"[cloudflared] No public URL after {timeout_s}s on {proto_name}. Retrying...")
                    CLOUDFLARED_PROCESS.terminate()
                    time.sleep(2)
            except Exception:
                pass

        if not TUNNEL_URL:
            TUNNEL_ATTEMPT = "FAILED"
            TUNNEL_ERROR = TUNNEL_ERROR or "cloudflared could not create a tunnel. Check internet/firewall, then run again."
            print("[cloudflared] " + TUNNEL_ERROR)
            print("[cloudflared] Manual Windows install: winget install --id Cloudflare.cloudflared")

    threading.Thread(target=manager, daemon=True).start()


def stop_cloudflared(*args):
    global CLOUDFLARED_PROCESS
    if CLOUDFLARED_PROCESS and CLOUDFLARED_PROCESS.poll() is None:
        try:
            CLOUDFLARED_PROCESS.terminate()
        except Exception:
            pass


@app.route("/tunnel-status")
def tunnel_status():
    port = int(os.environ.get("PORT", 5000))
    fresh = TUNNEL_URL or "STARTING"
    running = bool(CLOUDFLARED_PROCESS and CLOUDFLARED_PROCESS.poll() is None)
    return jsonify({
        "ready": bool(TUNNEL_URL),
        "cloudflared_running": running,
        "attempt": TUNNEL_ATTEMPT,
        "error": TUNNEL_ERROR,
        "last_log": TUNNEL_LAST_LOG,
        "local_pc_link": f"http://127.0.0.1:{port}",
        "same_wifi_hotspot_link": f"http://{get_local_ip()}:{port}",
        "old_fixed_mobile_link_kept": FIXED_CLOUDFLARE_LINK,
        "old_fixed_admin_link_kept": FIXED_ADMIN_LINK,
        "fresh_mobile_data_public_url": fresh,
        "fresh_admin_url": (TUNNEL_URL + "/admin") if TUNNEL_URL else "STARTING",
        "note": "For Airtel/Jio/mobile data use the fresh trycloudflare.com URL. 192.168.x.x only works on same Wi-Fi/hotspot. Old trycloudflare URLs can expire and show Error 1033."
    })


@app.route("/mobile-link")
def mobile_link_page():
    # Phone-friendly status page. Auto-updates until cloudflared gives the fresh public URL.
    port = int(os.environ.get("PORT", 5000))
    html = f"""<!doctype html><html><head><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">
    <title>DJ ASH Mobile Link</title>
    <style>
    body{{font-family:Arial;background:#090000;color:#fff;padding:22px;line-height:1.5}}
    a{{color:#ffd700;word-break:break-all}}.box{{border:1px solid #ff3c00;border-radius:16px;padding:18px;margin:14px 0;background:#180300}}
    h1{{color:#ffd700}}.bad{{color:#ff6b6b}}.ok{{color:#00ff88;font-size:18px;font-weight:bold}} small{{color:#ddd}}
    button{{background:#ffd700;color:#000;border:0;padding:10px 14px;border-radius:10px;font-weight:bold;margin-right:8px}}
    code{{background:#250000;padding:2px 6px;border-radius:6px;color:#ffd700}}
    </style></head><body>
    <h1>DJ ASH Mobile Data Link</h1>
    <div class=\"box\"><b>Fresh working mobile link:</b><br><div id=\"fresh\"><span class=\"bad\">STARTING... keep this page open.</span></div></div>
    <div class=\"box\"><b>Status:</b><br><span id=\"status\">Checking every 2 seconds...</span><br><small id=\"attempt\"></small><br><small id=\"err\"></small><br><small id=\"last\"></small></div>
    <div class=\"box\"><b>Old fixed link kept:</b><br><a href=\"{FIXED_CLOUDFLARE_LINK}\">{FIXED_CLOUDFLARE_LINK}</a><br>
    <b>Old fixed admin:</b><br><a href=\"{FIXED_ADMIN_LINK}\">{FIXED_ADMIN_LINK}</a><br>
    <small>If old fixed link shows Error 1033, it expired. Use the fresh link above.</small></div>
    <div class=\"box\"><b>PC local:</b> <code>http://127.0.0.1:{port}</code><br><b>Same Wi-Fi/hotspot:</b> <code>http://{get_local_ip()}:{port}</code><br><small>For Airtel/Jio/mobile data, only the fresh trycloudflare link works.</small></div>
    <button onclick=\"check()\">Refresh now</button>
    <script>
    async function check(){{
      try{{
        const r = await fetch('/tunnel-status?ts=' + Date.now());
        const d = await r.json();
        if(d.ready){{
          document.getElementById('fresh').innerHTML = '<a class=\"ok\" href=\"'+d.fresh_mobile_data_public_url+'\">'+d.fresh_mobile_data_public_url+'</a><br><br><b>Fresh admin:</b><br><a class=\"ok\" href=\"'+d.fresh_admin_url+'\">'+d.fresh_admin_url+'</a>';
          document.getElementById('status').textContent = 'READY - open the fresh link on Airtel/Jio/mobile data.';
          document.getElementById('err').textContent = '';
        }} else {{
          document.getElementById('fresh').innerHTML = '<span class=\"bad\">STARTING... wait for cloudflared tunnel URL.</span>';
          document.getElementById('status').textContent = d.cloudflared_running ? 'cloudflared is running, waiting for URL...' : 'cloudflared is starting or retrying.';
          document.getElementById('err').textContent = d.error ? ('Error: ' + d.error) : '';
        }}
        document.getElementById('attempt').textContent = d.attempt ? ('Attempt: ' + d.attempt) : '';
        document.getElementById('last').textContent = d.last_log ? ('Last log: ' + d.last_log) : '';
      }} catch(e){{ document.getElementById('status').textContent = 'Cannot read tunnel status: ' + e; }}
    }}
    check(); setInterval(check, 2000);
    </script></body></html>"""
    return html


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    signal.signal(signal.SIGINT, stop_cloudflared)
    signal.signal(signal.SIGTERM, stop_cloudflared)
    start_cloudflared_tunnel(port)
    app.run(host="0.0.0.0", port=port, debug=debug, use_reloader=False)
