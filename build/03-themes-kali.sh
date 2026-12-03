#!/usr/bin/env bash
# 03-themes-kali.sh — Kali tarzi mavi temanin kurulumu.
# Kos: sudo ./build/03-themes-kali.sh [rootfs]   (rootfs bos ise /)
set -euo pipefail
source "$(dirname "$0")/../themes/palette.env" 2>/dev/null || \
  source "$(dirname "$0")/palette.env"
HERE="$(cd "$(dirname "$0")" && pwd)"
[ -f "$HERE/palette.env" ] || HERE="$HERE/themes"
ROOT="${1:-/}"
C="$ROOT/home/karafsa/.config"

command -v rsvg-convert >/dev/null 2>&1 || {
  echo "[!] rsvg-convert yok: apt install librsvg2-bin" >&2; exit 1; }

install -d "$C/i3" "$C/polybar" "$C/kitty" "$C/gtk-3.0" "$C/gtk-4.0" \
           "$C/rofi" "$ROOT/usr/share/backgrounds" \
           "$ROOT/usr/share/pixmaps" \
           "$ROOT/boot/grub/themes/karafsa" \
           "$ROOT/usr/share/plymouth/themes/karafsa" \
           "$ROOT/usr/local/bin" "$ROOT/usr/share/applications"

rsvg-convert -w 1920 -h 1080 "$HERE/wallpaper.svg" \
  -o "$ROOT/usr/share/backgrounds/karafsa-wallpaper.png"

# GRUB da ayni gorseli bekliyor (grub-theme.txt: desktop-image "wallpaper.png",
# tema klasorune gore GORELI yol) — eskiden hic kopyalanmiyordu, grub
# arka plansiz kaliyordu. Donusturmeyi tekrarlamak yerine ayni PNG'yi kopyala.
cp "$ROOT/usr/share/backgrounds/karafsa-wallpaper.png" \
   "$ROOT/boot/grub/themes/karafsa/wallpaper.png"

# Logo: brand/logo-hat.svg bu "ekler" paketinin DISINDA, projenin ana
# agacinda bulunur. Eskiden donusturme ciktisi hicbir dosyaya yazilmiyordu
# (-o eksikti) ve hedef /usr/share/pixmaps dizini de hic olusturulmuyordu
# — ikon + plymouth logosu sessizce hic kurulmuyordu. Simdi: varsa dogru
# boyut/yollara rasterize et, yoksa acikca uyar.
LOGO_SVG="$HERE/../brand/logo-hat.svg"
if [ -f "$LOGO_SVG" ]; then
  rsvg-convert -w 48 -h 48 "$LOGO_SVG" -o "$ROOT/usr/share/pixmaps/karafsa-hat.png"
  cp "$LOGO_SVG" "$ROOT/usr/share/pixmaps/karafsa-hat.svg"
  rsvg-convert -w 192 -h 192 "$LOGO_SVG" \
    -o "$ROOT/usr/share/plymouth/themes/karafsa/logo-hat.png"
else
  echo "[!] $LOGO_SVG bulunamadi — plymouth splash logosuz kalacak" >&2
  echo "    (karafsa.script icindeki Image(\"logo-hat.png\") hata verebilir)" >&2
fi

install -m644 "$HERE/i3.config"       "$C/i3/config"
install -m644 "$HERE/polybar.config"  "$C/polybar/config.ini"
install -m644 "$HERE/kitty.conf"      "$C/kitty/kitty.conf"
install -m644 "$HERE/gtk.css"         "$C/gtk-3.0/gtk.css"
install -m644 "$HERE/gtk.css"         "$C/gtk-4.0/gtk.css"
install -m644 "$HERE/../menu/rofi/config.rasi"   "$C/rofi/config.rasi"
install -m644 "$HERE/../menu/rofi/karafsa.rasi"  "$C/rofi/karafsa.rasi"
install -m755 "$HERE/../menu/karafsa-menu"       "$ROOT/usr/local/bin/karafsa-menu"
install -m644 "$HERE/../menu/desktop/karafsa-menu.desktop" \
  "$ROOT/usr/share/applications/karafsa-menu.desktop"
install -m644 "$HERE/../menu/desktop/karafsa-agent.desktop" \
  "$ROOT/usr/share/applications/karafsa-agent.desktop"

cp "$HERE/grub-theme.txt" "$ROOT/boot/grub/themes/karafsa/theme.txt"
install -m644 "$HERE/plymouth.plymouth" \
  "$ROOT/usr/share/plymouth/themes/karafsa/karafsa.plymouth"
install -m644 "$HERE/plymouth.script" \
  "$ROOT/usr/share/plymouth/themes/karafsa/karafsa.script"

chroot "$ROOT" chown -R karafsa:karafsa /home/karafsa/.config 2>/dev/null || true
echo "[+] Kali tarzi tema + menu kuruldu"
