// SPDX-License-Identifier: GPL-2.0-or-later
// Copyright (c) 2026 ToFo (GitHub: AnyToho)
// Test only: the calls that make the software renderer work do nothing, so what is left is the emulator's own time.
(() => { const P = WebGL2RenderingContext.prototype; for (const k of Object.getOwnPropertyNames(P)) { if (/^(drawArrays|drawElements|bufferSubData|clear|blitFramebuffer|flush|finish|uniform[1-4]|uniformMatrix)/.test(k) && !/Uniform(Location|Block)|^clear(Color|Depth|Stencil|Buffer)/.test(k)) P[k] = function () {}; } })();
