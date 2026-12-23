package io.github.whoxllm.orcamicro.engine;
/** Adapter for the upstream OrcaMicro JNI ABI. */
public final class NativeEngine {
 static {System.loadLibrary("orcamicro_engine");}
 public native String nativeSlice(String json);
 public native String nativeProgress();
 public native String nativeVersion();
 public native String nativeCadCommand(String json);
}
