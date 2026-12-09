#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""在 christmas-tree 上注入「祝福挂卡 + 分享」、三项特效与交互音效，生成 index.html。
从 christmas-tree-viral.html（上游原始文件）重建，重复运行是安全的。
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(HERE, "index.html")
# 用上游仓库跟踪的原始文件作为重建源，避免仓库里再存一份 4.3 MB 的副本
ORIG = os.path.join(HERE, "christmas-tree-viral.html")

CSS = """
    /* ===================== 祝福挂卡 ===================== */
    .wish-layer { position: absolute; inset: 0; z-index: 1; display: flex;
      justify-content: space-between; align-items: stretch;
      padding: 0 clamp(16px, 13vw, 230px); pointer-events: none;
      transform: translate3d(var(--wish-px, 0px), var(--wish-py, 0px), 0) }
    .wish-col { display: flex; flex-direction: column; justify-content: center;
      gap: clamp(10px, 2.4vh, 30px); padding-bottom: clamp(112px, 17vh, 210px) }
    .wish-col-l { padding-top: clamp(80px, 19vh, 200px) }
    .wish-col-r { padding-top: clamp(58px, 14vh, 165px) }
    .wish-card { position: relative; pointer-events: auto; width: clamp(96px, 15.5vw, 172px);
      padding: 13px 12px 11px; border-radius: 4px 4px 6px 6px;
      background: var(--paper, #f2e4c9); color: #3a2c1b;
      font-size: clamp(.64rem, 1vw, .76rem); line-height: 1.55; text-align: left;
      border: 1px solid #00000024;
      box-shadow: 0 14px 26px -10px #000000cc, 0 3px 8px #00000066, inset 0 1px 0 #ffffff8c;
      transform-origin: 50% -12px; cursor: pointer;
      animation: wish-drop .95s cubic-bezier(.2, .9, .3, 1.15) both;
      animation-delay: var(--delay, 0s) }
    .wish-card::before { content: ""; position: absolute; top: -12px; left: 50%; width: 1px;
      height: 12px; background: #b9a07799; transform: translateX(-.5px) }
    .wish-pin { position: absolute; top: -17px; left: 50%; width: 6px; height: 6px; margin-left: -3px;
      border-radius: 50%; background: #e3c88f; box-shadow: 0 0 9px 1px #e8cf9a80 }
    .wish-inner { display: block; animation: wish-hang var(--period, 8s) ease-in-out infinite;
      animation-delay: var(--phase, 0s) }
    .wish-body { display: block; font-family: "Songti SC", "SimSun", Georgia, serif;
      word-break: break-word; text-wrap: balance }
    .wish-from { display: block; margin-top: 4px; text-align: right; font-size: .92em; opacity: .7 }
    .wish-card.is-shared { padding-top: 22px }
    .wish-card.is-shared::after { content: "来自朋友"; position: absolute; top: 0; left: 0;
      right: 0; padding: 3px 0 4px; border-radius: 4px 4px 0 0; text-align: center;
      background: #b9863f; color: #fff8ea; font-size: .52rem; letter-spacing: .1em }
    @keyframes wish-drop {
      from { opacity: 0; transform: translateY(-30px) rotate(calc(var(--tilt) * 2.4)) scale(.92) }
      to { opacity: 1; transform: translateY(0) rotate(var(--tilt)) scale(1) } }
    @keyframes wish-hang {
      0%, 100% { transform: rotate(calc(var(--tilt) - 1.5deg)) }
      50% { transform: rotate(calc(var(--tilt) + 1.5deg)) } }
    .wish-cta { width: 100%; min-height: 34px; border-radius: 11px; font-size: .76rem;
      color: #ffe4b0; background: #ffb34714; border: 1px solid #ffd98a3d;
      display: flex; align-items: center; justify-content: center; gap: 5px;
      transition: background .3s, border-color .3s, box-shadow .3s }
    .wish-cta::before { content: "\\270E"; font-size: .92em }
    .clean-cta::before { content: "\\1F3AC"; font-size: .84em }
    .wish-cta:hover { background: #ffb34726; border-color: #ffd98a66 }
    .wish-cta.hint { animation: wish-hint 2.6s ease-in-out 3 }
    @keyframes wish-hint {
      0%, 100% { box-shadow: 0 0 0 0 #ffd98a00; border-color: #ffd98a3d }
      50% { box-shadow: 0 0 0 6px #ffd98a1f; border-color: #ffd98aaa } }
    .wish-panel { position: fixed; inset: 0; z-index: 40; display: grid; place-items: center;
      padding: 22px; background: #040407cc;
      -webkit-backdrop-filter: blur(4px); backdrop-filter: blur(4px) }
    .wish-panel[hidden] { display: none }
    .wish-form { width: min(354px, 100%); padding: 22px 22px 18px; border-radius: 18px;
      background: #15151b; border: 1px solid #ffffff24; box-shadow: 0 30px 70px -18px #000;
      animation: wish-rise .4s cubic-bezier(.2, .8, .3, 1) both }
    @keyframes wish-rise { from { opacity: 0; transform: translateY(14px) scale(.97) } }
    .wish-form h2 { margin: 0 0 5px; font-size: 1.02rem; font-weight: 500; color: #f6ecd9 }
    .wish-form .sub { margin: 0 0 16px; font-size: .74rem; color: #a79c8c; line-height: 1.55 }
    .wish-form label { display: block; margin-bottom: 12px }
    .wish-form label span { display: block; margin-bottom: 6px; font-size: .72rem; color: #a79c8c }
    .wish-form input { width: 100%; min-height: 42px; padding: 0 12px; border-radius: 10px;
      border: 1px solid #ffffff24; background: #0d0d11; color: #f4ece0;
      font: inherit; font-size: .84rem }
    .wish-form input:focus { outline: none; border-color: #ffd98a80 }
    .wish-form input::placeholder { color: #6b6357 }
    .wish-form .row { display: flex; gap: 8px; margin-top: 16px }
    .wish-form .row button { flex: 1; min-height: 42px; border-radius: 11px; font-size: .82rem }
    .wish-form .primary { background: #f0d9a6; color: #221a0d; font-weight: 500 }
    .wish-form .primary:disabled { opacity: .4; cursor: default }
    .wish-form .ghost { background: #ffffff0f; color: #d9cfc0 }
    .wish-toast { position: fixed; left: 50%; z-index: 42; transform: translateX(-50%);
      bottom: clamp(176px, 28vh, 280px); display: flex; align-items: center; gap: 10px;
      padding: 9px 9px 9px 16px; border-radius: 999px; background: #1b1b22f2;
      border: 1px solid #ffffff26; box-shadow: 0 18px 40px -12px #000;
      font-size: .77rem; color: #f0e6d6; max-width: min(560px, calc(100% - 28px));
      animation: wish-rise .35s ease-out both }
    .wish-toast[hidden] { display: none }
    .wish-toast span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
      user-select: all; -webkit-user-select: all }
    .wish-toast.is-url span { font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: .68rem; cursor: text }
    .wish-toast.is-url::before { content: "手动复制"; flex: 0 0 auto; color: #ffc46b; font-size: .72rem }
    .wish-toast button { min-height: 32px; padding: 0 14px; border-radius: 999px;
      background: #f0d9a6; color: #221a0d; font-size: .75rem; white-space: nowrap }
    .controls { z-index: 3 }
    @media (max-aspect-ratio: 4/5) {
      .wish-layer { inset: auto 0 auto 0; bottom: clamp(180px, 25vh, 260px); height: auto;
        flex-direction: row; justify-content: center; justify-content: safe center;
        align-items: flex-end; gap: 8px; padding: 0 8px;
        overflow-x: auto; overflow-y: visible; scrollbar-width: none; pointer-events: auto }
      .wish-layer::-webkit-scrollbar { display: none }
      .wish-col { display: contents }
      .wish-card { width: 116px; padding: 11px 10px 10px; font-size: .6rem; line-height: 1.5;
        animation: wish-drop .8s cubic-bezier(.2, .9, .3, 1.15) both }
      .wish-card.is-shared { padding-top: 20px }
      .wish-toast { bottom: clamp(320px, 40vh, 400px) }
      .wish-card::before, .wish-pin { display: none }
    }
    @media (prefers-reduced-motion: reduce) {
      .wish-card, .wish-inner, .wish-cta.hint { animation: none !important } }

    /* 音乐首次载入时：按钮变暗 + 均衡器先亮起来，表示正在取那 3.4 MB */
    #music.loading { cursor: progress; opacity: .65 }
    #music.loading .eq { display: inline-flex }

    /* ===================== 净屏观赏 =====================
       录屏时把所有 UI 收干净，只留树、祝福卡与题字。
       入口在控制面板，出口是右上角浮动的「退出观赏」，也可按 P / Esc。 */
    body.clean-mode #controls,
    body.clean-mode #wish-layer,
    body.clean-mode #wishPanel,
    body.clean-mode #wishToast { display: none !important }
    #cleanExit { position: fixed; top: max(14px, env(safe-area-inset-top)); right: 14px;
      z-index: 9; display: flex; align-items: center; gap: 7px; padding: 9px 15px;
      border-radius: 999px; border: 1px solid #ffffff33; background: #0c0c10cc;
      color: #e9dcc4; font: inherit; font-size: .76rem; letter-spacing: .06em;
      cursor: pointer; opacity: 0; pointer-events: none;
      transition: opacity .45s ease;
      -webkit-backdrop-filter: blur(8px); backdrop-filter: blur(8px) }
    #cleanExit::before { content: "\\2715"; font-size: .9em; opacity: .7 }
    body.clean-mode #cleanExit { opacity: .8; pointer-events: auto }
    body.clean-mode #cleanExit:hover { opacity: 1 }

    /* ===================== 照片上树 =====================
       按钮与「挂一句祝福」并排，省下一行面板高度。 */
    .cta-row { display: flex; width: 100%; gap: 6px }
    .cta-row .wish-cta { width: auto; flex: 1 1 0; min-width: 0 }
    .photo-cta::before { content: "\\1F4F7"; font-size: .84em }
    .photo-clear { width: 100%; color: #efc4b2; background: #ff8a5c14; border-color: #ffc0a83d }
    .photo-clear::before { content: "\\2715"; font-size: .78em }
    .photo-clear:hover { background: #ff8a5c26; border-color: #ffc0a866 }
"""

CTA = """      <div class="cta-row">
        <button id="wishToggle" type="button" class="wish-cta">挂一句祝福</button>
        <button id="photoToggle" type="button" class="wish-cta photo-cta">挂张照片</button>
      </div>
      <button id="photoClear" type="button" class="wish-cta photo-clear" hidden>把照片取下来</button>
      <button id="cleanToggle" type="button" class="wish-cta clean-cta">净屏观赏</button>
      """

PANEL = """
  <div id="wish-layer" class="wish-layer" aria-live="polite" aria-label="树上的祝福"></div>
  <div id="wishPanel" class="wish-panel" hidden role="dialog" aria-modal="true" aria-labelledby="wishTitle">
    <form class="wish-form" id="wishForm" novalidate>
      <h2 id="wishTitle">挂一句祝福</h2>
      <p class="sub">写下来，它就挂在树上。然后把链接发给对方，他一打开就能看到。</p>
      <label>
        <span>祝福内容</span>
        <input id="wishText" type="text" maxlength="40" autocomplete="off"
               placeholder="愿你所求皆如愿，所行化坦途">
      </label>
      <label>
        <span>署名</span>
        <input id="wishFrom" type="text" maxlength="12" autocomplete="off"
               placeholder="留空则不署名">
      </label>
      <div class="row">
        <button type="button" class="ghost" id="wishCancel">取消</button>
        <button type="submit" class="primary" id="wishSave">挂上树</button>
      </div>
    </form>
  </div>
  <div id="wishToast" class="wish-toast" hidden>
    <span id="wishToastText"></span>
    <button type="button" id="wishCopy">复制链接</button>
  </div>
  <button id="cleanExit" type="button">退出观赏</button>
  <input id="photoInput" type="file" accept="image/*" multiple hidden>
"""

JS = """
  <script>
  /* ===================== 交互音效引擎 =====================
     视觉特效都是「发生即消失」的，缺一层听觉确认就会觉得轻飘飘。
     这里给每个可感知的事件配一声，全部用 Web Audio 合成，不加载音频文件。
     与背景音乐共用同一套审美：正弦/三角波为主，5120Hz 低通压掉毛刺，
     程序生成的卷积混响制造同一空间感。音效走独立 AudioContext，
     关掉 BGM 之后点击依然有反馈。
     ======================================================== */
  (function () {
    "use strict";
    var AC = window.AudioContext || window.webkitAudioContext;
    var ctx = null, bus = null, lim = null, dry = null, wetIn = null;
    var lastPoke = 0, pendingRing = false, VOL = 0.62, probe = null;

    // 噪声乘指数衰减当脉冲响应，和 BGM 用的是同一思路
    function makeIR(sec, decay) {
      var rate = ctx.sampleRate, len = Math.max(1, Math.floor(rate * sec));
      var buf = ctx.createBuffer(2, len, rate);
      for (var ch = 0; ch < 2; ch++) {
        var d = buf.getChannelData(ch);
        for (var i = 0; i < len; i++) {
          var x = i / len;
          d[i] = (Math.random() * 2 - 1) * Math.pow(1 - x, decay);
        }
      }
      return buf;
    }

    function init() {
      if (ctx || !AC) return ctx;
      try {
        ctx = new AC();
        // 总线：所有音效 -> bus -> 限幅 -> 高通(去直流轰隆) -> 扬声器
        // 限幅是为了连点和 BGM 同时在场时不炸，也让整体能做得更响
        bus = ctx.createGain(); bus.gain.value = VOL;
        lim = ctx.createDynamicsCompressor();
        lim.threshold.value = -9; lim.knee.value = 8; lim.ratio.value = 5;
        lim.attack.value = 0.002; lim.release.value = 0.14;
        var hp = ctx.createBiquadFilter();
        hp.type = "highpass"; hp.frequency.value = 110; hp.Q.value = 0.6;
        bus.connect(lim); lim.connect(hp); hp.connect(ctx.destination);

        // 干湿两路：干声清晰，湿声负责空间
        dry = ctx.createGain(); dry.gain.value = 0.88; dry.connect(bus);
        var lp = ctx.createBiquadFilter();
        lp.type = "lowpass"; lp.frequency.value = 5120; lp.Q.value = 0.4;
        var conv = ctx.createConvolver(); conv.buffer = makeIR(2.6, 2.7);
        wetIn = ctx.createGain(); wetIn.gain.value = 0.5;
        wetIn.connect(lp); lp.connect(conv); conv.connect(bus);
      } catch (e) { ctx = null; }
      return ctx;
    }

    function ready() {
      if (!init()) return null;
      if (ctx.state === "suspended" && ctx.resume) { try { ctx.resume(); } catch (e) {} }
      return ctx;
    }

    // 单个分音：振荡器 + 指数包络 + 可选声像 + 可选混响送出
    function tone(o) {
      if (!ctx) return;
      var t0 = o.at, dur = o.dur;
      var g = ctx.createGain();
      var osc = ctx.createOscillator();
      osc.type = o.type || "sine";
      osc.frequency.setValueAtTime(o.f0, t0);
      if (o.f1 && o.f1 !== o.f0) {
        osc.frequency.exponentialRampToValueAtTime(o.f1, t0 + (o.glide || dur * 0.6));
      }
      var att = o.attack === undefined ? 0.006 : o.attack;
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.linearRampToValueAtTime(o.gain, t0 + att);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);

      var tail = g;
      if (o.pan && ctx.createStereoPanner) {
        var p = ctx.createStereoPanner();
        p.pan.value = Math.max(-1, Math.min(1, o.pan));
        g.connect(p); tail = p;
      }
      osc.connect(g);
      tail.connect(dry);
      if (o.send) {
        var s = ctx.createGain(); s.gain.value = o.send;
        tail.connect(s); s.connect(wetIn);
      }
      osc.start(t0); osc.stop(t0 + dur + 0.05);
    }

    /* ---- 1) 点击冲击波：低频体感 + 木质触感 + 高频闪片 ---- */
    // 连点按五声音阶（C D E G A C）上行，戳粒子时像在弹琴而不是重复哔声
    var STEP = [0, 2, 4, 7, 9, 12];
    var streak = 0;

    function poke(nx, ny) {
      if (!ready()) return;
      var now = ctx.currentTime;
      var gap = now - lastPoke;
      if (gap < 0.085) return;                 // 按住拖拽时不要连成机关枪
      var damp = gap < 0.24 ? 0.58 : 1;        // 连点自动让位
      streak = gap < 0.9 ? (streak + 1) % STEP.length : 0;
      lastPoke = now;

      var t0 = now + 0.006;
      var pan = (typeof nx === "number" ? nx : 0) * 0.72;
      var amp = damp;
      var ratio = Math.pow(2, STEP[streak] / 12);   // 音阶位移

      // 低频：148 -> 46Hz 快速下滑，给出「戳到实体」的冲击
      tone({ type: "sine", f0: 148, f1: 46, glide: 0.15, at: t0, dur: 0.42,
             gain: 0.43 * amp, attack: 0.008, pan: pan * 0.4, send: 0.22 });
      // 中频：三角波短促下滑，类似檀板/木质敲击，补上「实体感」
      tone({ type: "triangle", f0: 640 * ratio, f1: 372 * ratio, glide: 0.045,
             at: t0, dur: 0.105, gain: 0.13 * amp, attack: 0.003, pan: pan, send: 0.3 });
      // 高频：三个稀疏泛音，对应波纹边缘那一圈亮点
      var sparks = [[2634, 0.088, 0.62], [3971, 0.054, 0.74], [5488, 0.030, 0.86]];
      for (var i = 0; i < sparks.length; i++) {
        tone({ type: "sine", f0: sparks[i][0] * ratio, at: t0 + 0.004 + i * 0.007,
               dur: sparks[i][2], gain: sparks[i][1] * amp,
               attack: 0.004, pan: -pan * 0.55, send: 0.72 });
      }
    }

    /* ---- 2) 挂卡：一声清越的钟（原来挂在 destination 上偏干，改走混响） ---- */
    function ring() {
      if (!ready()) return;
      var t0 = ctx.currentTime + 0.02;
      var base = [1174.66, 1567.98, 2349.32];
      for (var i = 0; i < base.length; i++) {
        tone({ type: "sine", f0: base[i], at: t0 + i * 0.014,
               dur: 1.3 + i * 0.2, gain: 0.34 / (i * 0.75 + 1),
               attack: 0.005, pan: (i - 1) * 0.18, send: 0.8 });
      }
    }

    /* ---- 3) 分享开场：C 大调琶音铺开，只在首次手势后响 ---- */
    function spread() {
      if (!ready()) return;
      var t0 = ctx.currentTime + 0.03;
      var notes = [523.25, 659.25, 783.99, 1046.5];
      for (var i = 0; i < notes.length; i++) {
        var pan = (i - 1.5) * 0.3;
        tone({ type: "sine", f0: notes[i], at: t0 + i * 0.108,
               dur: 1.9 - i * 0.1, gain: 0.24, attack: 0.01, pan: pan, send: 0.92 });
        tone({ type: "sine", f0: notes[i] * 2.02, at: t0 + i * 0.108,
               dur: 0.85, gain: 0.07, attack: 0.006, pan: pan, send: 0.86 });
      }
    }

    /* ---- 4) 面板开合：一条带通噪声扫频，替代生硬的出现/消失 ---- */
    function swoosh(up) {
      if (!ready()) return;
      var now = ctx.currentTime;
      var len = Math.floor(ctx.sampleRate * 0.34);
      var buf = ctx.createBuffer(1, len, ctx.sampleRate);
      var d = buf.getChannelData(0);
      for (var i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / len);
      var src = ctx.createBufferSource(); src.buffer = buf;
      var bp = ctx.createBiquadFilter();
      bp.type = "bandpass"; bp.Q.value = 1.5;
      bp.frequency.setValueAtTime(up ? 360 : 1900, now);
      bp.frequency.exponentialRampToValueAtTime(up ? 2200 : 420, now + 0.3);
      var g = ctx.createGain();
      g.gain.setValueAtTime(0.0001, now);
      g.gain.linearRampToValueAtTime(0.21, now + 0.06);
      g.gain.exponentialRampToValueAtTime(0.0001, now + 0.32);
      src.connect(bp); bp.connect(g); g.connect(dry);
      var s = ctx.createGain(); s.gain.value = 0.55;
      g.connect(s); s.connect(wetIn);
      src.start(now); src.stop(now + 0.36);
    }

    /* ---- 浏览器拦截自动播放：分享进来时的钟声要等第一次手势 ---- */
    function queueRing() { pendingRing = true; }
    function arm() {
      if (!pendingRing) return;
      pendingRing = false;
      ring();
    }

    window.__sfx = {
      poke: poke, ring: ring, spread: spread, swoosh: swoosh,
      queueRing: queueRing, arm: arm,
      get ctx() { return ctx; },
      setVolume: function (v) {
        VOL = Math.max(0, Math.min(1, v));
        if (bus) bus.gain.value = VOL;
      },
      // 调试钩子：控制台用它挂 AnalyserNode 检查电平
      _probe: function () {
        if (!ctx || !bus) return null;
        if (!probe) { probe = ctx.createAnalyser(); probe.fftSize = 2048; lim.connect(probe); }
        return probe;
      }
    };
  })();
  </script>

  <script>
  (function () {
    "use strict";
    var STORE = "wish_cards_v1", MAX = 5;
    var PAPERS = ["#f3e6cc", "#efe0e4", "#e3ecdf", "#f0e8d2", "#e7e3f0"];
    var TILT_JITTER = [0, 0.7, -0.5, 0.9, -0.6];

    var main = document.querySelector("main");
    var layer = document.getElementById("wish-layer");
    var toggle = document.getElementById("wishToggle");
    var panel = document.getElementById("wishPanel");
    var form = document.getElementById("wishForm");
    var input = document.getElementById("wishText");
    var fromInput = document.getElementById("wishFrom");
    var saveBtn = document.getElementById("wishSave");
    var cancelBtn = document.getElementById("wishCancel");
    var toast = document.getElementById("wishToast");
    var toastText = document.getElementById("wishToastText");
    var copyBtn = document.getElementById("wishCopy");
    if (!main || !layer || !toggle || !panel) return;

    /* ---------- 编解码：UTF-8 安全的 base64url ---------- */
    function enc(obj) {
      var bytes = new TextEncoder().encode(JSON.stringify(obj)), bin = "";
      for (var i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
      return btoa(bin).replace(/\\+/g, "-").replace(/\\//g, "_").replace(/=+$/, "");
    }
    function dec(str) {
      try {
        var b64 = str.replace(/-/g, "+").replace(/_/g, "/");
        while (b64.length % 4) b64 += "=";
        var bin = atob(b64), bytes = new Uint8Array(bin.length);
        for (var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
        return JSON.parse(new TextDecoder().decode(bytes));
      } catch (e) { return null; }
    }

    /* ---------- 本地留存 ---------- */
    function load() {
      try {
        var raw = localStorage.getItem(STORE);
        var arr = raw ? JSON.parse(raw) : [];
        return Array.isArray(arr) ? arr.slice(0, MAX) : [];
      } catch (e) { return []; }
    }
    function persist() {
      try { localStorage.setItem(STORE, JSON.stringify(list)); } catch (e) {}
    }

    /* ---------- 音效：统一交给全局引擎，复用它的混响总线 ---------- */
    function chime() {
      if (window.__sfx) window.__sfx.ring();
    }
    // 分享链接进来时还没有用户手势，浏览器会拦掉声音，先记账等第一次点击
    function chimeLater() {
      if (!window.__sfx) return;
      var c = window.__sfx.ctx;
      if (c && c.state === "running") window.__sfx.ring();
      else window.__sfx.queueRing();
    }

    /* ---------- 分享链接 ---------- */
    function shareURL(w) {
      try {
        var url = new URL(location.href);
        url.hash = "w=" + enc({ t: w.text, f: w.from || "" });
        return url.toString();
      } catch (e) {
        return location.href.split("#")[0] + "#w=" + enc({ t: w.text, f: w.from || "" });
      }
    }
    function copyText(text) {
      var ok = false;
      try {
        var ta = document.createElement("textarea");
        ta.value = text;
        ta.setAttribute("readonly", "");
        ta.style.cssText = "position:fixed;top:0;left:0;width:1px;height:1px;opacity:0;padding:0;border:0";
        document.body.appendChild(ta);
        ta.select();
        ta.setSelectionRange(0, text.length);
        ok = document.execCommand("copy");
        document.body.removeChild(ta);
      } catch (e) { ok = false; }
      if (ok) return Promise.resolve(true);
      if (navigator.clipboard && navigator.clipboard.writeText) {
        return navigator.clipboard.writeText(text).then(function () { return true; },
          function () { return false; });
      }
      return Promise.resolve(false);
    }

    /* ---------- 渲染 ---------- */
    var list = [];
    function render() {
      layer.textContent = "";
      var left = document.createElement("div");
      var right = document.createElement("div");
      left.className = "wish-col wish-col-l";
      right.className = "wish-col wish-col-r";

      list.forEach(function (w, i) {
        var card = document.createElement("div");
        card.className = "wish-card" + (w.shared ? " is-shared" : "");
        var isLeft = i % 2 === 0;
        card.style.setProperty("--tilt",
          ((isLeft ? 2.2 : -2.2) + TILT_JITTER[i % TILT_JITTER.length]).toFixed(1) + "deg");
        card.style.order = String(i);
        card.style.setProperty("--delay", (i * 0.14).toFixed(2) + "s");
        card.style.setProperty("--phase", (-(i * 1.7) % 8).toFixed(2) + "s");
        card.style.setProperty("--period", (7.5 + (i % 3) * 1.4).toFixed(1) + "s");
        card.style.setProperty("--paper", w.paper || PAPERS[i % PAPERS.length]);
        card.title = "点击复制这张祝福的分享链接";

        var pin = document.createElement("span");
        pin.className = "wish-pin";
        var inner = document.createElement("span");
        inner.className = "wish-inner";
        var body = document.createElement("span");
        body.className = "wish-body";
        body.textContent = w.text;
        inner.appendChild(body);
        if (w.from) {
          var from = document.createElement("span");
          from.className = "wish-from";
          from.textContent = "\\u2014 " + w.from;
          inner.appendChild(from);
        }
        card.appendChild(pin);
        card.appendChild(inner);
        card.addEventListener("click", function () { onCardClick(w); });
        (i % 2 === 0 ? left : right).appendChild(card);
      });

      if (left.childNodes.length) layer.appendChild(left);
      if (right.childNodes.length) layer.appendChild(right);
    }

    /* ---------- 面板 ---------- */
    var lastFocus = null;
    function openPanel() {
      if (!list.length) {
        input.value = "";
        fromInput.value = "";
      }
      lastFocus = document.activeElement;
      panel.hidden = false;
      toggle.classList.remove("hint");
      if (window.__sfx) window.__sfx.swoosh(true);
      setTimeout(function () { input.focus(); }, 30);
    }
    function closePanel() {
      panel.hidden = true;
      if (window.__sfx) window.__sfx.swoosh(false);
      if (lastFocus && lastFocus.focus) lastFocus.focus();
    }

    toggle.addEventListener("click", openPanel);
    cancelBtn.addEventListener("click", closePanel);
    panel.addEventListener("click", function (e) { if (e.target === panel) closePanel(); });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !panel.hidden) closePanel();
    });

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var text = (input.value || "").trim().slice(0, 40);
      if (!text) { input.focus(); return; }
      var wish = {
        text: text,
        from: (fromInput.value || "").trim().slice(0, 12),
        paper: PAPERS[list.length % PAPERS.length]
      };
      list = [wish].concat(list).slice(0, MAX);
      persist();
      render();
      chime();
      closePanel();
      showToast("祝福已挂上树", wish);
    });

    /* ---------- 提示条 ---------- */
    var toastTimer = 0, toastWish = null;
    function showToast(message, wish, hold, asUrl) {
      toastWish = wish || null;
      toastText.textContent = message;
      toast.classList.toggle("is-url", !!asUrl);
      copyBtn.hidden = !toastWish;
      toast.hidden = false;
      clearTimeout(toastTimer);
      toastTimer = setTimeout(function () { toast.hidden = true; }, hold || 4200);
    }
    // 给「照片上树」模块复用的提示条，省得再写一套
    window.__treeToast = function (message, hold) {
      showToast(message, null, hold || 3600);
    };
    copyBtn.addEventListener("click", function () {
      if (!toastWish) return;
      var url = shareURL(toastWish);
      copyText(url).then(function (ok) {
        if (ok) showToast("链接已复制，发给他吧", null, 2600);
        else showToast(url, null, 9000, true);
      });
    });
    function onCardClick(w) {
      var url = shareURL(w);
      copyText(url).then(function (ok) {
        if (ok) showToast("这张祝福的链接已复制", null, 2800);
        else showToast(url, null, 9000, true);
      });
    }

    /* ---------- 鼠标视差：让卡片像挂在近景 ---------- */
    if (window.matchMedia("(hover: hover)").matches) {
      var tx = 0, ty = 0, cx = 0, cy = 0, raf = 0;
      function tick() {
        cx += (tx - cx) * 0.08;
        cy += (ty - cy) * 0.08;
        layer.style.setProperty("--wish-px", cx.toFixed(2) + "px");
        layer.style.setProperty("--wish-py", cy.toFixed(2) + "px");
        raf = (Math.abs(tx - cx) + Math.abs(ty - cy) > 0.06) ? requestAnimationFrame(tick) : 0;
      }
      main.addEventListener("pointermove", function (e) {
        if (e.pointerType && e.pointerType === "touch") return;
        tx = (e.clientX / window.innerWidth - 0.5) * -17;
        ty = (e.clientY / window.innerHeight - 0.5) * -11;
        if (!raf) raf = requestAnimationFrame(tick);
      }, { passive: true });
    }

    /* ---------- 启动 ---------- */
    list = load();

    // 首次手势时解锁音频，顺便把分享场景里排队的钟声放出来
    document.addEventListener("pointerdown", function () {
      if (window.__sfx) window.__sfx.arm();
    }, { capture: true, passive: true });

    function readShared() {
      var m = /(?:^|[#&])w=([^&]+)/.exec(location.hash || "");
      if (!m) return null;
      var d = dec(decodeURIComponent(m[1]));
      if (!d || !d.t) return null;
      return {
        text: String(d.t).slice(0, 40),
        from: String(d.f || "").slice(0, 12),
        paper: "#f6e7bd",
        shared: true
      };
    }

    function takeShared(w) {
      list = [w].concat(list.filter(function (x) { return x.text !== w.text; })).slice(0, MAX);
      render();
      showToast("朋友给你留了一句祝福", null, 5200);
      setTimeout(chimeLater, 900);
    }

    var shared = readShared();
    if (shared) {
      list = [shared].concat(list.filter(function (w) { return w.text !== shared.text; })).slice(0, MAX);
      render();
      showToast("朋友给你留了一句祝福", null, 5200);
      setTimeout(chimeLater, 900);
    } else {
      render();
      setTimeout(function () { toggle.classList.add("hint"); }, list.length ? 5200 : 3200);
    }

    window.addEventListener("hashchange", function () {
      var w = readShared();
      if (w) takeShared(w);
    });
  })();

  /* ===================== 净屏观赏 =====================
     把控制栏、祝福入口、挂卡全部收掉，只留树与画面，方便录屏。
     退出：右上角浮动按钮 / 键盘 P / Esc。
     顺手在观赏态下加一条 3 秒无操作就淡出光标的行为，录屏更干净。 */
  (function () {
    "use strict";
    var body = document.body;
    var enter = document.getElementById("cleanToggle");
    var exit = document.getElementById("cleanExit");
    if (!enter || !exit) return;
    var idleTimer = 0;

    function setClean(on) {
      body.classList.toggle("clean-mode", on);
      if (on) {
        armIdleHide();
      } else {
        clearTimeout(idleTimer);
        body.style.cursor = "";
      }
    }

    function armIdleHide() {
      clearTimeout(idleTimer);
      body.style.cursor = "";
      idleTimer = setTimeout(function () {
        if (body.classList.contains("clean-mode")) body.style.cursor = "none";
      }, 3000);
    }

    enter.addEventListener("click", function () { setClean(true); });
    exit.addEventListener("click", function () { setClean(false); });

    document.addEventListener("keydown", function (e) {
      var tag = (e.target && e.target.tagName) || "";
      if (tag === "INPUT" || tag === "TEXTAREA") return;
      if (e.key === "p" || e.key === "P") {
        setClean(!body.classList.contains("clean-mode"));
      } else if (e.key === "Escape") {
        setClean(false);
      }
    });

    document.addEventListener("pointermove", function () {
      if (body.classList.contains("clean-mode")) armIdleHide();
    });
  })();

  /* ===================== 照片上树 =====================
     照片用 Canvas 缩到 720px 再转 JPEG，塞进 localStorage 也就百来 KB。
     真正的上树在 3D 那边（window.__treePhoto），这里只管取图、压缩、存档。 */
  (function () {
    "use strict";
    var KEY = "tree_photos_v1", MAX = 4;
    var toggle = document.getElementById("photoToggle");
    var clearBtn = document.getElementById("photoClear");
    var input = document.getElementById("photoInput");
    if (!toggle || !input) return;

    var saved = [];
    try {
      var raw = localStorage.getItem(KEY);
      var arr = raw ? JSON.parse(raw) : [];
      if (Array.isArray(arr)) saved = arr.slice(-MAX);
    } catch (e) { saved = []; }

    function say(message, hold) {
      if (window.__treeToast) window.__treeToast(message, hold);
    }
    function persist() {
      try {
        if (saved.length) localStorage.setItem(KEY, JSON.stringify(saved));
        else localStorage.removeItem(KEY);
      } catch (e) {}
    }
    function syncClear() {
      if (clearBtn) clearBtn.hidden = saved.length === 0;
    }
    function mount(url) {
      return new Promise(function (resolve) {
        var img = new Image();
        img.onload = function () {
          if (window.__treePhoto) window.__treePhoto.add(img);
          resolve(true);
        };
        img.onerror = function () { resolve(false); };
        img.src = url;
      });
    }
    // 走 FileReader 而不是 blob URL：页面 CSP 的 img-src 只放行 data:
    function shrink(file) {
      return new Promise(function (resolve) {
        var reader = new FileReader();
        reader.onerror = function () { resolve(null); };
        reader.onload = function () {
          var img = new Image();
          img.onerror = function () { resolve(null); };
          img.onload = function () {
            var limit = 720;
            var scale = Math.min(1, limit / Math.max(img.width, img.height));
            var w = Math.max(1, Math.round(img.width * scale));
            var h = Math.max(1, Math.round(img.height * scale));
            var canvas = document.createElement("canvas");
            canvas.width = w;
            canvas.height = h;
            canvas.getContext("2d").drawImage(img, 0, 0, w, h);
            try { resolve(canvas.toDataURL("image/jpeg", 0.84)); }
            catch (e) { resolve(null); }
          };
          img.src = reader.result;
        };
        reader.readAsDataURL(file);
      });
    }

    toggle.addEventListener("click", function () {
      if (!window.__treePhoto) { say("这个浏览器跑不了 3D，照片暂时挂不上去"); return; }
      input.click();
    });

    if (clearBtn) clearBtn.addEventListener("click", function () {
      saved = [];
      persist();
      if (window.__treePhoto) window.__treePhoto.clear();
      syncClear();
      say("照片已从树上取下来");
    });

    input.addEventListener("change", function () {
      var files = Array.prototype.slice.call(input.files || []).slice(0, MAX);
      input.value = "";
      if (!files.length) return;
      var queue = Promise.resolve();
      files.forEach(function (file) {
        queue = queue.then(function () {
          return shrink(file).then(function (url) {
            if (!url) return null;
            saved.push(url);
            if (saved.length > MAX) saved = saved.slice(-MAX);
            return mount(url);
          });
        });
      });
      queue.then(function () {
        persist();
        syncClear();
        say(saved.length >= MAX ? "树上已经 4 张了，再加会换掉最早那张" : "照片挂上树了");
      });
    });

    syncClear();
    saved.forEach(function (url) { mount(url); });
  })();
  </script>
"""


# ======================================================================
# 特效补丁：待机微动 + 点击冲击波 + 深度雾
# shader 存在 JSON 字符串里，换行是字面的 \n 两字符，故用 \\n 表示
# ======================================================================
FX_SHADER = [
    # 顶点：新增 uniform
    (
        "uniform float u_snow;\\nuniform vec2 u_ribbon_bounds;",
        "uniform float u_snow;\\n"
        "uniform vec2 u_poke;\\n"
        "uniform float u_poke_amp;\\n"
        "uniform float u_aspect;\\n"
        "uniform float u_fog_near;\\n"
        "uniform float u_fog_far;\\n"
        "uniform vec2 u_ribbon_bounds;",
    ),
    # 顶点：新增输出
    (
        "flat out int v_kind;\\nvoid main()",
        "flat out int v_kind;\\nout float v_fog;\\nvoid main()",
    ),
    # 顶点：屏幕空间斥力形变（不依赖拾取）
    (
        "vec4 clip = u_mvp * vec4(p, 1.0);\\n    gl_Position = clip;",
        "vec4 clip = u_mvp * vec4(p, 1.0);\\n"
        "    if (u_poke_amp != 0.0) {\\n"
        "        vec2 ndc = clip.xy / max(clip.w, 0.001);\\n"
        "        vec2 raw = ndc - u_poke;\\n"
        "        float dist = length(raw * vec2(u_aspect, 1.0));\\n"
        "        float infl = exp(-dist * dist * 7.0);\\n"
        "        vec2 dir = raw / max(length(raw), 0.001);\\n"
        "        clip.xy += vec2(dir.x / max(u_aspect, .001), dir.y)"
        " * infl * u_poke_amp * .11 * clip.w;\\n"
        "    }\\n"
        "    gl_Position = clip;",
    ),
    # 顶点：输出雾系数
    (
        "v_kind = kind;\\n}",
        "v_kind = kind;\\n    v_fog = smoothstep(u_fog_near, u_fog_far, clip.w);\\n}",
    ),
    # 像素：接收雾系数
    (
        "flat in int v_kind;\\nout vec4 frag;",
        "flat in int v_kind;\\nin float v_fog;\\nout vec4 frag;",
    ),
    # 像素：星星分支也要吃雾
    (
        "frag = vec4((v_color * star5_emission(p,u_time)) * u_scene_scale, 1.0);",
        "frag = vec4((v_color * star5_emission(p,u_time)) * mix(1.0, .58, v_fog)"
        " * u_scene_scale, 1.0);",
    ),
    # 像素：常规分支吃雾
    (
        "frag = vec4((emission*pulse*gain*normalization) * u_scene_scale, 1.0);",
        "emission *= mix(1.0, .58, v_fog);\\n"
        "    frag = vec4((emission*pulse*gain*normalization) * u_scene_scale, 1.0);",
    ),
]

FX_RUNTIME = [
    # 1) 注册新 uniform
    (
        '      ...sceneUniforms, "u_pixel_scale", "u_ribbon_bounds", "u_snow", "u_density_normalizer",\n    ]);',
        '      ...sceneUniforms, "u_pixel_scale", "u_ribbon_bounds", "u_snow", "u_density_normalizer",\n'
        '      "u_poke", "u_poke_amp", "u_aspect", "u_fog_near", "u_fog_far",\n    ]);',
    ),
    # 2) 独立时钟 + 冲击波状态
    (
        "  let playhead = 0, playing = true, poseOverride = null, themeOverride = null;",
        "  let playhead = 0, playing = true, poseOverride = null, themeOverride = null;\n"
        "  let clock = 0, pokeX = 0, pokeY = 0, pokeAt = -99, pokeAmp = 0, idleGate = 0;",
    ),
    # 3) 时钟推进 + 阻尼振荡包络
    (
        '''      if (playhead === clipLength) {
        playing = false;
        play.textContent = "播放";
      }
    }''',
        '''      if (playhead === clipLength) {
        playing = false;
        play.textContent = "播放";
      }
    }
    clock = (clock + dt) % 3600;
    const pokeAge = clock - pokeAt;
    pokeAmp = pokeAge >= 0 && pokeAge < 2.4
      ? Math.min(1, pokeAge * 15) * Math.exp(-pokeAge * 2.4) * Math.cos(pokeAge * 6.5) : 0;''',
    ),
    # 4) 着色器时间改用独立时钟，演出结束后仍持续微动
    (
        "render(poseOverride || cameraAt(playhead), weights, playhead, intro, wave);",
        "render(poseOverride || cameraAt(playhead), weights, clock, intro, wave);",
    ),
    # 5) 不再停帧
    (
        '''    if (playing || (themeOverride && elapsed < data.fadeSeconds)) schedule();
    else lastFrame = null;''',
        "    schedule();",
    ),
    # 6) 待机时限帧到约 30fps，省电
    (
        '''  function animate(now) {
    nextFrame = null;
    try {''',
        '''  function animate(now) {
    nextFrame = null;
    if (!playing && now - idleGate < 33) { schedule(); return; }
    idleGate = now;
    try {''',
    ),
    # 7) 每帧上传冲击波参数
    (
        "      if (pass === particles) {\n        gl.uniform1f(pass.u.u_pixel_scale,",
        "      if (pass === particles) {\n"
        "        gl.uniform2f(pass.u.u_poke, pokeX, pokeY);\n"
        "        gl.uniform1f(pass.u.u_poke_amp, pokeAmp);\n"
        "        gl.uniform1f(pass.u.u_aspect, aspect);\n"
        "        gl.uniform1f(pass.u.u_fog_near, 13.5);\n"
        "        gl.uniform1f(pass.u.u_fog_far, 33);\n"
        "        gl.uniform1f(pass.u.u_pixel_scale,",
    ),
    # 8) 点击记录 NDC 坐标
    (
        '  window.addEventListener("resize", schedule);',
        '''  canvas.addEventListener("pointerdown", (event) => {
    const rect = canvas.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    pokeX = ((event.clientX - rect.left) / rect.width) * 2 - 1;
    pokeY = 1 - ((event.clientY - rect.top) / rect.height) * 2;
    pokeAt = clock;
    if (window.__sfx) window.__sfx.poke(pokeX, pokeY);
  }, { passive: true });

  window.addEventListener("resize", schedule);''',
    ),
]


def apply_fx(src):
    """把特效补丁逐条落到源码上，任何一处锚点丢失都立即报错。"""
    for i, (old, new) in enumerate(FX_SHADER):
        if old not in src:
            raise SystemExit("shader 补丁 #%d 锚点未找到：%r" % (i, old[:70]))
        src = src.replace(old, new, 1)
    for i, (old, new) in enumerate(FX_RUNTIME):
        if old not in src:
            raise SystemExit("运行时补丁 #%d 锚点未找到：%r" % (i, old[:70]))
        src = src.replace(old, new, 1)
    return src


# ======================================================================
# 树顶心形灯
# 树顶那颗五角星是 kind 9 的单个大点精灵，粒子数据是离线烘焙的。这里不动
# 15.7 万个烘焙顶点，只在运行时往顶点缓冲末尾追加一个 kind 15 的粒子，
# 再在像素着色器里给它一个心形轮廓（隐式曲线 (x²+y²-1)³-x²y³ 的零等值面）。
# ======================================================================
CROWN_FN = (
    "vec3 heart_emission(vec2 point_coord, float time) {\\n"
    "    vec2 p = vec2(point_coord.x, -point_coord.y) * 1.62;\\n"
    "    float g = p.x * p.x + p.y * p.y - 1.0;\\n"
    "    float shape = g * g * g - p.x * p.x * p.y * p.y * p.y;\\n"
    "    float w = max(fwidth(shape), 1e-5);\\n"
    "    float sd = shape / w;\\n"
    "    float cover = 1.0 - smoothstep(-0.85, 0.85, sd);\\n"
    "    // 精灵是方的：所有外溢辉光都要在方框内收干净，否则会露出一个方框\\n"
    "    float inside = 1.0 - smoothstep(1.18, 1.58, length(p));\\n"
    "    float core = exp(-dot(p, p) * 1.6);\\n"
    "    float rim = exp(-max(-sd, 0.0) * 0.45) * cover;\\n"
    "    vec3 rose = vec3(2.15, 1.02, 1.12);\\n"
    "    vec3 gold = vec3(3.05, 1.90, 0.98);\\n"
    "    vec3 body = mix(rose, gold, clamp(p.y * 0.5 + 0.55, 0.0, 1.0))\\n"
    "              * (cover * 0.74 + rim * 0.72);\\n"
    "    body += vec3(3.2, 2.5, 1.9) * cover * core * 0.45;\\n"
    "    float halo = exp(-max(sd, 0.0) / 20.0) * (1.0 - cover) * 0.50 * inside;\\n"
    "    vec3 glow = vec3(1.42, 0.80, 0.66) * halo;\\n"
    "    float pulse = 0.90 + 0.10 * sin(time * 1.35);\\n"
    "    vec3 warm = (body + glow) * inside;\\n"
    "    float lum = dot(warm, vec3(0.22, 0.70, 0.08));\\n"
    "    vec3 silver = lum * vec3(0.96, 1.02, 1.16);\\n"
    "    vec3 frost = lum * mix(vec3(0.42, 0.86, 1.45), vec3(0.85, 1.02, 1.25), core);\\n"
    "    vec3 jade = warm * vec3(0.80, 1.02, 0.84);\\n"
    "    vec3 champagne = lum * vec3(1.18, 1.02, 0.80);\\n"
    "    return theme_color(silver, frost, jade, champagne, warm) * pulse;\\n"
    "}\\n"
)

CROWN_SHADER = [
    # 顶点：精灵尺寸与上限，和五角星同一档
    (
        "if (kind == 9) sz *= 1.6;",
        "if (kind == 9) sz *= 1.6;\\n    if (kind == 15) sz *= 1.62;",
    ),
    (
        "float max_size = (kind == 9) ? 153.6 :",
        "float max_size = (kind == 9 || kind == 15) ? 153.6 :",
    ),
    # 顶点：跟着开场一起长出来
    (
        "    v_color = in_color;",
        "    v_color = in_color;\\n"
        "    if (kind == 15) v_color *= smoothstep(.50, .92, u_intro);",
    ),
    # 像素：心形发光函数（锚点用像素着色器独有的注释，避免和顶点着色器撞车）
    (
        "// Unit five-point star: outer radius 0.83, inner/outer ratio 0.46.",
        CROWN_FN + "// Unit five-point star: outer radius 0.83, inner/outer ratio 0.46.",
    ),
    # 像素：kind 15 走心形分支（和五角星一样吃深度雾）
    (
        "float rr = dot(p,p);",
        "float rr = dot(p,p);\\n"
        "    if (v_kind == 15) {\\n"
        "        frag = vec4((v_color * heart_emission(p, u_time))\\n"
        "            * mix(1.0, .58, v_fog) * u_scene_scale, 1.0);\\n"
        "        return;\\n"
        "    }",
    ),
]

CROWN_RUNTIME = [
    # 1) 半精度打包 + 追加心形粒子（x,y,z, r,g,b, size, phase, kind, speed）
    (
        "  function shader(type, source) {",
        "  // ---- 树顶心形灯：往粒子缓冲末尾补一个 kind 15 的点 ----\n"
        "  function half(value) {\n"
        "    const sign = value < 0 ? 1 : 0;\n"
        "    const v = Math.abs(value);\n"
        "    if (!v) return sign << 15;\n"
        "    const exponent = Math.floor(Math.log2(v));\n"
        "    const e = exponent + 15;\n"
        "    if (e <= 0) return sign << 15;\n"
        "    if (e >= 31) return (sign << 15) | 0x7bff;\n"
        "    const m = Math.round((v / Math.pow(2, exponent) - 1) * 1024);\n"
        "    return (sign << 15) | ((m >= 1024 ? e + 1 : e) << 10) | (m & 1023);\n"
        "  }\n"
        "  const CROWN = (() => {\n"
        "    const spec = [[0, 0, 11.05, 1.0, .60, .66, 1.0, .40, 15, 0]];\n"
        "    const bytes = new Uint8Array(spec.length * 20);\n"
        "    const view = new DataView(bytes.buffer);\n"
        "    spec.forEach((vertex, index) => {\n"
        "      for (let slot = 0; slot < 10; slot += 1) {\n"
        "        view.setUint16(index * 20 + slot * 2, half(vertex[slot]), true);\n"
        "      }\n"
        "    });\n"
        "    return bytes;\n"
        "  })();\n"
        "  const CROWN_COUNT = CROWN.length / 20;\n"
        "  function withCrown(vertices) {\n"
        "    const out = new Uint8Array(vertices.length + CROWN.length);\n"
        "    out.set(vertices, 0);\n"
        "    out.set(CROWN, vertices.length);\n"
        "    return out;\n"
        "  }\n"
        "\n"
        "  function shader(type, source) {",
    ),
    # 2) 上传时带上补的那一个点
    (
        "    particleVao = geometry(particles, decode(data.particles), [",
        "    particleVao = geometry(particles, withCrown(decode(data.particles)), [",
    ),
    # 3) 绘制数量同步 +1
    (
        "        gl.drawArrays(gl.POINTS, 0, data.particleCount);",
        "        gl.drawArrays(gl.POINTS, 0, data.particleCount + CROWN_COUNT);",
    ),
]


def apply_crown(src):
    for i, (old, new) in enumerate(CROWN_SHADER):
        if old not in src:
            raise SystemExit("心形灯 shader 补丁 #%d 锚点未找到：%r" % (i, old[:70]))
        src = src.replace(old, new, 1)
    for i, (old, new) in enumerate(CROWN_RUNTIME):
        if old not in src:
            raise SystemExit("心形灯运行时补丁 #%d 锚点未找到：%r" % (i, old[:70]))
        src = src.replace(old, new, 1)
    return src


# ======================================================================
# 照片上树
# 树上挂照片走独立的一趟绘制：每张照片一个带贴图的四边形，绕树轴公转、
# 朝相机做 billboard，挂点带一点钟摆式摆动。画在粒子/光带之后、泛光提取
# 之前，所以亮部会自然吃到一层辉光。
# ======================================================================
PHOTO_VS = (
    "#version 300 es\\n"
    "precision highp float;\\n"
    "in vec2 in_pos;\\n"
    "uniform mat4 u_mvp;\\n"
    "uniform vec3 u_center, u_right, u_up;\\n"
    "uniform vec2 u_half;\\n"
    "uniform float u_time, u_phase, u_alpha;\\n"
    "out vec2 v_uv;\\n"
    "void main() {\\n"
    "    float swing = 0.055 * sin(u_time * 0.85 + u_phase);\\n"
    "    float c = cos(swing), s = sin(swing);\\n"
    "    vec2 q = mat2(c, s, -s, c) * in_pos * mix(0.88, 1.0, u_alpha);\\n"
    "    vec3 world = u_center + u_right * (q.x * u_half.x) + u_up * (q.y * u_half.y);\\n"
    "    gl_Position = u_mvp * vec4(world, 1.0);\\n"
    "    v_uv = vec2(in_pos.x * 0.5 + 0.5, (0.5 - in_pos.y) / 2.5);\\n"
    "}"
)

PHOTO_FS = (
    "#version 300 es\\n"
    "precision highp float;\\n"
    "uniform sampler2D u_photo;\\n"
    "uniform float u_time, u_phase, u_alpha, u_scene_scale;\\n"
    "in vec2 v_uv;\\n"
    "out vec4 frag;\\n"
    "void main() {\\n"
    "    float strip = 0.5 / 2.5;\\n"
    "    // 卡片上方那段留白画成挂绳，照片才像挂在树上而不是浮着\\n"
    "    if (v_uv.y < strip) {\\n"
    "        float t = v_uv.y / strip;\\n"
    "        float line = 1.0 - smoothstep(0.014, 0.034, abs(v_uv.x - 0.5));\\n"
    "        vec3 cord = vec3(2.00, 1.55, 0.92) * (0.35 + 0.65 * t);\\n"
    "        frag = vec4(cord * u_scene_scale, line * 0.92 * u_alpha);\\n"
    "        return;\\n"
    "    }\\n"
    "    float cv = (v_uv.y - strip) / (1.0 - strip);\\n"
    "    vec2 p = vec2(v_uv.x * 2.0 - 1.0, cv * 2.0 - 1.0);\\n"
    "    vec2 a = abs(p);\\n"
    "    float r = 0.13;\\n"
    "    float d = length(max(a - (1.0 - r), 0.0))\\n"
    "            + min(max(a.x, a.y) - (1.0 - r), 0.0) - r;\\n"
    "    float mask = 1.0 - smoothstep(-0.008, 0.008, d);\\n"
    "    vec3 src = pow(max(texture(u_photo, vec2(v_uv.x, cv)).rgb, vec3(0.0)), vec3(0.92)) * 1.06;\\n"
    "    // 场景是 HDR + 1-exp() 色调映射：先取反函数，照片才不会被压平变色\\n"
    "    vec3 tex = -log(max(vec3(1.0) - clamp(src, 0.0, 0.92), vec3(0.02))) / 0.9;\\n"
    "    vec3 gold = vec3(1.75, 1.22, 0.66);\\n"
    "    float border = smoothstep(-0.075, -0.030, d) * mask;\\n"
    "    vec3 col = mix(tex, gold, border * 0.92);\\n"
    "    vec2 pin = vec2(p.x * 1.6, (p.y + 1.0) * 3.2);\\n"
    "    col += vec3(1.45, 1.10, 0.68) * exp(-dot(pin, pin) * 12.0) * 0.8;\\n"
    "    float halo = exp(-max(d, 0.0) * 8.0) * (1.0 - mask) * 0.34;\\n"
    "    col += gold * halo;\\n"
    "    float alpha = clamp(mask + halo * 0.9, 0.0, 1.0) * u_alpha;\\n"
    "    frag = vec4(col * u_scene_scale, alpha);\\n"
    "}"
)

PHOTO_RUNTIME = [
    # 1) 着色器源码塞进 data.shaders，共用 program() 的编译路径
    (
        '  const data = JSON.parse(document.getElementById("scene-data").textContent);',
        '  const data = JSON.parse(document.getElementById("scene-data").textContent);\n'
        '  data.shaders.PHOTO_VS = "%s";\n'
        '  data.shaders.PHOTO_FS = "%s";' % (PHOTO_VS, PHOTO_FS),
    ),
    # 2) 句柄声明
    (
        "  let particles, ribbon, extract, blur, composite;",
        "  let particles, ribbon, extract, blur, composite, photo;",
    ),
    (
        "  let particleVao, ribbonVao, extractVao, blurVao, compositeVao;",
        "  let particleVao, ribbonVao, extractVao, blurVao, compositeVao, photoVao;",
    ),
    # 3) 照片管线：程序 + 单位四边形（上边贴挂点，向下垂）
    (
        """    composite = program("QUAD_VS", "COMPOSITE_FS", [
      "u_scene", "u_bloom", "u_bloom_strength", "u_exposure", "u_aspect", "u_scene_scale", themeUniform,
    ]);""",
        """    composite = program("QUAD_VS", "COMPOSITE_FS", [
      "u_scene", "u_bloom", "u_bloom_strength", "u_exposure", "u_aspect", "u_scene_scale", themeUniform,
    ]);
    photo = program("PHOTO_VS", "PHOTO_FS", [
      "u_mvp", "u_time", "u_center", "u_right", "u_up", "u_half", "u_phase", "u_alpha",
      "u_photo", "u_scene_scale",
    ]);
    photoVao = geometry(photo, new Float32Array([-1, 0.5, 1, 0.5, -1, -2, 1, -2]),
      [["in_pos", 2]], gl.FLOAT, 4);""",
    ),
    # 4) 贴图单元固定用 2，避开合成那一趟的 0/1
    (
        "    gl.uniform1f(composite.u.u_exposure, data.exposure);",
        "    gl.uniform1f(composite.u.u_exposure, data.exposure);\n"
        "    gl.useProgram(photo.p);\n"
        "    gl.uniform1i(photo.u.u_photo, 2);",
    ),
    # 5) 照片的状态、贴图、绘制与对外接口
    (
        "  function render(pose, weights, time, intro, wave) {",
        """  // ---- 照片上树 ----
  const photoItems = [];
  const photoRight = [0, 0, 0], photoUp = [0, 0, 0];
  let photoClock = 0;

  // 树是个锥体：z=0.5 处半径约 3.6，到 z=9.5 收成尖
  function coneRadius(z) {
    return 3.62 * Math.max(0.02, 1 - (z - 0.5) / 9);
  }

  function relayoutPhotos() {
    const total = photoItems.length;
    const step = Math.PI * 2 / Math.max(total, 3);
    photoItems.forEach((item, index) => {
      const f = total === 1 ? 0.40 : index / (total - 1);
      item.z = 6.9 - f * 2.9;
      item.angle = -1.2 + index * step;
      item.phase = index * 1.63;
    });
  }

  function photoTexture(image) {
    const texture = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return texture;
  }

  function drawPhotos(mvp, time, pose) {
    if (!photoItems.length || !photo) return;
    const yaw = pose[1], pitch = pose[2];
    const cy = Math.cos(yaw), sy = Math.sin(yaw);
    const cp = Math.cos(pitch), sp = Math.sin(pitch);
    photoRight[0] = -sy; photoRight[1] = cy; photoRight[2] = 0;
    photoUp[0] = -sp * cy; photoUp[1] = -sp * sy; photoUp[2] = cp;

    gl.useProgram(photo.p);
    gl.uniformMatrix4fv(photo.u.u_mvp, false, mvp);
    gl.uniform1f(photo.u.u_time, time);
    gl.uniform1f(photo.u.u_scene_scale, radianceScale);
    gl.uniform3fv(photo.u.u_right, photoRight);
    gl.uniform3fv(photo.u.u_up, photoUp);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    gl.bindVertexArray(photoVao);
    const spin = time * 0.065;
    // 没有深度缓冲，就自己按投影 w 从远到近排一遍，近的盖住远的
    const queue = photoItems.map((item) => {
      const theta = item.angle + spin;
      const radius = coneRadius(item.z) * 0.94 + 0.42;
      const x = Math.cos(theta) * radius, y = Math.sin(theta) * radius, z = item.z;
      const w = mvp[3] * x + mvp[7] * y + mvp[11] * z + mvp[15];
      return { item, x, y, z, w };
    }).sort((a, b) => b.w - a.w);
    for (const entry of queue) {
      const item = entry.item;
      const alpha = clamp((time - item.born) / 0.9, 0, 1);
      item.alpha = alpha * alpha * (3 - 2 * alpha);
      gl.uniform3f(photo.u.u_center, entry.x, entry.y, entry.z);
      gl.uniform2f(photo.u.u_half, item.halfW, item.halfH);
      gl.uniform1f(photo.u.u_phase, item.phase);
      gl.uniform1f(photo.u.u_alpha, Math.max(item.alpha, 0.001));
      bindTexture(item.texture, 2);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    }
    gl.blendFunc(gl.ONE, gl.ONE);
    gl.activeTexture(gl.TEXTURE0);
  }

  window.__treePhoto = {
    add(image) {
      if (photoItems.length >= 4) {
        const oldest = photoItems.shift();
        gl.deleteTexture(oldest.texture);
      }
      const width = image.naturalWidth || image.width || 1;
      const height = image.naturalHeight || image.height || 1;
      const ratio = width / Math.max(1, height);
      const cap = 0.86;
      const halfW = ratio >= 1 ? cap : cap * ratio;
      const halfH = ratio >= 1 ? cap / ratio : cap;
      photoItems.push({
        texture: photoTexture(image), halfW, halfH,
        z: 0, angle: 0, phase: 0, born: photoClock, alpha: 0,
      });
      relayoutPhotos();
      schedule();
      return photoItems.length;
    },
    count() { return photoItems.length; },
    clear() {
      for (const item of photoItems) gl.deleteTexture(item.texture);
      photoItems.length = 0;
      schedule();
    },
  };

  function render(pose, weights, time, intro, wave) {""",
    ),
    # 6) 主循环里插入照片绘制（粒子/光带之后，泛光提取之前）
    (
        """    gl.disable(gl.BLEND);
    drawTo(a);""",
        """    photoClock = time;
    drawPhotos(mvp, time, pose);
    gl.disable(gl.BLEND);
    drawTo(a);""",
    ),
]


def apply_photo(src):
    for i, (old, new) in enumerate(PHOTO_RUNTIME):
        if old not in src:
            raise SystemExit("照片补丁 #%d 锚点未找到：%r" % (i, old[:70]))
        src = src.replace(old, new, 1)
    return src


# =====================================================================
# 背景音乐重写
# 原版是 Jingle Bells 副歌（136 BPM 儿歌，lead 为 triangle+sine，pad 每
# 0.44 秒只发一个单音，全程无混响），与星空玫瑰金的画面气质冲突。
# 这里换成 54 BPM 的氛围曲：8 小节和声进行、锯齿波叠加经低通做 pad、
# 稀疏钟琴点缀、程序生成卷积混响制造空间，不使用任何儿歌旋律。
# =====================================================================
MUSIC_START = '    let ctx = null, master = null, playing = false, timer = null;'

MUSIC_END = ('      if (!document.hidden) { loopStart = ctx.currentTime + 0.12; '
             'idx = 0; pump(); }\n    });\n  })();')

MUSIC_JS = '''    /* ---------- 背景音乐：Jingle Bells 真实录音 ---------- */
    // 音源来自 B 站 BV1VG411676U（AAC-LC 196 kbps / 44.1 kHz / 立体声 / 142.4 s）。
    // 原曲首尾各有淡入淡出，直接 loop 会周期性掉一次音量，所以先裁到实测稳态
    // 区间 [0.38s, 139.76s]，再在接缝处做 20 ms 等功率交叉淡化，交给
    // AudioBufferSourceNode 原生 loop 完成采样级无缝循环。
    const SRC = "bgm.m4a";
    const TRIM = [0.38, 139.76];
    const XFADE = 0.02;
    const VOL = 0.5;

    let ctx = null, master = null, playing = false;
    let buf = null, node = null, fetching = null, busy = false;

    function setUI(on) {
      btn.classList.toggle("on", on);
      btn.classList.toggle("off", !on);
      btn.setAttribute("aria-pressed", String(on));
    }

    function fadeMaster(v, sec) {
      const now = ctx.currentTime;
      master.gain.cancelScheduledValues(now);
      master.gain.setValueAtTime(master.gain.value, now);
      master.gain.linearRampToValueAtTime(v, now + sec);
    }

    // 裁掉首尾留白，把末尾 XFADE 段等功率叠回开头，得到首尾连续的循环体
    function buildLoop(src) {
      const sr = src.sampleRate, nch = src.numberOfChannels;
      const s0 = Math.floor(TRIM[0] * sr);
      const s1 = Math.min(src.length, Math.floor(TRIM[1] * sr));
      const xf = Math.floor(XFADE * sr);
      const len = s1 - s0 - xf;
      const out = ctx.createBuffer(nch, len, sr);
      for (let c = 0; c < nch; c++) {
        const s = src.getChannelData(c), o = out.getChannelData(c);
        for (let i = 0; i < len; i++) o[i] = s[s0 + i];
        for (let i = 0; i < xf; i++) {
          const a = (i / xf) * Math.PI / 2;
          o[i] = s[s0 + i] * Math.sin(a) + s[s1 - xf + i] * Math.cos(a);
        }
      }
      return out;
    }

    function ensureCtx() {
      if (ctx) return ctx;
      ctx = new AC();
      master = ctx.createGain();
      master.gain.value = 0;
      master.connect(ctx.destination);
      // 调试钩子：控制台可用它挂 AnalyserNode 检查电平
      window.__bgm = {
        get ctx() { return ctx; },
        get master() { return master; },
        get buffer() { return buf; },
        get playing() { return playing; },
        get node() { return node; },
      };
      return ctx;
    }

    function load() {
      if (buf) return Promise.resolve(buf);
      if (fetching) return fetching;
      fetching = fetch(SRC, { credentials: "same-origin" })
        .then((r) => {
          if (!r.ok) throw new Error(SRC + " HTTP " + r.status);
          return r.arrayBuffer();
        })
        .then((ab) => ctx.decodeAudioData(ab))
        .then((d) => (buf = buildLoop(d)))
        .catch((err) => {
          fetching = null;
          console.warn("[bgm] 载入失败:", err && err.message);
          throw err;
        });
      return fetching;
    }

    function start(sec) {
      if (!buf || playing) return false;
      if (ctx.state === "suspended") ctx.resume();
      node = ctx.createBufferSource();
      node.buffer = buf;
      node.loop = true;
      node.connect(master);
      node.start(0);
      playing = true;
      fadeMaster(VOL, sec === undefined ? 2.4 : sec);
      setUI(true);
      return true;
    }

    function stop(sec) {
      if (!playing) return;
      playing = false;
      const wait = sec === undefined ? 0.7 : sec;
      fadeMaster(0, wait);
      const dead = node;
      node = null;
      if (dead) setTimeout(() => { try { dead.stop(); } catch (e) {} }, wait * 1000 + 120);
      setUI(false);
    }

    // 默认关闭：页面打开时不发起任何音频请求，那 3.4 MB 只在用户第一次点
    // 音乐按钮时才取。首次点击要等 fetch + decode，按钮进入 loading 态
    // （均衡器先亮起来），免得点击看起来没反应。
    btn.addEventListener("click", () => {
      ensureCtx();
      if (playing) { stop(); return; }
      if (busy) return;
      if (buf) { start(0.9); return; }
      busy = true;
      btn.classList.add("loading");
      load()
        .then(() => start(0.9))
        .catch(() => {})
        .then(() => { busy = false; btn.classList.remove("loading"); });
    });

    // 切到后台就挂起，回来接着放，不会因为时间轴空转而跳段
    document.addEventListener("visibilitychange", () => {
      if (!ctx || !playing) return;
      if (document.hidden) ctx.suspend();
      else ctx.resume();
    });
  })();'''


def apply_music(src):
    """整块替换背景音乐引擎，从变量声明一直到 IIFE 结尾。"""
    start = src.find(MUSIC_START)
    if start < 0:
        raise SystemExit("音乐补丁：找不到 MELODY 起始锚点")
    end = src.find(MUSIC_END, start)
    if end < 0:
        raise SystemExit("音乐补丁：找不到 IIFE 结束锚点")
    end += len(MUSIC_END)
    return src[:start] + MUSIC_JS + src[end:]



def main():
    if not os.path.exists(ORIG):
        print("缺少重建源 %s，请从仓库恢复" % os.path.basename(ORIG), file=sys.stderr)
        return 1
    if not os.path.exists(os.path.join(HERE, "bgm.m4a")):
        print("缺少 bgm.m4a，背景音乐无法载入", file=sys.stderr)
        return 1
    src = io.open(ORIG, encoding="utf-8").read()

    if 'id="wish-layer"' in src:
        print("重建源已包含注入内容，请检查 %s" % os.path.basename(ORIG), file=sys.stderr)
        return 1

    # 1) 样式
    if "  </style>" not in src:
        print("找不到 </style>", file=sys.stderr)
        return 1
    src = src.replace("  </style>", CSS + "  </style>", 1)

    # 2) CTA 按钮（插在 status 之前，随 controls 面板一起显示）
    anchor = '<p class="status" id="status"></p>'
    if anchor not in src:
        print("找不到 status 节点", file=sys.stderr)
        return 1
    src = src.replace(anchor, CTA + anchor, 1)

    # 3) 卡片层 + 面板 + 提示条（插在 </main> 之后）
    if "</main>" not in src:
        print("找不到 </main>", file=sys.stderr)
        return 1
    i = src.index("</main>") + len("</main>")
    src = src[:i] + "\n" + PANEL + src[i:]

    # 4) 脚本（插在 </body> 之前）
    if "</body>" not in src:
        print("找不到 </body>", file=sys.stderr)
        return 1
    j = src.index("</body>")
    src = src[:j] + JS + src[j:]

    # 5) 特效：待机微动 / 点击冲击波 / 深度雾
    src = apply_fx(src)

    # 6) 树顶心形灯 + 照片上树
    src = apply_crown(src)
    src = apply_photo(src)

    # 7) 背景音乐重写
    src = apply_music(src)

    # 8) 放开 CSP。原文是 default-src 'none'，页面被禁止发起任何网络请求，
    #    bgm.m4a 会被直接拦掉。这里只为同源媒体和 fetch 开口子，其余保持原样。
    csp_old = 'img-src data:">'
    csp_new = 'img-src data:; connect-src \'self\'; media-src \'self\'">'
    if src.count(csp_old) != 1:
        print("CSP 锚点异常：命中 %d 次" % src.count(csp_old), file=sys.stderr)
        return 1
    src = src.replace(csp_old, csp_new, 1)

    io.open(TARGET, "w", encoding="utf-8", newline="").write(src)
    print("已生成 index.html，大小 %.2f MB" % (len(src.encode("utf-8")) / 1048576.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
