#pragma once
// src/web/stubs.h — stubs temporários para módulos ainda não portados (PHASE 01)
// Cada stub fecha o link e será substituído na sua fase:
//   GraphicsStub → PHASE 04/05 (pddi/webgpu + ubershader WGSL)
//   AudioStub    → PHASE 06 (radsound → WebAudio/Worklet)
//   MovieStub    → PHASE 06 (radmovie → WebCodecs)
//   InputStub    → PHASE 07 (DirectInput → Keyboard/Mouse/Gamepad API)
//   FileStub     → PHASE 03 (radFile → WASMFS/OPFS)

struct GraphicsStub {
    static void init();
    static void shutdown();
    static void beginFrame();
    static void endFrame();
};

struct AudioStub {
    static void init();
    static void shutdown();
};

struct MovieStub {
    static void init();
    static void shutdown();
};

struct InputStub {
    static void init();
    static void shutdown();
};

struct FileStub {
    static void init();
    static void shutdown();
};
