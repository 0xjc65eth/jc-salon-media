#!/usr/bin/env bash
# Renderiza o lote de 09/12 e grava em media/2026-12-09 com nomes simples (sem espaços).
# Precisa de: FONT_DIR (fontes Playfair Display e Montserrat) e WORK_DIR (pasta temporária).
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
DEST="$HERE/../media/2026-12-09"
mkdir -p "$DEST" "$WORK_DIR"

# 1) Reel de Natal + trilha original (seed 62)
OUT_DIR="$WORK_DIR/noel" FINAL_MP4="$WORK_DIR/noel_silent.mp4" python3 "$HERE/make_reel.py"
python3 "$HERE/make_music.py" 16 "$WORK_DIR/noel.wav" 62
ffmpeg -v error -y -i "$WORK_DIR/noel_silent.mp4" -i "$WORK_DIR/noel.wav" \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart \
  "$DEST/reel-noel.mp4"

# 2) Reel "5 gestes" + 8 stories
OUT_DIR="$WORK_DIR/batch" python3 "$HERE/batch_dec09.py"

declare -A NAMES=(
  ["Reel 5 gestes hiver"]="reel-5-gestes-hiver"
  ["Story 1 Agenda decembre"]="story-1-agenda-decembre"
  ["Story 2 J-16 avant Noel"]="story-2-j16-avant-noel"
  ["Story 3 Nos signatures"]="story-3-nos-signatures"
  ["Story 4 Brazilian Signature Ombre"]="story-4-brazilian-signature-ombre"
  ["Story 5 Ongles de fete"]="story-5-ongles-de-fete"
  ["Story 6 Lissage bresilien"]="story-6-lissage-bresilien"
  ["Story 7 Coupe et barbe"]="story-7-coupe-et-barbe"
  ["Story 8 Infos fetes"]="story-8-infos-fetes"
)
for name in "${!NAMES[@]}"; do
  cp "$WORK_DIR/batch/$name.mp4" "$DEST/${NAMES[$name]}.mp4"
done

ls -la "$DEST"
