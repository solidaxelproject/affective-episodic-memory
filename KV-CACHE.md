# KV cache management

*[Italiano](KV-CACHE.it.md)*

The model runs on a single consumer GPU, with one llama.cpp server and two slots: slot 0 for the agent's
conversations, slot 1 for service work. Redoing the prefill of a 100,000-token context window takes minutes. So no KV
cache is ever thrown away: each context window has its own file, and the reflex puts it back into the slot when it is
needed, with llama-server's save/restore (`--slot-save-path` in `/dev/shm`, that is, in RAM). In July, on a 797 MB
cache (35,000 tokens), save took 185 ms and restore 122 ms.

## The caches

| File | Slot | What it holds | When it enters the slot |
|---|---|---|---|
| `chat.kv` | 0 | the conversation with the user | on every chat request, if something else is in the slot |
| `pensatoio.kv` | 0 | the *pensatoio*, the agent's autonomous thinking space | when the chat has been idle for a minute |
| `riepilogo.kv` | 0 | the summary lines of each exchange, one after the other | at the context window switch: it becomes the new chat |
| `riepilogo-base.kv` | 0 | the fixed part of the summary, without lines | starting point of a new summary |
| `sintesi-q273.kv`, `sintesi-q272.kv` | 1 | the prefix with the synthesis skill | before the synthesis of each exchange |

Real sizes with Qwen4-35B-A3B (f16 cache): `chat.kv` 1.25 GB, `pensatoio.kv` 1.39 GB, `riepilogo.kv` 1.15 GB,
`riepilogo-base.kv` 0.7 GB, `sintesi-q272.kv` 0.4 GB.

## Slot 0: chat and thinking space

The chat and the thinking space have two separate context windows, which take turns in the same slot. The reflex, the
proxy between Hermes and the server, recognizes the flow from the first message of the request (`_flusso`): a message
from the Matrix room is chat, a block of notes is the thinking space, everything else (cron jobs, unrelated requests)
passes through without touching the caches. If another flow is in the slot, it saves the cache of the one leaving and
loads the cache of the one entering (`_scambia`, `_cambia_cw`). The chat has priority: it interrupts the thinking space
mid-generation, and the thinking space takes the slot back only when the user has not typed for a minute
(`_chat_ferma`, `AFK_S`).

The caches only grow at the end: Hermes resends the whole conversation every time, and the server recomputes only the
new part. Everything the reflex adds to the prompt (metadata, memories) goes at the end, never in the middle, otherwise
the cache breaks from that point on.

## The RAM copy at the end of each answer

At the end of every answer the slot is saved to its file in RAM (`_salva_kv`): a server crash costs at most the last
answer. If the server restarts (crash or reboot), the slot is empty, but the reflex would still believe it holds the
previous cache: so it checks the PID listening on the server port, and if it has changed it reloads the cache from the
file instead of redoing the prefill (`_controlla_server`).

The automatic copy to SSD every five answers is in the code but switched off (`KV_SSD_ATTIVO`): writing 1 GB that often
wears out the NVMe, and I switched it off on the day of a bit-rot error on the model's disk. Copies to SSD are made at
the moments described below.

## On disk: shutdown, startup, quiet

- **At shutdown** `agente-kv salva` copies `chat.kv` and `riepilogo.kv` to SSD, with the session fingerprint: the
  session id and the SHA-256 of the system prompt, read from Hermes' database.
- **At startup** `agente-kv ripristina` puts `chat.kv` back into the slot ONLY if the fingerprint matches: same session
  and same system prompt. If something has changed the cache is no longer valid, and the prefill is redone.
- **In the quiet** when the thinking space enters the slot and no request arrives for 60 seconds, the chat and summary
  caches are copied to disk once (`_copia_dopo_quiete`, `QUIETE_S`): a blackout does not cost the chat.

Every copy is atomic (temporary file, then `mv`) and keeps the file date: other processes use the date of
`pensatoio.kv` as a signal.

## The summary and the context window switch

After each exchange a line summarizes its gist, and the lines are appended to a separate context window,
`riepilogo.kv`, which starts from `riepilogo-base.kv` (the fixed part: system prompt and instructions). When the chat
reaches 100,000 tokens the context window switches: `riepilogo.kv`, already cached, becomes the new chat, and the agent
starts again from the gist of the conversation instead of from nothing. If the fixed part changes (a new system
prompt), the summary starts again from the base, because a cache that diverges halfway is not valid.

## Slot 1: the service synthesis

The line for each exchange is written by the model in slot 1, which sees only the exchange and not the whole
conversation. The slot keeps the prefix with the synthesis skill cached (`sintesi-<version>.kv`): for each exchange only
the exchange is computed. Next to the file there is a fingerprint of the prefix: if the skill changes, the cache is
rebuilt on its own (`_prefisso_sintesi`). The skills are in [`sintesi/`](sintesi/): `q273` as long as the chat stays
within 50,000 tokens from the end of the last summary, `q272` beyond that.

## Checkpoints of hybrid models

Qwen4-35B-A3B and Occamy-1.0 have, besides attention, layers whose state cannot be rebuilt from a truncated cache.
llama-server keeps checkpoints of these layers at certain positions. Two things follow:

- every `.kv` travels with its `.ckpt`, when the server has written one; a `.ckpt` older than its `.kv` belongs to
  another cache and is removed;
- to reuse a fixed prefix (the skill in slot 1) a checkpoint is needed exactly at the end of the prefix: the request
  asks for it with `checkpoint_at`, a parameter added in [luxifer](luxifer/), the llama.cpp patches the agent runs on.

## Components

- [`riflesso_cache.py`](riflesso_cache.py): flow switching in slot 0, RAM copy at the end of each answer, server
  restarts, copy in the quiet.
- [`riflesso_stato.py`](riflesso_stato.py): which flow holds the slot, file names (`KV_FLUSSO`), tokens per flow.
- [`riflesso_riepilogo.py`](riflesso_riepilogo.py): `riepilogo.kv`, `riepilogo-base.kv`, synthesis in slot 1.
- [`riflesso_metadati.py`](riflesso_metadati.py): warning and context window switch.
- [`bin/agente-kv`](bin/agente-kv): save and restore with the session fingerprint.
- [`sintesi/`](sintesi/): the skills of the service synthesis.
- [`luxifer/`](luxifer/): the llama.cpp patches (`checkpoint_at`, `checkpoint_tag`, checkpoints saved with the slot).
- [`test_kv_disco.py`](test_kv_disco.py), [`test_riflesso.py`](test_riflesso.py): tests without GPU and without server.

## Adapting it to your setup

- The server: two slots (`-np 2`), `--slot-save-path` on a folder in RAM (`/dev/shm/...`), f16 cache. Cache
  quantization was tried and discarded: noise on long generations.
- The paths: `KV_RAM` and `KV_SSD` in `riflesso_cache.py`, `RAM` and `SSD` in `bin/agente-kv`.
- Flow recognition (`_flusso`) depends on how your agent marks its messages: it has to be rewritten.
- The session fingerprint in `agente-kv` reads Hermes' database: with another agent you need another way of saying
  "same session, same system prompt".
- With a model without recurrent layers the `.ckpt` files are not needed and `checkpoint_at` can be dropped.
