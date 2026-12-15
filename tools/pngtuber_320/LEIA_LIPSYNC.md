# Black Rada: lipsync por fonema

6 poses (normal, joinha, bracos, apontando, pensando, comemorando) × 6 bocas:
- **X** = fechada (repouso), **A** = "ah" bem aberta, **I** = "i" dentes, **U** = "u" biquinho, **E** = "é" média, **O** = "ó" redonda.

Arquivos por pose (`<pose>/`):
- `rada_<pose>_<boca>.png`: personagem inteiro, olho aberto (1254x1254, fundo transparente)
- `rada_<pose>_blink_<boca>.png`: igual, piscando
- `boca_<pose>_<boca>.png`: só a camada da boca (pra montar em cima do idle no OBS/Unity/Live2D)

QA: `_QA_lipsync.png`.

## 1. Ao vivo (Veadotube Mini)
O Veadotube Mini só tem 2 estados de boca (fechada/falando). Use:
- Fechada = `rada_<pose>_X.png`, Falando = `rada_<pose>_A.png` (piscando: `_blink_X` / `_blink_A`).
- Pra fonema ao vivo de verdade precisa de app com visemas (ex.: VTube Studio com plugin, ou PNGTuber+); as camadas `boca_*` servem pra isso.

## 2. Vídeo gravado (fonema certinho)
1. Baixar o **Rhubarb Lip Sync** (gratuito, GitHub DanielSWolf/rhubarb-lip-sync) e ffmpeg.
2. `rhubarb -f json -o fala.json fala.wav`
3. `python lipsync_video.py fala.wav fala.json joinha saida.mp4` (pose: normal/joinha/bracos/apontando/pensando/comemorando)
4. Sai MP4 30fps com fundo verde #00FF00 e piscadas automáticas. No OBS/editor: Chroma Key verde.

Mapa Rhubarb → boca: A→X, B→I, C→E, D→A, E→O, F→U, G→I, H→E, X→X.
