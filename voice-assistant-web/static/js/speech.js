/**
 * Speech wrapper using the browser's Web Speech API.
 * Handles: speech recognition (input) and speech synthesis (output).
 */
const Speech = (() => {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;

  let recognition = null;
  let listening = false;
  let onResultCb = null;
  let onEndCb = null;
  let onErrorCb = null;

  function supported() {
    return !!SR;
  }

  function init(callbacks = {}) {
    if (!supported()) return false;
    onResultCb = callbacks.onResult || (() => {});
    onEndCb = callbacks.onEnd || (() => {});
    onErrorCb = callbacks.onError || (() => {});

    recognition = new SR();
    recognition.lang = "en-US";
    recognition.interimResults = false;
    recognition.continuous = false;
    recognition.maxAlternatives = 1;

    recognition.onresult = (e) => {
      const text = e.results[0][0].transcript;
      onResultCb(text);
    };
    recognition.onerror = (e) => {
      onErrorCb(e.error || "unknown");
    };
    recognition.onend = () => {
      listening = false;
      onEndCb();
    };
    return true;
  }

  function start() {
    if (!recognition) return false;
    if (listening) return true;
    try {
      recognition.start();
      listening = true;
      return true;
    } catch (e) {
      console.warn("Recognition start failed:", e);
      return false;
    }
  }

  function stop() {
    if (recognition && listening) recognition.stop();
  }

  function speak(text) {
    if (!("speechSynthesis" in window) || !text) return;
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = "en-US";
    u.rate = 1.0;
    u.pitch = 1.0;
    // prefer a female voice if available
    const voices = window.speechSynthesis.getVoices();
    const female = voices.find(v => /female|zira|samantha|google us english/i.test(v.name));
    if (female) u.voice = female;
    window.speechSynthesis.speak(u);
  }

  return { supported, init, start, stop, speak };
})();