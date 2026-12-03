#!/usr/bin/env bash
# 30-essentials.sh — her dagitimda olmasi gereken temel paketler (bookworm)
# Kos: sudo ./build/30-essentials.sh [rootfs]
#
# ONEMLI: paket listesi bir bash dizisinde (array) tutulur. Daha once
# "apt-get install -y \" satirina devam eden satirlarin arasina "# yorum"
# satirlari konmustu; backslash-devam + yorum birlesince bash yorumu
# o satirin SONUNA KADAR degil, satirlar birlesip TEK satir haline geldigi
# icin kalan TUM paket listesini yutuyor ve geri kalani ayri (ve gecersiz)
# komutlar olarak calisiyordu — sonuc: hicbir paket kurulmadan script
# "basarili" gorunuyordu (set -e, chroot/bash -c icindeki ic hatalari
# gormuyor). Bu yuzden liste artik bir diziye alindi; yorumlar dizi
# icinde kendi satirinda guvenle durabiliyor.
set -euo pipefail
ROOT="${1:-/}"

PKGS=(
  # sistem/denetim
  htop btop tmux git wget curl rsync file less man-db bash-completion
  lsof strace usbutils pciutils dmidecode
  # arsiv + disk
  unzip p7zip-full xz-utils ncdu
  # ag
  openssh-client openssh-server dnsutils iproute2 net-tools
  traceroute mtr iw wireless-tools netcat-openbsd
  # ses/bluetooth
  pipewire pipewire-pulse wireplumber blueman
  # masaustu tamamlayici
  pcmanfm lxappearance feh scrot flameshot
  firefox-esr thunderbird
  network-manager-gnome
  # ilk-acilis sihirbazi + menu bildirimleri icin
  zenity libnotify-bin
  # rofi/karafsa.rasi "icon-theme: Papirus-Dark" referans veriyor
  papirus-icon-theme
)

chroot "$ROOT" bash -c "
  apt-get update
  DEBIAN_FRONTEND=noninteractive apt-get install -y ${PKGS[*]}
  # kabuk guzelligi
  echo 'alias ll=\"ls -alF\"' >> /etc/skel/.bashrc
  echo 'alias kai-log=\"tail -f /var/log/karafsa/events-*.jsonl\"' >> /etc/skel/.bashrc
"
echo "[+] temel paketler ok (${#PKGS[@]} paket istendi)"
