# Test Results — Loaf Achieved

Gate: `main.py` writes a PNG/JPEG, 1024x1024, ≤ 1 MiB, to
`/output/entry.png`.

## Runs (2026-12-14)

| Run | Output | Size | Notes |
|-----|--------|------|-------|
| v1 | `/output/entry.png` | 52,287 bytes | First render; inspected visually. Loaf too flat, steam arcs read as horseshoes, right fingers sat on the crust. |
| v2 | `/output/entry.png` | 51,686 bytes | After fixes (loaf raised/thickened, sine steam, hand repositioned); inspected. Motion arcs landed on the window. |
| v3 (final) | `/output/entry.png` | 51,205 bytes | Motion arcs removed, domed loaf top light, hat lowered; inspected — proud squint, flour on face/apron, tilted sliding loaf with crumb trail, no text. |

## Final verification

```
$ python3 main.py
wrote /output/entry.png: 1024x1024 PNG, 51205 bytes
file=/output/entry.png bytes=51205 dims=1024x1024 png_magic=True under_1MiB=True
```

- Dimensions: 1024x1024 (from PNG IHDR) ✅
- Size: 51,205 bytes ≤ 1 MiB (1,048,576) ✅
- Format: PNG (magic bytes verified) ✅
- Path: `/output/entry.png` ✅ (fallback `./entry.png` if unwritable)
- Runtime: ~4 s, pure stdlib, no dependencies ✅
- Visual check: flour-dusted apron and face, one eye squinting proud,
  both arms lifting a tilted sourdough that is sliding with crumbs
  trailing, warm kitchen, no text in the image ✅
