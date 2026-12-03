# engine-tinyasr-enfa (v1)

On-device speech recognition for English + Persian (tinyasr) with Silero VAD — exactly the files Goya downloads
(`ModelCatalog.java`, tinyasr commit `5144cc9dc6251fc6f451d59f3431e1664ab07fc3`, tinyasr API/model version 7).

| File | sha256 (of the .gz) | size |
|---|---|---|
| `en-fa.tzf.gz` | 026ec5da9f9eede7619f2c18e1fe2766a389dd6368f998572d2edc7cb9e36411 | 30111631 |
| `silero_vad.onnx.gz` | 4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13 | 1936861 |

Source URLs: `https://raw.githubusercontent.com/dkaraush/tinyasr/5144cc9dc6251fc6f451d59f3431e1664ab07fc3/models/<file>`.

**Install step:** after unzipping, gunzip both files (as Goya's `ModelStore.gunzip`) to `en-fa.tzf` and
`silero_vad.onnx`; `Native.load` takes the **uncompressed** paths. (The .gz files are stored in the zip, not re-compressed.)

The engine library `libgoya.so` (~0.8 MB, arm64-v8a, from `/workspace/work/goya/app/lib/arm64-v8a/libgoya.so`,
built from `goya/native` = goya_jni.c + goya_core.c + tinyasr) is NOT in this pack: per SPEC it ships inside the APK
(`lib/arm64-v8a/libgoya.so`). It must match tinyasr model version 7 (i.e. this commit). NEEDED: liblog, libdl, libm, libc only.

## JNI API of libgoya.so (goya/native/goya_jni.c)

Static-binding exports for the class **`com.sivr.goya.engine.Native`** (no JNI_OnLoad). The app must declare exactly
this class (keep it from R8: `-keep class com.sivr.goya.engine.Native { native <methods>; }`):

```java
package com.sivr.goya.engine;
public final class Native {
    static { System.loadLibrary("goya"); }
    public static native int version();                 // tinyasr API version (7)
    public static native int pinBigCores();             // pins calling thread to big cores; returns count (0 = unknown)
    /** Loads an uncompressed .tzf model + silero_vad.onnx; throws java.io.IOException with tinyasr's reason. */
    public static native long load(String asrPath, String vadPath, int threads) throws java.io.IOException;
    public static native void free(long models);
    public static native String langs(long models);     // e.g. "en,fa"
    /** langs: "" or null = all languages of the model, "en" = English only. beam: 0 = default (4), 1 = greedy. */
    public static native long sessionNew(long models, String langs, int beam, boolean lowCpu);
    /** Push 16 kHz mono PCM16 samples; returns a JSON array of events (may be "[]"). */
    public static native String push(long session, short[] pcm, int n);
    /** Flush remaining audio; returns the final JSON event array. */
    public static native String finish(long session);
    public static native void sessionFree(long session);
}
```

Exported symbols: `Java_com_sivr_goya_engine_Native_{version,pinBigCores,load,free,langs,sessionNew,push,finish,sessionFree}`.

Event JSON (from tinyasr.h):
```
{"type":"commit","words":[{"text":"Hello,","start":0.52,"end":0.9}, ...]}   final words, append
{"type":"partial","open":[...],"tail":[...]}                                not-final words, replace previous partial
{"type":"language","lang":"en"}                                             switched language (multi-lang sessions)
{"type":"eou","at":3.1,"p":0.93}                                            end-of-turn probability at a pause
```

Usage notes (from Goya `Engine.java`): one dedicated engine thread for all calls (not thread-safe per session);
`threads` = min(bigCores, 4) else 2; record with `AudioRecord(VOICE_RECOGNITION, 16000, MONO, PCM_16BIT)` in ~100 ms chunks;
on stop: drain pending audio with `push`, then `finish`, then `sessionFree`. For the pronunciation test use `langs="en"`
and collect all `commit` words (plus the final `finish` events) as the hypothesis to diff against the target sentence.
If `load` throws, treat the model as corrupt and re-download.

## Licenses
tinyasr and its models: GPL-3.0 (dkaraush/tinyasr). Goya JNI bridge: GPL-3.0-or-later. Silero VAD: MIT.
