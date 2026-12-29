// Local cue timing and microphone capture. No permission requests until start().
(() => {
  'use strict';
  let active = null;
  const guardMs = 250;
  const ignore = () => {};
  function safe(fn) {
    try { fn(); } catch (_) { /* Continue releasing the remaining resources. */ }
  }
  function closeTracks(stream) {
    for (const track of stream.getTracks()) safe(() => track.stop());
  }
  function release(s) {
    if (active === s) active = null;
    s.abortStart?.(false);
    clearInterval(s.timer);
    window.removeEventListener('pagehide', s.hide);
    if (s.node?.port) {
      s.node.port.onmessage = null;
      safe(() => s.node.port.close());
    }
    if (s.node) {
      s.node.onaudioprocess = null;
      s.node.onprocessorerror = null;
    }
    for (const n of [s.source, s.node, s.silent]) if (n) safe(() => n.disconnect());
    if (s.stream) {
      for (const t of s.stream.getTracks()) t.onended = null;
      closeTracks(s.stream);
    }
    if (s.moduleURL) URL.revokeObjectURL(s.moduleURL);
    if (s.ctx) {
      s.ctx.onstatechange = null;
      safe(() => s.ctx.close().catch(ignore));
    }
    s.chunks.length = 0;
  }
  function fail(s, message) {
    if (active !== s) return;
    release(s);
    s.onError(message);
  }
  function micError(e) {
    switch (e?.name) {
      case 'NotAllowedError':
      case 'SecurityError':
        return '没有获得麦克风权限。请检查浏览器和系统的麦克风权限，或使用纯计时模式。';
      case 'NotFoundError':
      case 'DevicesNotFoundError':
        return '没有找到麦克风。请连接设备，或使用纯计时模式。';
      case 'NotReadableError':
      case 'AbortError':
        return '麦克风暂时无法使用。请检查连接和设备占用情况后重试。';
      default:
        return '无法启动本地录音。请在新版浏览器中打开此文件，或使用纯计时模式。';
    }
  }

  // Explicit mono input, silent output. Each render block is transferred locally.
  const workletSource = `
    class ReadStudioInput extends AudioWorkletProcessor {
      process(inputs) {
        const input = inputs[0] && inputs[0][0];
        if (input && input.length) {
          const copy = input.slice();
          this.port.postMessage(copy, [copy.buffer]);
        }
        return true;
      }
    }
    registerProcessor('read-studio-input', ReadStudioInput);
  `;
  function collect(s, input) {
    if (active !== s || !s.started) return;
    // Keep the encoded samples in small blocks, not an ever-growing float array.
    try {
      let i = 0;
      while (i < input.length) {
        const offset = s.samples % 16384;
        if (!offset) s.chunks.push(new DataView(new ArrayBuffer(32768)));
        const block = s.chunks[s.chunks.length - 1];
        const count = Math.min(16384 - offset, input.length - i);
        for (let j = 0; j < count; j++) {
          const v = Math.max(-1, Math.min(1, input[i++]));
          block.setInt16((offset + j) * 2, Math.round(v < 0 ? v * 32768 : v * 32767), true);
        }
        s.samples += count;
      }
    } catch (_) {
      fail(s, '录音缓存不足。请关闭多余的页面，分段录制。');
    }
  }
  async function microphone(s) {
    const Context = window.AudioContext || window.webkitAudioContext;
    if (!Context || !navigator.mediaDevices?.getUserMedia) throw new Error();
    // Start both operations in the click handler, before the first await.
    const ctx = s.ctx = new Context();
    const permission = navigator.mediaDevices.getUserMedia({
      video: false, audio: { channelCount: { ideal: 1 } }
    }).then(stream => {
      // A permission dialog can outlive the take which opened it.
      if (active !== s) return closeTracks(stream);
      s.stream = stream;
      for (const t of stream.getAudioTracks()) {
        t.onended = () => fail(s, '麦克风已断开，请检查设备后重新录制。');
      }
    });
    await Promise.all([permission, ctx.resume()]);
    if (active !== s) return;
    s.rate = ctx.sampleRate;
    s.source = ctx.createMediaStreamSource(s.stream);
    if (ctx.audioWorklet && window.AudioWorkletNode) {
      try {
        s.moduleURL = URL.createObjectURL(new Blob([workletSource], {type: 'text/javascript'}));
        await ctx.audioWorklet.addModule(s.moduleURL);
        if (active !== s) return;
        s.node = new AudioWorkletNode(ctx, 'read-studio-input', {
          numberOfInputs: 1, numberOfOutputs: 1, outputChannelCount: [1],
          channelCount: 1, channelCountMode: 'explicit', channelInterpretation: 'speakers'
        });
        s.node.port.onmessage = e => collect(s, e.data);
        s.node.onprocessorerror = () => fail(s, '声音采集中断，请重新录制。');
      } catch (_) {
        // Some browsers allow the microphone on file:// but block Blob worklets.
        if (active !== s) return;
      } finally {
        if (s.moduleURL) URL.revokeObjectURL(s.moduleURL);
        s.moduleURL = null;
      }
    }
    if (!s.node) {
      s.node = ctx.createScriptProcessor(1024, 1, 1);
      s.node.onaudioprocess = e => collect(s, e.inputBuffer.getChannelData(0));
    }
    s.silent = ctx.createGain();
    s.silent.gain.value = 0;
    s.source.connect(s.node);
    s.node.connect(s.silent);
    s.silent.connect(ctx.destination);
    ctx.onstatechange = () => {
      if (s.started && ctx.state !== 'running')
        fail(s, '浏览器暂停了录音。请保持页面在前台，重新录制。');
    };
    if (ctx.state !== 'running' || !s.stream.getAudioTracks().some(t => t.readyState !== 'ended'))
      throw new Error();
  }

  function makeWav(s) {
    const bytes = s.samples * 2;
    if (bytes > 0xffffffff - 36) throw new RangeError();
    const header = new DataView(new ArrayBuffer(44));
    const tag = (at, str) => {
      for (let i = 0; i < str.length; i++) header.setUint8(at + i, str.charCodeAt(i));
    };
    tag(0, 'RIFF');
    header.setUint32(4, bytes + 36, true);
    tag(8, 'WAVEfmt ');
    header.setUint32(16, 16, true);
    header.setUint16(20, 1, true);
    header.setUint16(22, 1, true);
    header.setUint32(24, s.rate, true);
    header.setUint32(28, s.rate * 2, true);
    header.setUint16(32, 2, true);
    header.setUint16(34, 16, true);
    tag(36, 'data');
    header.setUint32(40, bytes, true);
    const parts = s.chunks.map((b, i) =>
      new Uint8Array(b.buffer, 0, Math.min(b.byteLength, bytes - i * b.byteLength)));
    return new Blob([header, ...parts], {type: 'audio/wav'});
  }
  function stamp(ms) {
    const two = n => String(Math.floor(n)).padStart(2, '0');
    return two(ms / 3600000) + ':' + two(ms / 60000 % 60) + ':' +
      two(ms / 1000 % 60) + ',' + String(ms % 1000).padStart(3, '0');
  }
  function cue(s, ms) {
    s.srt += (s.index + 1) + '\r\n' + stamp(s.last) + ' --> ' + stamp(ms) +
      '\r\n' + s.lines[s.index] + '\r\n\r\n';
    s.last = ms;
  }
  function elapsed(s) { return Math.max(0, Math.round(performance.now() - s.zero)); }
  function finish(s, ms) {
    const end = Math.max(s.last + 1, ms);
    cue(s, end);
    let wav = null;
    if (s.withMic) {
      if (!s.samples) return fail(s, '还没有采集到声音，请检查输入设备并重新录制。');
      try { wav = makeWav(s); }
      catch (_) { return fail(s, '录音太长或可用内存不足，请分段录制。'); }
    }
    release(s);
    s.onStop({wav, srt: s.srt, count: s.index + 1, duration: end / 1000});
  }
  function stop() {
    const s = active;
    if (!s) return;
    if (!s.started) return release(s);
    finish(s, elapsed(s));
  }
  function next() {
    const s = active;
    if (!s?.started) return;
    const ms = elapsed(s);
    if (ms - s.last < guardMs) return;
    if (s.index + 1 === s.lines.length) return finish(s, ms);
    cue(s, ms);
    try { s.onAdvance(++s.index); }
    catch (_) { fail(s, '更新提词内容失败，已停止本次录制。'); }
  }
  function cancel() { if (active) release(active); }
  async function start({lines, withMic = false, onTick = ignore, onAdvance = ignore,
                        onStop = ignore, onError = ignore} = {}) {
    if (active) return false;
    if (!Array.isArray(lines) || !lines.length || lines.some(x => typeof x !== 'string' || !x.trim())) {
      onError('请先选择有内容的字幕，再开始录制。');
      return false;
    }
    const s = active = {
      lines: lines.map(x => x.trim().replace(/\r\n?|\n/g, '\n').replace(/\n+/g, '\r\n')),
      withMic, onTick, onAdvance, onStop, onError, index: 0, last: 0, srt: '',
      started: false, chunks: [], samples: 0, hide: () => { if (active === s) cancel(); }
    };
    window.addEventListener('pagehide', s.hide);
    if (withMic) {
      const cancelled = new Promise(resolve => { s.abortStart = resolve; });
      try {
        await Promise.race([microphone(s), cancelled]);
        s.abortStart = null;
        if (active !== s) return false;
      } catch (err) {
        fail(s, micError(err));
        return false;
      }
    }
    s.zero = performance.now();
    s.started = true;
    try {
      s.timer = setInterval(() => {
        if (active !== s) return;
        try { onTick(elapsed(s) / 1000); }
        catch (_) { fail(s, '更新计时失败，已停止本次录制。'); }
      }, 100);
      onAdvance(0);
      if (active === s) onTick(0);
      return active === s;
    } catch (_) {
      fail(s, '启动提词失败，请重新打开页面。');
      return false;
    }
  }
  window.readStudio = {start, next, stop, cancel, running: () => !!active};
})();
