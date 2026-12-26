# luxifer: the llama.cpp patches the agent runs on

*[Italiano](README.it.md)*

luxifer is llama.cpp plus what the agent's memory needs: steering vectors in the forward pass, reading of hidden
states, named checkpoints at chosen positions, images read by the model. It is 17 commits on top of a specific
version of llama.cpp, provided here as patches.

## llama.cpp version

The patches start from llama.cpp build **b12974**, commit `72a780e6a6b5e64aee96379f67765760003d7948`
(December 3, 2026). They are not tested on other versions and may not apply.

## Applying them

```bash
git clone https://github.com/ggml-org/llama.cpp luxifer
cd luxifer
git checkout -b luxifer b12974
git am /path/to/this/repo/luxifer/patches/*.patch
```

`git am` keeps the author and message of each commit. To apply them without creating commits:
`git apply /path/to/.../luxifer/patches/*.patch`.

Verified on 15/12/2026: the 12 patches apply on a clean b12974, and the resulting code is the one in production,
apart from the anonymized comments.

## Building it

Same as llama.cpp. The options used for the agent, on an RTX 5060 Ti (CUDA architecture 12.0):

```bash
cmake -B build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=120 -DGGML_NATIVE=ON -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release -j
```

## What they add

Comments and commit messages are in Italian.

| Patch | What |
|---|---|
| 0001 | The core, ported from luxifer v3: steering with vectors relative to the norm of the state, active only during reasoning; `/lux-read` route to read hidden states; protected checkpoints with a name (`checkpoint_tag`) saved together with the slot; checkpoints at positions requested by the request (`checkpoint_at`); hooks for Qwen4 (`qwen4exp`) |
| 0002 | The vector switches off at the end of reasoning also with tokens accepted from the MTP draft |
| 0003 | `/lux-read` with `"stato": "intero"`: Qwen4's four residual streams whole, instead of their mean |
| 0004 | Review fixes: states read only in `/lux-read` (during generation they took ~840 MB), checkpoint names at most 64 bytes |
| 0005 | On Qwen4 a layer's vector can be as wide as all the streams (one part per stream); a normal vector applies equally to each |
| 0006-0011 | Images: SHA-256 fingerprint of the pixels, encoder vectors saved at 8 bits and reused, `/lux-read` reading the state in front of an image (`immagine`, `prima`), vectors rebuilt if the projector changes |
| 0012 | A `<think>` never closed at the end of generation, with no text and no tools, becomes the answer: Qwen4 sometimes answers without closing its reasoning, and the agent saw an empty answer |
| 0013-0017 | Research only, not used by the agent in production: `/lux-read` writes a given state (`"patch"`) into one or more layers, whole or relative to the norm like a steering vector, and reads with an exact token window in front (`"token_prima"`), the template markers (`"speciali"`) and only the last rows (`"ultimi"`). They serve the label test on a recognised face (section 5 of the lens page). Verified on 19/12/2026 in sequence after the 12 on b12974 |

## New routes

- `POST /control-vector`: `{"layers": {"25": [...], "31": [...]}}` or `{"vector": [...], "il_start": a,
  "il_end": b}`, with `"scale"`, `"relative": true` (h += rms(h) * dir per token) and `"clear": true` to switch it
  off. Layers are llama.cpp's, counted from 0; layer 0 cannot be touched.
- `POST /lux-read`: `{"content": "...", "layer": 34}` or `"layers": [...]`, with `"stato": "media" | "intero"`,
  `"per_token"`, `"immagine"` (base64) and `"prima"` (the text before the image). Returns the hidden states, without
  generating. With patches 0013-0017 also `"patch"`: `[{"layer": L, "stato": [...], "modo": "relativo"}]`,
  `"token_prima"`, `"speciali"` and `"ultimi"`.
- In `/completion`: `"checkpoint_tag": "name"` (the last checkpoint of the request takes that name and is not thrown
  away to make room) and `"checkpoint_at": [positions]` (checkpoints exactly at those positions, in tokens).

How the agent uses them: [KV cache management](../KV-CACHE.md), `steering.py`, `riflesso_vettore.py`,
`riflesso_riepilogo.py`.

## The agent's server

The options it runs with, besides model, MTP draft, projector and sampling:

```
-np 2 --kv-unified --no-cache-idle-slots -c 113000 --slot-save-path /dev/shm/agente-kv
--ctx-checkpoints 8 --checkpoint-min-step 0 --flash-attn on
--n-cpu-moe 40 --moe-cache-mib 3584 --moe-cache-cpu-share 0.95 --no-mmproj-offload
```

Two slots (conversation and service synthesis), caches saved in RAM, 8 checkpoints per slot. The variables
`LUX_IMG_TMP` and `LUX_IMG_ARCHIVIO` say where to keep the image vectors (temporary area and archive).

## License

The patches are distributed under the same MIT license as llama.cpp.
