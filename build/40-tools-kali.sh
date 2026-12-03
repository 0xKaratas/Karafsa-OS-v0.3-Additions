#!/usr/bin/env bash
# 40-tools-kali.sh — arac envanterini Kali resmi metapaketleriyle genisletir.
# Kali reposu 00-debootstrap.sh ile eklenir; bu script sonra calisir.
# Kos: sudo ./build/40-tools-kali.sh [rootfs]
set -euo pipefail
ROOT="${1:-/}"
chroot "$ROOT" bash -c "
  apt-get update
  DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    kali-linux-headless \
    kali-tools-information-gathering \
    kali-tools-vulnerability \
    kali-tools-web \
    kali-tools-database \
    kali-tools-passwords \
    kali-tools-wireless \
    kali-tools-reverse-engineering \
    kali-tools-sniffing-spoofing \
    kali-tools-forensics \
    kali-tools-reporting
"
echo "[+] arac envanteri: $(chroot "$ROOT" bash -c \
  'dpkg -l | grep -c ^ii' 2>/dev/null) paket kurulu"
