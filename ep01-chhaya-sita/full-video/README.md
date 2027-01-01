# Full-length videos (split into pieces)

GitHub rejects files over 100 MB, so both full-length videos are stored here in 90 MB pieces. Download every piece of a video into the same folder, then join them.

| Video | Pieces | Size after joining |
|---|---|---|
| `ep01-720p-silent.webm` | `part00`–`part01` | 115 MB |
| `ep01-1080p-silent.webm` (master) | `part00`–`part09` | 885 MB |

## Join on Windows (Command Prompt)

```bat
copy /b ep01-720p-silent.webm.part00 + ep01-720p-silent.webm.part01 ep01-720p-silent.webm
copy /b ep01-1080p-silent.webm.part00 + ep01-1080p-silent.webm.part01 + ep01-1080p-silent.webm.part02 + ep01-1080p-silent.webm.part03 + ep01-1080p-silent.webm.part04 + ep01-1080p-silent.webm.part05 + ep01-1080p-silent.webm.part06 + ep01-1080p-silent.webm.part07 + ep01-1080p-silent.webm.part08 + ep01-1080p-silent.webm.part09 ep01-1080p-silent.webm
```

## Join on Mac / Linux

```bash
cat ep01-720p-silent.webm.part* > ep01-720p-silent.webm
cat ep01-1080p-silent.webm.part* > ep01-1080p-silent.webm
sha256sum -c SHA256SUMS     # optional: confirms the joined files are intact
```
