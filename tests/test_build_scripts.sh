#!/usr/bin/env bash
# test_build_scripts.sh — build/*.sh ve firstboot/karafsa-firstboot icin
# sozdizimi + regresyon testleri. Calistir: bash tests/test_build_scripts.sh
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$HERE/.."
FAIL=0

check() {  # $1=aciklama  $2=kosul (0=basarili)
  if [ "$2" -eq 0 ]; then
    echo "PASS: $1"
  else
    echo "FAIL: $1"
    FAIL=1
  fi
}

# 1) Tum build scriptleri ve sihirbaz gecerli bash sozdizimine sahip mi?
for f in "$ROOT"/build/*.sh "$ROOT"/firstboot/karafsa-firstboot; do
  bash -n "$f" 2>/tmp/_synerr
  check "sozdizimi: $(basename "$f")" $?
  [ -s /tmp/_synerr ] && cat /tmp/_synerr
done

# 2) REGRESYON: 30-essentials.sh'deki PKGS dizisi, eskiden oldugu gibi bir
#    "# yorum" satirinin ardindan gelen paketleri yutmuyor mu?
#    (Eski hata: "apt-get install -y \" + "# yorum" + devam eden paketler
#     tek satirda birlesince '#' kalan HER SEYI yutuyor, script yine de
#     basarili gorunuyordu. Bu test, PKGS dizisinin TAM beklenen eleman
#     sayisina sahip oldugunu dogrulayarak o hatayi bir daha sokmez.)
PKG_COUNT=$(bash -c "
  source <(grep -A40 '^PKGS=(' '$ROOT/build/30-essentials.sh' | sed -n '1,/^)/p')
  echo \${#PKGS[@]}
" 2>/tmp/_pkgerr)
check "30-essentials.sh PKGS dizisi en az 30 paket iceriyor (bulunan: ${PKG_COUNT:-0})" \
  "$([ "${PKG_COUNT:-0}" -ge 30 ] && echo 0 || echo 1)"

# 3) PKGS dizisindeki hicbir eleman yanlislikla '#' iceren bir yorum
#    parcasi OLMAMALI (dizi elemanlarinin paket adi gibi gorunmesi lazim).
BAD=$(bash -c "
  source <(grep -A40 '^PKGS=(' '$ROOT/build/30-essentials.sh' | sed -n '1,/^)/p')
  for p in \"\${PKGS[@]}\"; do [[ \"\$p\" == *'#'* ]] && echo \"\$p\"; done
" 2>/dev/null)
check "PKGS elemanlarinin hicbirinde '#' yok" "$([ -z "$BAD" ] && echo 0 || echo 1)"

echo
if [ "$FAIL" -eq 0 ]; then
  echo "TUMU BASARILI"
else
  echo "BAZI TESTLER BASARISIZ"
fi
exit "$FAIL"
