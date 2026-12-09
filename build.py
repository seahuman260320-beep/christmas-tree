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
"""

CTA = """      <button id="wishToggle" type="button" class="wish-cta">挂一句祝福</button>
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


# =====================================================================
# 背景音乐重写
# 原版是 Jingle Bells 副歌（136 BPM 儿歌，lead 为 triangle+sine，pad 每
# 0.44 秒只发一个单音，全程无混响），与星空玫瑰金的画面气质冲突。
# 这里换成 54 BPM 的氛围曲：8 小节和声进行、锯齿波叠加经低通做 pad、
# 稀疏钟琴点缀、程序生成卷积混响制造空间，不使用任何儿歌旋律。
# =====================================================================
MUSIC_START = '    // Jingle Bells 副歌，单位 = 八分音符'
MUSIC_END = ('      if (!document.hidden) { loopStart = ctx.currentTime + 0.12; '
             'idx = 0; pump(); }\n    });\n  })();')

MUSIC_JS = '''    /* ---------- 氛围背景音乐 ---------- */
    // 54 BPM，4/4，8 小节循环。进行：I - vi - IV - V - I - iii - IV - V
    // 刻意不写主旋律：只有和声铺底 + 低音 + 稀疏钟琴，避免儿歌感
    const BPM = 54, BEAT = 60 / BPM, BAR = BEAT * 4;
    const CHORDS = [
      { pad: ["C4", "E4", "G4", "B4"], bass: "C2", bell: ["G5", "E5", "C6"] },
      { pad: ["A3", "C4", "E4", "G4"], bass: "A1", bell: ["E5", "C6", "A5"] },
      { pad: ["F3", "A3", "C4", "E4"], bass: "F1", bell: ["A5", "F5", "C6"] },
      { pad: ["G3", "B3", "D4", "F4"], bass: "G1", bell: ["D5", "B5", "G5"] },
      { pad: ["C4", "E4", "G4", "B4"], bass: "C2", bell: ["C6", "G5", "E6"] },
      { pad: ["E3", "G3", "B3", "D4"], bass: "E2", bell: ["B5", "G5", "D6"] },
      { pad: ["F3", "A3", "C4", "E4"], bass: "F1", bell: ["A5", "C6", "F5"] },
      { pad: ["G3", "B3", "D4", "F4"], bass: "G1", bell: ["D5", "G5", "B5"] },
    ];
    const BELL_AT = [0.5, 2.15, 3.4];   // 钟琴落在小节内的拍位，刻意不均匀

    // 原文件的 FREQ 表只覆盖 2~6 八度，低音需要 A1/F1/G1，这里自己解析音名
    const STEP = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
    function hz(name) {
      const m = /^([A-G])([#b]?)(-?\\d)$/.exec(name);
      if (!m) return 0;
      const acc = m[2] === "#" ? 1 : m[2] === "b" ? -1 : 0;
      const note = (parseInt(m[3], 10) + 1) * 12 + STEP[m[1]] + acc;
      return 440 * Math.pow(2, (note - 69) / 12);
    }

    let dry = null, wet = null;

    function buildTimeline() {
      const list = [];
      CHORDS.forEach((c, i) => {
        const t = i * BAR;
        // pad 时长溢出到下一小节，让和声自然叠化而不是硬切
        list.push({ t: t, kind: "pad", notes: c.pad, dur: BAR * 1.25, g: 0.16 });
        list.push({ t: t, kind: "bass", notes: [c.bass], dur: BAR * 0.9, g: 0.45 });
        c.bell.forEach((n, k) => {
          list.push({
            t: t + BELL_AT[k] * BEAT, kind: "bell", notes: [n],
            dur: 3.2 - k * 0.45, g: k === 0 ? 0.14 : 0.1,
          });
        });
      });
      list.sort((x, y) => x.t - y.t);
      return { list, len: CHORDS.length * BAR };
    }

    // 每个和弦音用两只锯齿波微失谐叠加，经低通得到暗色弦乐质感
    function padVoice(e, when) {
      const g = ctx.createGain();
      g.gain.setValueAtTime(0.0001, when);
      g.gain.exponentialRampToValueAtTime(e.g, when + Math.min(1.8, e.dur * 0.35));
      g.gain.exponentialRampToValueAtTime(e.g * 0.72, when + e.dur * 0.62);
      g.gain.exponentialRampToValueAtTime(0.0001, when + e.dur);
      g.connect(dry); g.connect(wet);

      const lp = ctx.createBiquadFilter();
      lp.type = "lowpass"; lp.Q.value = 0.7;
      lp.frequency.setValueAtTime(760, when);
      lp.frequency.linearRampToValueAtTime(1650, when + e.dur * 0.45);
      lp.frequency.linearRampToValueAtTime(820, when + e.dur);
      lp.connect(g);

      const per = 1 / (e.notes.length * 2);
      e.notes.forEach((name, i) => {
        [-6, 6].forEach((dt) => {
          const o = ctx.createOscillator();
          o.type = "sawtooth";
          o.frequency.value = hz(name);
          o.detune.value = dt + i * 1.2;
          const og = ctx.createGain();
          og.gain.value = per;
          o.connect(og); og.connect(lp);
          o.start(when); o.stop(when + e.dur + 0.1);
        });
      });
    }

    // 低音：基频 + 弱八度，保证小音箱也听得到；不进混响，避免浑浊
    function bassVoice(e, when) {
      const g = ctx.createGain();
      g.gain.setValueAtTime(0.0001, when);
      g.gain.exponentialRampToValueAtTime(e.g, when + 0.35);
      g.gain.exponentialRampToValueAtTime(0.0001, when + e.dur);
      g.connect(dry);

      [[1, 1], [2, 0.3]].forEach((pair) => {
        const o = ctx.createOscillator();
        o.type = pair[0] === 1 ? "sine" : "triangle";
        o.frequency.value = hz(e.notes[0]) * pair[0];
        const og = ctx.createGain();
        og.gain.value = pair[1];
        o.connect(og); og.connect(g);
        o.start(when); o.stop(when + e.dur + 0.05);
      });
    }

    // 钟琴：1 : 2.76 : 5.4 三个泛音，高次泛音衰减更快，接近钢片琴音色
    function bellVoice(e, when) {
      const g = ctx.createGain();
      g.gain.setValueAtTime(0, when);
      g.gain.linearRampToValueAtTime(e.g, when + 0.003);
      g.gain.exponentialRampToValueAtTime(0.0001, when + e.dur);
      g.connect(dry); g.connect(wet);

      [[1, 1], [2.76, 0.38], [5.4, 0.14]].forEach((pair, i) => {
        const o = ctx.createOscillator();
        o.type = "sine";
        o.frequency.value = hz(e.notes[0]) * pair[0];
        const og = ctx.createGain();
        og.gain.setValueAtTime(0, when);
        og.gain.linearRampToValueAtTime(pair[1], when + 0.003);
        og.gain.exponentialRampToValueAtTime(0.0001, when + e.dur * (1 - i * 0.26));
        o.connect(og); og.connect(g);
        o.start(when); o.stop(when + e.dur + 0.05);
      });
    }

    function voice(e, when) {
      if (e.kind === "pad") padVoice(e, when);
      else if (e.kind === "bass") bassVoice(e, when);
      else bellVoice(e, when);
    }

    // 程序生成脉冲响应：噪声乘指数衰减包络，免去任何音频文件
    function makeIR(seconds, decay) {
      const rate = ctx.sampleRate;
      const len = Math.max(1, Math.floor(rate * seconds));
      const buf = ctx.createBuffer(2, len, rate);
      for (let ch = 0; ch < 2; ch++) {
        const d = buf.getChannelData(ch);
        for (let i = 0; i < len; i++) {
          const x = i / len;
          d[i] = (Math.random() * 2 - 1) * Math.pow(1 - x, decay);
        }
      }
      return buf;
    }

    function pump() {
      if (!playing || !ev.length) return;
      const now = ctx.currentTime;
      if (loopStart + loopLen < now) { loopStart = now + 0.08; idx = 0; }
      while (loopStart + ev[idx].t < now + 0.25) {
        // 单个音符出错不能拖垮整条调度链
        try { voice(ev[idx], loopStart + ev[idx].t); } catch (err) {}
        idx++;
        if (idx >= ev.length) { idx = 0; loopStart += loopLen; }
      }
      timer = setTimeout(pump, 80);
    }

    function setUI(on) {
      btn.classList.toggle("on", on);
      btn.classList.toggle("off", !on);
      btn.setAttribute("aria-pressed", String(on));
    }

    btn.addEventListener("click", () => {
      if (!ctx) {
        ctx = new AC();
        master = ctx.createGain();
        master.gain.value = 0;

        dry = ctx.createGain(); dry.gain.value = 0.72;
        wet = ctx.createGain(); wet.gain.value = 0.55;

        const conv = ctx.createConvolver();
        conv.buffer = makeIR(3.6, 2.4);

        // 混响通道单独压高频，否则尾音发刺
        const wetLP = ctx.createBiquadFilter();
        wetLP.type = "lowpass"; wetLP.frequency.value = 4200; wetLP.Q.value = 0.5;

        const tone = ctx.createBiquadFilter();
        tone.type = "lowpass"; tone.frequency.value = 9500; tone.Q.value = 0.5;

        dry.connect(master);
        wet.connect(wetLP); wetLP.connect(conv); conv.connect(master);
        master.connect(tone); tone.connect(ctx.destination);

        const tl = buildTimeline(); ev = tl.list; loopLen = tl.len;

        // 调试钩子：控制台可用它挂 AnalyserNode 检查电平
        window.__bgm = { get ctx() { return ctx; }, get master() { return master; } };
      }
      if (ctx.state === "suspended") ctx.resume();
      playing = !playing;
      const now = ctx.currentTime;
      master.gain.cancelScheduledValues(now);
      master.gain.setValueAtTime(master.gain.value, now);
      if (playing) {
        master.gain.linearRampToValueAtTime(0.95, now + 1.2);
        loopStart = now + 0.12; idx = 0;
        pump();
      } else {
        master.gain.linearRampToValueAtTime(0, now + 0.5);
        clearTimeout(timer);
      }
      setUI(playing);
    });

    document.addEventListener("visibilitychange", () => {
      if (!ctx || !playing) return;
      clearTimeout(timer);
      if (!document.hidden) { loopStart = ctx.currentTime + 0.12; idx = 0; pump(); }
    });
  })();'''


def apply_music(src):
    """整块替换背景音乐，从 MELODY 定义一直到 IIFE 结尾。"""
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

    # 6) 背景音乐重写
    src = apply_music(src)

    io.open(TARGET, "w", encoding="utf-8", newline="").write(src)
    print("已生成 index.html，大小 %.2f MB" % (len(src.encode("utf-8")) / 1048576.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
