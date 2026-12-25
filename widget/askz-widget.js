/*!
 * Ask Zalvantic embeddable chat widget (Week 7).
 *
 * One file, no framework and no external dependencies. Model-generated text is
 * always rendered with textContent, never HTML parsing, so retrieved or
 * generated content cannot inject markup.
 *
 * Usage:
 *   <script src="http://127.0.0.1:8000/widget/askz-widget.js"
 *           data-api-url="http://127.0.0.1:8000" defer></script>
 */
(function () {
  "use strict";

  if (window.__askzWidgetLoaded) {
    return;
  }

  window.__askzWidgetLoaded = true;

  var script = document.currentScript;

  if (!script) {
    script = document.querySelector("script[src*='askz-widget.js']");
  }

  var scriptData = script ? script.dataset : {};

  function defaultApiUrl() {
    var origin = window.location.origin;

    if (!origin || origin === "null" || origin === "file://") {
      return "http://127.0.0.1:8000";
    }

    return origin;
  }

  var config = {
    apiUrl: (scriptData.apiUrl || defaultApiUrl()).replace(/\/+$/, ""),
    title: scriptData.title || "Ask Zalvantic",
    autoOpen: scriptData.open === "true",
    maxQuestionChars: 2000
  };

  var CSS = [
    ".askz-root{--askz-ink:#0f172a;--askz-muted:#5b6b7f;--askz-line:#d8e1ec;",
    "--askz-brand:#0f766e;--askz-brand-dark:#115e59;--askz-bg:#f7fafc;",
    "--askz-user:#0f766e;--askz-bot:#ffffff;position:fixed;right:20px;",
    "bottom:20px;z-index:2147483000;font-family:-apple-system,BlinkMacSystemFont,",
    "'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:var(--askz-ink)}",
    ".askz-launcher{appearance:none;border:0;border-radius:999px;background:var(--askz-brand);",
    "color:#fff;display:flex;align-items:center;gap:10px;padding:12px 18px;font-size:15px;",
    "font-weight:600;cursor:pointer;box-shadow:0 10px 30px rgba(15,118,110,.35);",
    "transition:transform .15s ease,box-shadow .15s ease}",
    ".askz-launcher:hover{transform:translateY(-1px);box-shadow:0 14px 34px rgba(15,118,110,.4)}",
    ".askz-launcher:focus-visible{outline:3px solid #99f6e4;outline-offset:2px}",
    ".askz-launcher.askz-hidden{display:none}",
    ".askz-launcher-mark{width:24px;height:24px;border-radius:8px;background:#fff;",
    "color:var(--askz-brand);display:grid;place-items:center;font-weight:800;font-size:13px}",
    ".askz-panel{position:absolute;right:0;bottom:70px;width:min(390px,calc(100vw - 32px));",
    "height:min(570px,calc(100vh - 120px));background:var(--askz-bg);border:1px solid var(--askz-line);",
    "border-radius:18px;box-shadow:0 24px 60px rgba(15,23,42,.22);display:none;overflow:hidden;",
    "flex-direction:column}",
    ".askz-panel.askz-open{display:flex}",
    ".askz-header{display:flex;align-items:center;gap:12px;padding:14px 16px;background:var(--askz-brand);",
    "color:#fff}",
    ".askz-header-mark{width:34px;height:34px;border-radius:10px;background:#fff;color:var(--askz-brand);",
    "display:grid;place-items:center;font-weight:800;font-size:15px;flex:0 0 auto}",
    ".askz-header-copy{min-width:0;flex:1}",
    ".askz-title{font-size:15px;font-weight:700;line-height:1.2;margin:0}",
    ".askz-subtitle{font-size:12px;opacity:.85;margin:2px 0 0}",
    ".askz-close{appearance:none;border:0;background:rgba(255,255,255,.14);color:#fff;",
    "width:32px;height:32px;border-radius:8px;font-size:18px;line-height:1;cursor:pointer}",
    ".askz-close:hover{background:rgba(255,255,255,.24)}",
    ".askz-close:focus-visible{outline:2px solid #fff;outline-offset:2px}",
    ".askz-messages{flex:1;overflow-y:auto;padding:16px 14px 8px;display:flex;flex-direction:column;",
    "gap:10px;scroll-behavior:smooth}",
    ".askz-row{display:flex;gap:8px;align-items:flex-end}",
    ".askz-row.askz-user{justify-content:flex-end}",
    ".askz-bubble{max-width:82%;padding:10px 13px;border-radius:14px;font-size:14px;line-height:1.5;",
    "white-space:pre-wrap;word-break:break-word;box-shadow:0 1px 2px rgba(15,23,42,.07)}",
    ".askz-bot .askz-bubble{background:var(--askz-bot);border:1px solid var(--askz-line);",
    "border-bottom-left-radius:5px}",
    ".askz-user .askz-bubble{background:var(--askz-user);color:#fff;border-bottom-right-radius:5px}",
    ".askz-bubble.askz-error{background:#fef2f2;border-color:#fecaca;color:#991b1b}",
    ".askz-meta{font-size:11px;color:var(--askz-muted);margin:6px 0 0;line-height:1.4}",
    ".askz-status{display:inline-block;font-size:11px;font-weight:600;color:#92400e;background:#fef3c7;",
    "border-radius:999px;padding:2px 8px;margin-bottom:6px}",
    ".askz-sources{margin-top:8px;padding-top:7px;border-top:1px dashed var(--askz-line);",
    "font-size:11px;color:var(--askz-muted);line-height:1.45;white-space:normal}",
    ".askz-sources-title{font-weight:700;color:#334155;margin-bottom:2px}",
    ".askz-typing{display:inline-flex;gap:4px;align-items:center;padding:4px 2px}",
    ".askz-dot{width:7px;height:7px;border-radius:50%;background:#94a3b8;animation:askz-bounce 1.2s infinite}",
    ".askz-dot:nth-child(2){animation-delay:.15s}.askz-dot:nth-child(3){animation-delay:.3s}",
    "@keyframes askz-bounce{0%,80%,100%{transform:translateY(0);opacity:.5}",
    "40%{transform:translateY(-5px);opacity:1}}",
    ".askz-suggestions{display:flex;flex-wrap:wrap;gap:6px;padding:0 14px 10px}",
    ".askz-suggestion{appearance:none;border:1px solid var(--askz-line);background:#fff;color:#334155;",
    "border-radius:999px;padding:6px 11px;font-size:12px;cursor:pointer}",
    ".askz-suggestion:hover{border-color:var(--askz-brand);color:var(--askz-brand)}",
    ".askz-suggestion:focus-visible{outline:2px solid var(--askz-brand);outline-offset:2px}",
    ".askz-form{display:flex;gap:8px;align-items:flex-end;padding:10px 12px 12px;border-top:1px solid var(--askz-line);",
    "background:#fff}",
    ".askz-input{flex:1;resize:none;border:1px solid var(--askz-line);border-radius:12px;padding:10px 12px;",
    "font:inherit;font-size:14px;line-height:1.4;max-height:120px;min-height:44px;background:#fff;color:var(--askz-ink)}",
    ".askz-input:focus{outline:2px solid #99f6e4;border-color:var(--askz-brand)}",
    ".askz-send{appearance:none;border:0;border-radius:12px;background:var(--askz-brand);color:#fff;",
    "width:44px;height:44px;display:grid;place-items:center;cursor:pointer;flex:0 0 auto}",
    ".askz-send:hover{background:var(--askz-brand-dark)}",
    ".askz-send:disabled{opacity:.5;cursor:not-allowed}",
    ".askz-send:focus-visible{outline:2px solid #99f6e4;outline-offset:2px}",
    ".askz-send svg{width:19px;height:19px;fill:currentColor}",
    ".askz-footer{font-size:10px;color:var(--askz-muted);text-align:center;padding:0 14px 9px;background:#fff}",
    "@media (max-width:520px){.askz-root{right:12px;bottom:12px}",
    ".askz-panel{position:fixed;inset:0;width:100vw;height:100dvh;border-radius:0;bottom:0}",
    ".askz-panel.askz-open{display:flex}.askz-launcher.askz-hidden{display:none}}",
    "@media (prefers-reduced-motion:reduce){.askz-dot{animation:none}",
    ".askz-messages{scroll-behavior:auto}}"
  ].join("");

  function el(tag, className, text) {
    var node = document.createElement(tag);

    if (className) {
      node.className = className;
    }

    if (text !== undefined && text !== null) {
      node.textContent = String(text);
    }

    return node;
  }

  function injectStyles() {
    if (document.getElementById("askz-widget-styles")) {
      return;
    }

    var style = document.createElement("style");
    style.id = "askz-widget-styles";
    style.textContent = CSS;
    document.head.appendChild(style);
  }

  function parseFrame(raw) {
    var lines = raw.replace(/\r\n/g, "\n").split("\n");
    var eventName = "message";
    var dataLines = [];

    for (var i = 0; i < lines.length; i += 1) {
      var line = lines[i];

      if (!line || line.charAt(0) === ":") {
        continue;
      }

      if (line.indexOf("event:") === 0) {
        eventName = line.slice(6).trim();
      } else if (line.indexOf("data:") === 0) {
        dataLines.push(line.slice(5).replace(/^ /, ""));
      }
    }

    if (!dataLines.length) {
      return null;
    }

    try {
      return { event: eventName, data: JSON.parse(dataLines.join("\n")) };
    } catch (error) {
      return null;
    }
  }

  async function readEventStream(response, onEvent) {
    if (!response.body || !response.body.getReader) {
      throw new Error("Streaming is not supported by this browser.");
    }

    var reader = response.body.getReader();
    var decoder = new TextDecoder("utf-8");
    var buffer = "";

    while (true) {
      var chunk = await reader.read();

      if (chunk.done) {
        break;
      }

      buffer += decoder.decode(chunk.value, { stream: true });

      var boundary = buffer.indexOf("\n\n");

      while (boundary !== -1) {
        var frame = parseFrame(buffer.slice(0, boundary));
        buffer = buffer.slice(boundary + 2);

        if (frame) {
          onEvent(frame.event, frame.data);
        }

        boundary = buffer.indexOf("\n\n");
      }
    }

    buffer += decoder.decode();

    if (buffer.trim()) {
      var lastFrame = parseFrame(buffer);

      if (lastFrame) {
        onEvent(lastFrame.event, lastFrame.data);
      }
    }
  }

  var STATUS_LABELS = {
    policy_refusal: "Policy refusal",
    prompt_injection_refusal: "Request blocked",
    insufficient_evidence: "No matching information",
    generation_error: "Generation error"
  };

  function buildWidget() {
    injectStyles();

    var root = el("div", "askz-root");
    var panel = el("section", "askz-panel");
    panel.setAttribute("role", "dialog");
    panel.setAttribute("aria-label", config.title + " chat");
    panel.setAttribute("aria-modal", "false");

    var header = el("div", "askz-header");
    var mark = el("div", "askz-header-mark", "AZ");
    mark.setAttribute("aria-hidden", "true");
    var copy = el("div", "askz-header-copy");
    var title = el("h2", "askz-title", config.title);
    var subtitle = el("p", "askz-subtitle", "Company information assistant");
    copy.appendChild(title);
    copy.appendChild(subtitle);

    var closeButton = el("button", "askz-close", "\u00d7");
    closeButton.type = "button";
    closeButton.setAttribute("aria-label", "Close chat");
    header.appendChild(mark);
    header.appendChild(copy);
    header.appendChild(closeButton);

    var messages = el("div", "askz-messages");
    messages.setAttribute("role", "log");
    messages.setAttribute("aria-live", "polite");
    messages.setAttribute("aria-relevant", "additions text");

    var suggestions = el("div", "askz-suggestions");

    [
      "What services does Zalvantic offer?",
      "Zalvantic ki khidmatein kya hain?",
      "How does Zalvantic use AI?"
    ].forEach(function (text) {
      var button = el("button", "askz-suggestion", text);
      button.type = "button";
      button.addEventListener("click", function () {
        sendQuestion(text);
      });
      suggestions.appendChild(button);
    });

    var form = el("form", "askz-form");
    var input = el("textarea", "askz-input");
    input.rows = 1;
    input.maxLength = config.maxQuestionChars;
    input.placeholder = "Ask about Zalvantic…";
    input.setAttribute("aria-label", "Your question");
    input.setAttribute("autocomplete", "off");

    var send = el("button", "askz-send");
    send.type = "submit";
    send.setAttribute("aria-label", "Send question");
    send.innerHTML =
      '<svg viewBox="0 0 24 24" aria-hidden="true">' +
      '<path d="M3.4 20.4l17.5-8.4L3.4 3.6l.1 6.5 12.1 1.9-12.1 1.9z"/>' +
      "</svg>";

    form.appendChild(input);
    form.appendChild(send);

    var footer = el(
      "div",
      "askz-footer",
      "Grounded in Zalvantic documents. Pricing, discounts, and deadlines are not provided."
    );

    panel.appendChild(header);
    panel.appendChild(messages);
    panel.appendChild(suggestions);
    panel.appendChild(form);
    panel.appendChild(footer);

    var launcher = el("button", "askz-launcher");
    launcher.type = "button";
    launcher.setAttribute("aria-expanded", "false");
    launcher.setAttribute("aria-controls", "askz-panel");
    panel.id = "askz-panel";
    var launcherMark = el("span", "askz-launcher-mark", "AZ");
    launcherMark.setAttribute("aria-hidden", "true");
    launcher.appendChild(launcherMark);
    launcher.appendChild(el("span", "", "Ask Zalvantic"));

    root.appendChild(panel);
    root.appendChild(launcher);
    document.body.appendChild(root);

    var active = false;
    var hasMessages = false;

    function scrollToLatest() {
      messages.scrollTop = messages.scrollHeight;
    }

    function openPanel() {
      panel.classList.add("askz-open");
      launcher.classList.add("askz-hidden");
      launcher.setAttribute("aria-expanded", "true");

      if (!hasMessages) {
        appendAssistantMessage(
          "Hello! Ask me about Zalvantic's services, capabilities, or approach. " +
          "I answer in English or Roman Urdu and cite the company documents I use."
        );
        hasMessages = true;
      }

      window.setTimeout(function () {
        input.focus();
      }, 40);
    }

    function closePanel() {
      panel.classList.remove("askz-open");
      launcher.classList.remove("askz-hidden");
      launcher.setAttribute("aria-expanded", "false");
      launcher.focus();
    }

    launcher.addEventListener("click", openPanel);
    closeButton.addEventListener("click", closePanel);
    panel.addEventListener("keydown", function (event) {
      if (event.key === "Escape") {
        closePanel();
      }
    });

    function appendUserMessage(text) {
      var row = el("div", "askz-row askz-user");
      row.appendChild(el("div", "askz-bubble", text));
      messages.appendChild(row);
      scrollToLatest();
    }

    function appendAssistantMessage(text) {
      var row = el("div", "askz-row askz-bot");
      var bubble = el("div", "askz-bubble", text);
      row.appendChild(bubble);
      messages.appendChild(row);
      scrollToLatest();
      return { row: row, bubble: bubble };
    }

    function appendTyping() {
      var row = el("div", "askz-row askz-bot");
      var bubble = el("div", "askz-bubble");
      var typing = el("span", "askz-typing");
      typing.appendChild(el("span", "askz-dot"));
      typing.appendChild(el("span", "askz-dot"));
      typing.appendChild(el("span", "askz-dot"));
      var label = el("span", "", "Searching company documents…");
      label.style.marginLeft = "8px";
      label.style.fontSize = "12px";
      label.style.color = "#5b6b7f";
      bubble.appendChild(typing);
      bubble.appendChild(label);
      row.appendChild(bubble);
      messages.appendChild(row);
      scrollToLatest();
      return { row: row, bubble: bubble, label: label };
    }

    function renderSources(bubble, sources) {
      if (!Array.isArray(sources) || !sources.length) {
        return;
      }

      var block = el("div", "askz-sources");
      block.appendChild(el("div", "askz-sources-title", "Sources"));

      sources.forEach(function (source) {
        var ref = source && source.ref ? "[ " + source.ref + " ] " : "";
        var heading = source && source.heading ? source.heading : "Company document";
        var file = source && source.source ? " (" + source.source + ")" : "";
        block.appendChild(el("div", "", ref + heading + file));
      });

      bubble.appendChild(block);
    }

    function setBusy(isBusy) {
      active = isBusy;
      send.disabled = isBusy;
      input.disabled = isBusy;

      if (!isBusy) {
        input.focus();
      }
    }

    function setPanelStatus(text) {
      subtitle.textContent = text;
    }

    async function sendQuestion(rawQuestion) {
      var question = String(rawQuestion || "").trim();

      if (!question || active) {
        return;
      }

      if (question.length > config.maxQuestionChars) {
        appendAssistantMessage(
          "That question is too long. Please use " +
          config.maxQuestionChars +
          " characters or fewer."
        );
        return;
      }

      appendUserMessage(question);
      input.value = "";
      input.style.height = "auto";
      setBusy(true);

      var pending = appendTyping();
      var answerText = "";
      var gotToken = false;
      var gotDone = false;
      var sources = [];
      var statusCode = null;

      function ensureAnswerBubble() {
        if (!gotToken) {
          pending.bubble.textContent = "";
          pending.bubble.classList.remove("askz-error");
          gotToken = true;
        }
      }

      try {
        var response = await fetch(config.apiUrl + "/chat", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Accept": "text/event-stream"
          },
          body: JSON.stringify({ question: question })
        });

        if (!response.ok) {
          var message = "The assistant is unavailable right now.";

          try {
            var payload = await response.json();

            if (payload && payload.detail) {
              message = String(payload.detail);
            }
          } catch (error) {
            /* Keep the generic message. */
          }

          if (response.status === 429) {
            message = "Too many questions. Please wait a minute and try again.";
          }

          throw new Error(message);
        }

        await readEventStream(response, function (eventName, data) {
          if (eventName === "status") {
            if (data && data.stage === "retrieving") {
              pending.label.textContent = "Searching company documents…";
            } else if (data && data.stage === "streaming") {
              pending.label.textContent = "Writing answer…";
            }
            return;
          }

          if (eventName === "token") {
            ensureAnswerBubble();
            answerText += data && typeof data.text === "string" ? data.text : "";
            pending.bubble.textContent = answerText;
            scrollToLatest();
            return;
          }

          if (eventName === "sources") {
            sources = data && data.sources ? data.sources : [];
            return;
          }

          if (eventName === "done") {
            gotDone = true;
            statusCode = data && data.answer_status ? data.answer_status : null;
            return;
          }

          if (eventName === "error") {
            throw new Error(
              data && data.message
                ? String(data.message)
                : "An error occurred while generating an answer."
            );
          }
        });

        if (!gotToken) {
          throw new Error(
            gotDone
              ? "The assistant returned an empty answer."
              : "The connection ended before an answer was received."
          );
        }

        if (!gotDone) {
          answerText += "\n\n[The connection ended before the answer completed.]";
          pending.bubble.textContent = answerText;
        }

        if (statusCode && STATUS_LABELS[statusCode]) {
          var badge = el("span", "askz-status", STATUS_LABELS[statusCode]);
          pending.bubble.insertBefore(badge, pending.bubble.firstChild);
        }

        renderSources(pending.bubble, sources);
      } catch (error) {
        if (!gotToken) {
          pending.bubble.textContent = "";
          pending.bubble.classList.add("askz-error");
          pending.bubble.textContent =
            error && error.message
              ? error.message
              : "The assistant is unavailable right now. Please check that the local API is running.";
        } else {
          answerText += "\n\n[Connection interrupted: " +
            (error && error.message ? error.message : "network error") +
            "]";
          pending.bubble.textContent = answerText;
        }
      } finally {
        setBusy(false);
        setPanelStatus("Company information assistant");
        scrollToLatest();
      }
    }

    input.addEventListener("keydown", function (event) {
      if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        form.requestSubmit();
      }
    });

    input.addEventListener("input", function () {
      input.style.height = "auto";
      input.style.height = Math.min(input.scrollHeight, 120) + "px";
    });

    form.addEventListener("submit", function (event) {
      event.preventDefault();
      sendQuestion(input.value);
    });

    if (config.autoOpen) {
      openPanel();
    }

    return {
      open: openPanel,
      close: closePanel,
      ask: function (question) {
        openPanel();
        sendQuestion(question);
      }
    };
  }

  function init() {
    if (document.body) {
      window.AskZalvantic = buildWidget();
      return;
    }

    document.addEventListener("DOMContentLoaded", function () {
      window.AskZalvantic = buildWidget();
    });
  }

  init();
})();
