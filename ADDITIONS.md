# karaFSA OS v0.3 — Eklemeler Paketi

## 1. Kali tarzi tema (`themes/`)
Kali'nin koyu+mavi kimliginden esinlenen palet: BG `#0d0d17`, ACC `#367bf0`.
Icerik: GRUB temasi, Plymouth scripti, duvar kagidi (SVG, mavi izgara),
i3 + polybar + kitty + gtk konfigleri, `palette.env`.
Kurulum: `sudo ./build/03-themes-kali.sh [rootfs]` (03-themes.sh yerine).

## 2. Menu (`menu/`)
- `karafsa-menu`: rofi -dmenu tabanli kategorili baslatici
  (Terminal / Agent / Tor / Araclar / Sistem / Cikis). Araclar alt menu
  guvenli sekilde kullanim ornegiyle acar, araclari CALISTIRMAZ.
- i3 baglamasi: `$mod+d` karafsa-menu, `$mod+Shift+d` rofi drun.
- rofi konfig + karaFSA rofi temasi (`config.rasi`, `karafsa.rasi`).
- Iki masaustu kaydi (menu + agent).

## 3. Temel paketler (`build/30-essentials.sh`)
Her dagitimda olmasi gerekenler: htop/btop/tmux/git/rsync, arsiv
(p7zip, xz), ag araclari (traceroute, mtr, dnsutils...), ses/bluetooth
(pipewire, blueman), masaustu (pcmanfm, lxappearance, firefox-esr),
ilk-acilis sihirbazi icin zenity/libnotify-bin + kullanici dostu
bashrc aliaslari.

> **Duzeltilen kritik hata:** eski surumde paket listesi
> `apt-get install -y \` satirina backslash ile devam ediyor ve araya
> `# yorum` satirlari serpistirilmisti. `chroot ... bash -c "..."`
> icinde backslash-devam satirlari birlesince `#`den sonraki HER SEY
> (kalan tum paketler dahil) yorum sayiliyor, geri kalan paket adlari
> ise ayri (ve gecersiz) komutlar olarak calisiyordu. Sonuc: pratikte
> **hicbir paket kurulmuyordu**, ama script `set -e` ic hatayi
> gormedigi icin yine de "[+] temel paketler ok" basip basariyla
> bitiyordu. Simdi liste bir bash dizisinde (`PKGS=(...)`) tutuluyor;
> yorumlar dizi icinde güvenle durabiliyor. Regresyon testi:
> `tests/test_build_scripts.sh`.

## 4. Arac envanteri (`build/40-tools-kali.sh`)
Arac sayisi Kali'nin RESMI metapaketleriyle genisletilir (yeni kod yazilmaz,
Kali'nin kendi paket havuzu kullanilir):
kali-linux-headless + information-gathering, vulnerability, web, database,
passwords, wireless, reverse-engineering, sniffing-spoofing, forensics,
reporting. Calisma sirasi: 00 -> 30 -> 40 -> 03-themes-kali -> 10-image.

## 5. Agent guclendirme (`agent-upgrade/`) — saha guvenilirligi
- `core/checkpoint.py`: faz damgalama; engagement yarida kesilirse
  (`kai resume`) yapilan fazlar tekrarlanmaz. boot.py checkpoint akisli.
- `core/doctor.py`: `kai doctor` — ollama, zorunlu araclar, sandbox,
  disk, socket kontrolu; renkli olmayan metin raporu dondurur.
- `agent/kai`: yolo varsayilan False (guvenlik tutarliligi) + doctor/
  resume alt komutlari.
- `agent/karafsa_agentd.py`: `doctor` soket komutu.

## 6. Testler (`tests/`)
- `test_checkpoint_doctor.py`: checkpoint durum makinesi + doctor
  enjeksiyonlu kontrolleri (artik `Checkpoint.age()` ve doctor'un
  `opsiyonel:ilk-kurulum` kontrolu + `render(color=True/False)` icin
  testler de dahil). Koş: `python3 -m pytest tests/ -v`.
- `test_build_scripts.sh`: tum build scriptlerinin ve
  `karafsa-firstboot`'un bash sozdizimini dogrular; ayrica
  `30-essentials.sh`'deki paket-listesi hatasinin bir daha
  sokmedigini kontrol eden regresyon testini icerir. Koş:
  `bash tests/test_build_scripts.sh`.

## 7. Ilk acilis kurulum sihirbazi (`firstboot/`) — Windows OOBE tarzi
- `karafsa-firstboot`: zenity tabanli grafik sihirbaz. Canli/varsayilan
  oturumda **sifre istemeden** acilir (varsayilan hesapta onceden
  parola gerekmez); adimlar: hos geldin -> klavye/dil -> saat dilimi ->
  **kullanici hesabi olustur** (burada gercek kullanici adi + sifre
  belirlenir, tipki Windows kurulumunda oldugu gibi) -> ag (Wi-Fi,
  opsiyonel) -> bitis. `/var/lib/karafsa/.firstboot-done` isareti
  varsa sessizce cikar; `karafsa-firstboot --force` ile elle tekrar
  calistirilabilir (karaFSA menusunde de "Sistem: kurulum sihirbazini
  tekrar calistir" olarak var, i3'te `$mod+Shift+i`).
- `karafsa-firstboot.sudoers`: sihirbazin ihtiyac duydugu 3 komuta
  (root sahipli, argümansız doğrulama yardımcısı) **dar kapsamli**, sifresiz sudo
  izni verir — genel NOPASSWD sudo degildir.
- Tetikleme: `themes/i3.config` icine `exec --no-startup-id
  karafsa-firstboot` eklendi, bu yuzden `03-themes-kali.sh`
  calistirildiginda otomatik devreye girer.
- Kurulum: `sudo ./build/04-firstboot.sh [rootfs]` (binary + sudoers
  kuralini yerlestirir; `visudo -cf` ile dogrulanir).
- `doctor.py` artik `opsiyonel:ilk-kurulum` kontroluyle sihirbazin
  calisip calismadigini da raporluyor.

## 8. Tema paketi — son cila
Tum `themes/` ve `menu/rofi/` dosyalari ayni palete (`themes/palette.env`
— simdi `WARN="#f5a524"` ile birlikte) gore elden gecirildi:
- `gtk.css`: buton/entry/scrollbar/tooltip durumlari, odak rengi, durum
  siniflari (`.karafsa-ok/-warn/-danger/-accent`).
- `kitty.conf`: eksiksiz 16 renkli ANSI paleti, kenarlik/sekme/imlec
  stili, pencere dolgusu.
- `polybar.config`: modul arka planlari, odakli/acil durum renkleri,
  disk/pil uyari esikleri (`warn-percentage`, `low-at`), tiklama
  eylemleri.
- `menu/rofi/karafsa.rasi`: sol-kenar vurgulu secili satir, zebra
  satirlar, ikon boyutu.
- `plymouth.script`: logo + baslik yumusak fade-in, uc noktali nabiz
  animasyonu (eskiden tamamen statikti). Renk cagri bicimi orijinal
  dosyayla ayni birakildi — Plymouth surumune gore 0-255 yerine 0.0-1.0
  beklenebilir, gercek cihazda metin soluk/beyaz cikarsa `deger/255.0`
  dogru duzeltme olur (sandbox'ta test edilemedi).
- `grub-theme.txt`: baslik/aciklama etiketleri, daha genis bosluklu
  menu, duz renkli (pixmap-asset gerektirmeyen) ilerleme cubugu.
- `wallpaper.svg`: coklu katmanli grid + HUD/reticle motifi + vinyet +
  kose etiketleri ile daha "premium" bir guvenlik-OS havasi.
- `themes/i3.config`: `gaps`, `smart_gaps`, `smart_borders`,
  `floating_modifier` eklendi; eski cakisan `hide_edge_borders both`
  satiri kaldirildi (yeni `hide_edge_borders smart` ile cakisiyordu).

> **Duzeltilen 2 eksik varlik hatasi (`build/03-themes-kali.sh`):**
> 1. `grub-theme.txt` `desktop-image: "wallpaper.png"` istiyordu ama bu
>    dosya grub tema klasorune hic kopyalanmiyordu (GRUB arka plansiz
>    kaliyordu). Artik ayni PNG oraya da kopyalaniyor.
> 2. `/usr/share/pixmaps` dizini hic olusturulmuyordu ve logo
>    donusturme komutunda `-o` eksikti — yani logo/ikon kurulumu
>    sessizce hicbir sey yapmiyordu. Artik dogru boyutlarda
>    (`pixmaps/karafsa-hat.png` + `plymouth/.../logo-hat.png`)
>    uretiliyor; kaynak `brand/logo-hat.svg` bu ek pakette yoksa
>    acikca uyari basiyor.
> `rofi/config.rasi`'ye eklenen `icon-theme: "Papirus-Dark"` icin
> `papirus-icon-theme` paketi de `30-essentials.sh`'e eklendi.

## Kurulum ozeti (rootfs uzerinde)
```bash
sudo ./build/00-debootstrap.sh        # duzeltilmis hali (onceki paketten)
sudo ./build/30-essentials.sh rootfs  # temel paketler
sudo ./build/40-tools-kali.sh rootfs  # Kali arac metapaketleri
sudo ./build/03-themes-kali.sh rootfs # Kali tarzi tema + menu
sudo ./build/04-firstboot.sh rootfs   # ilk-acilis kurulum sihirbazi
sudo ./build/10-image.sh              # ISO
```
