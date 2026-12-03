#!/usr/bin/env bash
# 04-firstboot.sh — ilk-acilis kurulum sihirbazini kurar (Windows OOBE tarzi).
# Kos: sudo ./build/04-firstboot.sh [rootfs]
# Sira: 00 -> 30 -> 40 -> 03-themes-kali -> 04-firstboot -> 10-image
#
# Not: sihirbazi tetikleyen i3 "exec" satiri themes/i3.config icinde zaten
# var; 03-themes-kali.sh calistirildiginda otomatik kurulur. Bu script
# sadece sihirbazin kendisini (binary) ve ihtiyac duydugu dar kapsamli
# sudo kuralini yerlestirir.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="${1:-/}"

install -d "$ROOT/usr/local/bin" "$ROOT/etc/sudoers.d" "$ROOT/var/lib/karafsa"

install -m755 "$HERE/../firstboot/karafsa-firstboot" "$ROOT/usr/local/bin/karafsa-firstboot"
install -o root -g root -m750 "$HERE/../firstboot/karafsa-firstboot-helper" "$ROOT/usr/local/sbin/karafsa-firstboot-helper"

install -m440 "$HERE/../firstboot/karafsa-firstboot.sudoers" \
  "$ROOT/etc/sudoers.d/karafsa-firstboot"

# sudoers dosyasi bozuksa tum sudo'yu kilitleyebilir — kurulum oncesi dogrula.
if command -v visudo >/dev/null 2>&1; then
  visudo -cf "$ROOT/etc/sudoers.d/karafsa-firstboot" \
    || { echo "[!] sudoers dosyasi gecersiz, kaldiriliyor" >&2
         rm -f "$ROOT/etc/sudoers.d/karafsa-firstboot"; exit 1; }
else
  echo "[!] visudo yok, sudoers kurali dogrulanamadan kuruldu — elle kontrol et" >&2
fi

if [ ! -f "$ROOT/home/karafsa/.config/i3/config" ]; then
  echo "[i] i3 config henuz yok — 03-themes-kali.sh'i once calistir, yoksa sihirbaz tetiklenmez" >&2
fi

echo "[+] ilk-acilis sihirbazi kuruldu: /usr/local/bin/karafsa-firstboot"
