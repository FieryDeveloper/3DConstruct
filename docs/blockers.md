# Blockers

## 2026-09-29 — PartNet access (P0 dataset) — OPEN

- `ShapeNet/PartNet-archive` on Hugging Face is gated with manual approval. With the account `guam1hugging`, `README.md` downloads (HTTP 206) but the data (`data_v0_chunk.zip` and `.z01`–`.z10`, ~108 GB) returns **HTTP 403**.
- `sapien-sim/PartNetMobility` (fallback) is also manually gated.
- **Action (human):** log in to huggingface.co as `guam1hugging`, open both dataset pages, and click "Request access" (and/or apply at shapenet.org / sapien.ucsd.edu). Tell Claude when approved; downloading and unpacking `data_v0` takes about one job.
- **Mitigation now:** procedural part-segmented chairs as pilot base assets (see decisions.md). The M4–M6 pipeline runs on them unchanged.

## 2026-09-28 — /common quota — RESOLVED

The /common user quota (~100 GB) was full. All project state moved to gpu1:/playpen/guam; 466 GB of old LLM caches (Llama-4-Scout, Llama-3.3-70B, Pixtral-12B) deleted at the user's request.
