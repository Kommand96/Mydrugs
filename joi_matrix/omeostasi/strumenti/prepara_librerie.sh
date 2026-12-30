#!/bin/bash
# Joi 6.5.3 — installa OpenModelica, Physiolibrary 2.3.2 e Physiomodel 1.0.0 e ci applica i rattoppi.
# Tutto GPL-3.0 compatibile: Physiomodel sta sotto "Physiomodel License 1.0" (GPL-3.0 per chiunque),
# Physiolibrary sotto BSD 3-Clause, OpenModelica sotto OSMC-PL/GPL-3.0.
set -euo pipefail
QUI="$(cd "$(dirname "$0")" && pwd)"
LIB="${OPENMODELICALIBRARY:-$HOME/.openmodelica/libraries}"

# --- OpenModelica (serve il ramo di sviluppo: la 1.27 non esporta fonti FMU con CMakeLists) ---
if ! command -v omc >/dev/null; then
  echo "== installo OpenModelica (serve l'accesso a build.openmodelica.org)"
  curl -fsSL https://build.openmodelica.org/apt/openmodelica.asc | gpg --dearmor -o /usr/share/keyrings/openmodelica.gpg
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/openmodelica.gpg] https://build.openmodelica.org/apt $(lsb_release -cs) nightly" \
    > /etc/apt/sources.list.d/openmodelica.list
  apt-get update
  apt-get install -y omc omlibrary
fi

# --- Modelica 4.0.0 dalla cache di omlibrary (libraries.openmodelica.org puo' essere irraggiungibile) ---
mkdir -p "$LIB"
if [ ! -d "$LIB/Modelica 4.0.0+maint.om" ]; then
  echo "== scompatto Modelica 4.0.0 dalla cache di omlibrary"
  for z in /var/lib/omlibrary/*.zip /usr/lib/omlibrary/*.zip; do
    [ -e "$z" ] && unzip -q -o "$z" -d "$LIB" || true
  done
fi

# --- Physiolibrary 2.3.2: la fine del ramo 2.3.x (Physiomodel chiede la 2.3.3, che non esiste) ---
if [ ! -d "$LIB/Physiolibrary 2.3.2" ]; then
  echo "== Physiolibrary 2.3.2"
  git clone --quiet https://github.com/MarekMatejak/Physiolibrary.git /tmp/physiolibrary
  git -C /tmp/physiolibrary checkout --quiet Issue49
  cp -r /tmp/physiolibrary/Physiolibrary "$LIB/Physiolibrary 2.3.2"
fi

# --- Physiomodel 1.0.0 ---
if [ ! -d "$LIB/Physiomodel 1.0.0" ]; then
  echo "== Physiomodel 1.0.0"
  git clone --quiet https://github.com/Physiology/Physiomodel.git /tmp/physiomodel
  cp -r /tmp/physiomodel/Physiomodel "$LIB/Physiomodel 1.0.0"
  # le fonti hanno i fine-riga di Windows: i rattoppi sono scritti per quelli di Unix
  find "$LIB/Physiomodel 1.0.0" -name '*.mo' -exec sed -i 's/\r$//' {} +
fi

# --- i rattoppi (perche' ciascuno serve sta scritto dentro il .diff) ---
for d in "$QUI"/../rattoppi/*.diff; do
  case "$(basename "$d")" in
    physiolibrary232_blocks.diff) b="$LIB/Physiolibrary 2.3.2/Blocks.mo";;
    physiolibrary232_types.diff)  b="$LIB/Physiolibrary 2.3.2/Types.mo";;
    physiomodel100_package.diff|physiomodel100_sforzo.diff)  b="$LIB/Physiomodel 1.0.0/package.mo";;
    *) echo "rattoppo sconosciuto: $d"; exit 1;;
  esac
  if patch -s -f --dry-run -p0 "$b" < "$d" >/dev/null 2>&1; then
    patch -s -p0 "$b" < "$d" && echo "   applicato $(basename "$d")"
  else
    echo "   gia' applicato (o non applicabile): $(basename "$d")"
  fi
done
echo "== librerie pronte in $LIB"
