# engine-bergamot-enfa (v1)

Offline English → Persian translation: Mozilla Bergamot (Marian int8) + Firefox en→fa model v1.1.
Same files as PdfTranslator (`/workspace/work/pdftranslator/third/models`, `app/lib/arm64-v8a/libbergamot_jni.so`).

| File | What |
|---|---|
| `model.enfa.intgemm.alphas.bin` | Firefox translations model en→fa v1.1 (MPL-2.0) |
| `lex.50.50.enfa.s2t.bin` | shortlist |
| `vocab.enfa.spm` | SentencePiece vocab (used for source AND target) |
| `config.template.yml` | decoder config; replace `{DIR}` with the absolute install dir (filesDir/packs/engine-bergamot-enfa) |
| `libbergamot_jni.so` | arm64-v8a JNI bridge (built from mozilla/translations @ a6310e2, NDK r27c). Needs only libandroid/libdl/liblog/libm/libc — no libc++_shared. |

## JNI API (exact, exported symbols)

The .so registers no `JNI_OnLoad`/`RegisterNatives`; it exports static-binding symbols for the class
**`com.sivr.pdftranslator.engine.Bergamot`**. The app MUST declare a class with exactly that package/name and these
`static native` methods (and keep it from R8 obfuscation: `-keep class com.sivr.pdftranslator.engine.Bergamot { native <methods>; }`):

```java
package com.sivr.pdftranslator.engine;
public class Bergamot {
    // Symbol: Java_com_sivr_pdftranslator_engine_Bergamot_nativeCreate
    private static native long nativeCreate(byte[] yamlConfigUtf8, int threads);   // throws RuntimeException on failure; returns handle
    // Symbol: Java_com_sivr_pdftranslator_engine_Bergamot_nativeTranslate
    private static native byte[][] nativeTranslate(long handle, byte[][] textsUtf8); // batch; blocks until all done; same order
    // Symbol: Java_com_sivr_pdftranslator_engine_Bergamot_nativeDestroy
    private static native void nativeDestroy(long handle);
}
```

- Text goes in and out as **UTF-8 byte arrays** (not jstring — modified-UTF-8 breaks supplementary chars).
- `threads` = number of AsyncService workers (1–4; PdfTranslator picks by RAM). Each worker holds a model replica.
- Load: `System.load(new File(packDir, "libbergamot_jni.so").getAbsolutePath())` before first use.
  (Android 10+ allows `System.load` from app-private `filesDir`; it must not be on external storage.)
- Errors are thrown as `java.lang.RuntimeException` with Marian's message.
- Calls on one handle should be serialized (`synchronized`) as in PdfTranslator; the service itself parallelises inside a batch.

Reference wrapper (PdfTranslator `Bergamot.java`, trimmed):

```java
public static String config(File dir) {
    return readAsset("config.template.yml").replace("{DIR}", dir.getAbsolutePath());
}
long h = nativeCreate(config(dir).getBytes(UTF_8), 2);
byte[][] out = nativeTranslate(h, new byte[][]{ "Hello world.".getBytes(UTF_8) });
String fa = new String(out[0], UTF_8);
nativeDestroy(h);
```

## Licenses
Bergamot translator / Marian fork (mozilla/translations `inference/`): MPL-2.0 / MIT. Model: MPL-2.0 (Firefox Translations models).
JNI bridge adapted from DictateKeyboard tools/bergamot (Apache-2.0).
