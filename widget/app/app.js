/* Ask Zalvantic full-page application. */
(function () {
  "use strict";

  var SVG_NS = "http://www.w3.org/2000/svg";

  var ICON_PATHS = {
    send: ["m22 2-7 20-4-9-9-4Z", "M22 2 11 13"],
    stop: ["M7 7h10v10H7z"],
    plus: ["M5 12h14", "M12 5v14"],
    menu: ["M4 6h16", "M4 12h16", "M4 18h16"],
    close: ["M18 6 6 18", "m6 6 12 12"],
    copy: [
      "M8 8h12v12H8z",
      "M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"
    ],
    check: ["M20 6 9 17l-5-5"],
    chevron: ["m6 9 6 6 6-6"],
    retry: ["M21 12a9 9 0 1 1-2.64-6.36", "M21 3v6h-6"],
    thumbsUp: [
      "M7 10v11H4a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2h3Z",
      "M7 10l4-8a2 2 0 0 1 2 2v4h5a2 2 0 0 1 2 2.3l-1.2 7A2 2 0 0 1 16.8 21H7"
    ],
    thumbsDown: [
      "M17 14V3h3a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2h-3Z",
      "M17 14l-4 8a2 2 0 0 1-2-2v-4H6a2 2 0 0 1-2-2.3l1.2-7A2 2 0 0 1 7.2 3H17"
    ],
    alert: [
      "M12 9v4",
      "M12 17h.01",
      "M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"
    ],
    info: [
      "M12 16v-4",
      "M12 8h.01",
      "M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20Z"
    ],
    layers: [
      "m12 3 8.5 4.7L12 12.4 3.5 7.7 12 3Z",
      "m3.5 12 8.5 4.7 8.5-4.7",
      "m3.5 16.3 8.5 4.7 8.5-4.7"
    ],
    sparkles: [
      "M12 3.5 13.8 9l5.5 1.8-5.5 1.8L12 18l-1.8-5.4L4.7 10.8 10.2 9 12 3.5Z",
      "M18.5 15.5 19.3 18l2.5.8-2.5.8-.8 2.5-.8-2.5-2.5-.8 2.5-.8.8-2.5Z"
    ],
    code: [
      "m9 18-6-6 6-6",
      "m15 6 6 6-6 6"
    ],
    terminal: [
      "m4 17 6-6-6-6",
      "M12 19h8"
    ],
    arrowRight: [
      "M5 12h14",
      "m13 6 6 6-6 6"
    ]
  };

  var SUGGESTIONS = [
    {
      icon: "layers",
      text: "What services does Zalvantic offer?"
    },
    {
      icon: "sparkles",
      text: "How does Zalvantic use AI and automation?"
    },
    {
      icon: "code",
      text: "What capabilities are available under Build & Engineering?"
    },
    {
      icon: "terminal",
      text: "Tell me about Zalvantic's Python Backend services."
    }
  ];

  var MAX_QUESTION_CHARS = 2000;
  var MAX_TEXTAREA_HEIGHT = 200;
  var FOLLOW_THRESHOLD = 80;

  var STATUS_LABELS = {
    policy_refusal: "Policy refusal",
    prompt_injection_refusal: "Request blocked",
    insufficient_evidence: "No matching information",
    generation_error: "Generation error"
  };

  function createIcon(name, className) {
    var svg = document.createElementNS(SVG_NS, "svg");
    var paths = ICON_PATHS[name] || [];

    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("aria-hidden", "true");
    svg.setAttribute("focusable", "false");
    svg.setAttribute("class", "icon" + (className ? " " + className : ""));

    paths.forEach(function (pathData) {
      var path = document.createElementNS(SVG_NS, "path");
      path.setAttribute("d", pathData);
      svg.appendChild(path);
    });

    return svg;
  }

  var logoSeq = 0;

  function createLogoMark(className) {
    var svg = document.createElementNS(SVG_NS, "svg");
    var gradientId = "assistant-logo-gradient-" + (++logoSeq);

    svg.setAttribute("viewBox", "0 0 40 40");
    svg.setAttribute("aria-hidden", "true");
    svg.setAttribute("focusable", "false");
    svg.setAttribute("class", "logo-mark" + (className ? " " + className : ""));

    var defs = document.createElementNS(SVG_NS, "defs");
    var gradient = document.createElementNS(SVG_NS, "linearGradient");
    gradient.setAttribute("id", gradientId);
    gradient.setAttribute("x1", "4");
    gradient.setAttribute("y1", "2");
    gradient.setAttribute("x2", "37");
    gradient.setAttribute("y2", "39");
    gradient.setAttribute("gradientUnits", "userSpaceOnUse");

    [
      ["0", "#2563eb"],
      ["0.55", "#4f46e5"],
      ["1", "#7c3aed"]
    ].forEach(function (stop) {
      var node = document.createElementNS(SVG_NS, "stop");
      node.setAttribute("offset", stop[0]);
      node.setAttribute("stop-color", stop[1]);
      gradient.appendChild(node);
    });

    defs.appendChild(gradient);

    var plate = document.createElementNS(SVG_NS, "rect");
    plate.setAttribute("x", "0.5");
    plate.setAttribute("y", "0.5");
    plate.setAttribute("width", "39");
    plate.setAttribute("height", "39");
    plate.setAttribute("rx", "11.5");
    plate.setAttribute("fill", "url(#" + gradientId + ")");

    var sheen = document.createElementNS(SVG_NS, "rect");
    sheen.setAttribute("x", "0.5");
    sheen.setAttribute("y", "0.5");
    sheen.setAttribute("width", "39");
    sheen.setAttribute("height", "39");
    sheen.setAttribute("rx", "11.5");
    sheen.setAttribute("fill", "none");
    sheen.setAttribute("stroke", "rgba(255,255,255,0.22)");

    var glyph = document.createElementNS(SVG_NS, "path");
    glyph.setAttribute("d", "M11.5 12.5h17L12.5 27.5h16");
    glyph.setAttribute("fill", "none");
    glyph.setAttribute("stroke", "#ffffff");
    glyph.setAttribute("stroke-width", "3");
    glyph.setAttribute("stroke-linecap", "square");

    svg.appendChild(defs);
    svg.appendChild(plate);
    svg.appendChild(sheen);
    svg.appendChild(glyph);
    return svg;
  }

  var appShell = document.getElementById("app-shell");
  var sidebar = document.getElementById("sidebar");
  var drawerScrim = document.getElementById("drawer-scrim");
  var openSidebarButton = document.getElementById("open-sidebar");
  var newConversationButton = document.getElementById("new-conversation");
  var mobileNewButton = document.getElementById("mobile-new-conversation");
  var welcome = document.getElementById("welcome");
  var conversation = document.getElementById("conversation");
  var messages = document.getElementById("messages");
  var suggestionGrid = document.getElementById("suggestion-grid");
  var chatScroll = document.getElementById("chat-scroll");
  var composerForm = document.getElementById("composer-form");
  var composerInput = document.getElementById("composer-input");
  var sendButton = document.getElementById("send-button");
  var jumpLatest = document.getElementById("jump-latest");
  var liveRegion = document.getElementById("live-region");
  var desktopQuery = window.matchMedia("(min-width: 1024px)");

  var script = document.currentScript;
  var scriptData = script ? script.dataset : {};
  var transport = window.AskZalvanticTransport.create(
    scriptData.apiUrl || window.location.origin
  );
  var markdown = window.AskZalvanticMarkdown;

  var drawerOpen = false;
  var drawerTrigger = null;
  var isStreaming = false;
  var lastQuestion = "";
  var shouldFollow = true;
  var activeAssistant = null;
  var paintScheduled = false;
  var messageSeq = 0;
  var activeController = null;

  function announce(message) {
    if (!liveRegion) {
      return;
    }

    liveRegion.textContent = "";
    window.setTimeout(function () {
      liveRegion.textContent = message;
    }, 30);
  }

  function focusableElements(container) {
    if (!container) {
      return [];
    }

    return Array.prototype.slice.call(
      container.querySelectorAll(
        "a[href], button:not([disabled]), textarea:not([disabled]), " +
        "input:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex='-1'])"
      )
    ).filter(function (element) {
      return element.offsetParent !== null;
    });
  }

  function handleDrawerKeydown(event) {
    if (!drawerOpen) {
      return;
    }

    if (event.key === "Escape") {
      event.preventDefault();
      closeDrawer(true);
      return;
    }

    if (event.key !== "Tab") {
      return;
    }

    var focusable = focusableElements(sidebar);

    if (!focusable.length) {
      event.preventDefault();
      return;
    }

    var first = focusable[0];
    var last = focusable[focusable.length - 1];
    var active = document.activeElement;

    if (event.shiftKey && (active === first || !sidebar.contains(active))) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && (active === last || !sidebar.contains(active))) {
      event.preventDefault();
      first.focus();
    }
  }

  function openDrawer(trigger) {
    if (!sidebar || !appShell || desktopQuery.matches) {
      return;
    }

    drawerTrigger = trigger || document.activeElement;
    drawerOpen = true;
    appShell.classList.add("drawer-open");

    if (drawerScrim) {
      drawerScrim.hidden = false;
    }

    if (openSidebarButton) {
      openSidebarButton.setAttribute("aria-expanded", "true");
    }

    document.addEventListener("keydown", handleDrawerKeydown, true);

    window.setTimeout(function () {
      var focusable = focusableElements(sidebar);

      if (focusable.length) {
        focusable[0].focus();
      }
    }, 0);
  }

  function closeDrawer(restoreFocus) {
    if (!drawerOpen) {
      return;
    }

    drawerOpen = false;

    if (appShell) {
      appShell.classList.remove("drawer-open");
    }

    if (drawerScrim) {
      drawerScrim.hidden = true;
    }

    if (openSidebarButton) {
      openSidebarButton.setAttribute("aria-expanded", "false");
    }

    document.removeEventListener("keydown", handleDrawerKeydown, true);

    if (restoreFocus && drawerTrigger && document.contains(drawerTrigger)) {
      drawerTrigger.focus();
    }
  }

  function updateComposerState() {
    if (!composerInput || !sendButton) {
      return;
    }

    if (isStreaming) {
      sendButton.disabled = false;
      sendButton.setAttribute("aria-label", "Stop generating");
      return;
    }

    sendButton.disabled = !composerInput.value.trim();
    sendButton.setAttribute("aria-label", "Send question");
  }

  function setStreaming(value) {
    isStreaming = value;

    if (sendButton) {
      sendButton.replaceChildren(createIcon(value ? "stop" : "send"));
      sendButton.classList.toggle("is-stop", value);
    }

    if (messages) {
      messages.setAttribute("aria-busy", value ? "true" : "false");
    }

    updateComposerState();
  }

  function resizeComposer() {
    if (!composerInput) {
      return;
    }

    composerInput.style.height = "auto";
    composerInput.style.height =
      Math.min(composerInput.scrollHeight, MAX_TEXTAREA_HEIGHT) + "px";
    composerInput.style.overflowY =
      composerInput.scrollHeight > MAX_TEXTAREA_HEIGHT ? "auto" : "hidden";
  }

  function distanceFromBottom() {
    if (!chatScroll) {
      return 0;
    }

    return (
      chatScroll.scrollHeight - chatScroll.scrollTop - chatScroll.clientHeight
    );
  }

  function showJump() {
    if (jumpLatest) {
      jumpLatest.hidden = false;
    }
  }

  function hideJump() {
    if (jumpLatest) {
      jumpLatest.hidden = true;
    }
  }

  function scrollToLatest() {
    if (chatScroll) {
      chatScroll.scrollTop = chatScroll.scrollHeight;
    }
    hideJump();
  }

  function handleScroll() {
    if (!chatScroll) {
      return;
    }

    if (distanceFromBottom() <= FOLLOW_THRESHOLD) {
      shouldFollow = true;
      hideJump();
    } else {
      shouldFollow = false;
      showJump();
    }
  }

  function resetConversation() {
    if (activeController) {
      activeController.abort();
      activeController = null;
    }

    setStreaming(false);

    if (messages) {
      messages.replaceChildren();
    }

    if (welcome) {
      welcome.hidden = false;
    }

    if (conversation) {
      conversation.hidden = true;
    }

    if (composerInput) {
      composerInput.value = "";
      composerInput.style.height = "";
      updateComposerState();
    }

    lastQuestion = "";
    activeAssistant = null;
    shouldFollow = true;
    hideJump();
    closeDrawer(false);
    announce("New conversation started.");

    if (composerInput) {
      composerInput.focus();
    }
  }

  function showConversation() {
    if (welcome) {
      welcome.hidden = true;
    }

    if (conversation) {
      conversation.hidden = false;
    }
  }

  function appendUserMessage(text) {
    var row = document.createElement("div");
    row.className = "message message-user";
    var bubble = document.createElement("div");
    bubble.className = "user-bubble";
    bubble.textContent = text;
    row.appendChild(bubble);
    messages.appendChild(row);
    scrollToLatest();
  }

  function createAssistantMessage() {
    var row = document.createElement("div");
    row.className = "message message-assistant";
    row.dataset.messageId = String(++messageSeq);

    var mark = document.createElement("span");
    mark.className = "assistant-mark";
    mark.setAttribute("aria-hidden", "true");
    mark.appendChild(createLogoMark("assistant-logo"));

    var body = document.createElement("div");
    body.className = "assistant-body";

    var status = document.createElement("p");
    status.className = "assistant-status";
    status.textContent = "Searching knowledge base…";

    var content = document.createElement("div");
    content.className = "assistant-content";
    content.hidden = true;

    body.appendChild(status);
    body.appendChild(content);
    row.appendChild(mark);
    row.appendChild(body);
    messages.appendChild(row);
    scrollToLatest();

    return {
      row: row,
      body: body,
      status: status,
      content: content,
      id: row.dataset.messageId,
      text: "",
      sources: [],
      streaming: true
    };
  }

  function applySourceMeta(container, sources) {
    if (!container || !Array.isArray(sources) || !sources.length) {
      return;
    }

    var byRef = {};

    sources.forEach(function (source) {
      if (source && source.ref != null) {
        byRef[String(source.ref)] = source;
      }
    });

    Array.prototype.forEach.call(
      container.querySelectorAll(".citation-chip[data-ref]"),
      function (chip) {
        var ref = chip.getAttribute("data-ref");
        var source = byRef[ref];

        if (source && source.heading) {
          chip.title = source.heading;
          chip.setAttribute("data-title", source.heading);
          chip.setAttribute("aria-label", "Source " + ref + ": " + source.heading);
        }
      }
    );
  }

  function setCardExpanded(card, expanded) {
    if (!card) {
      return;
    }

    var header = card.querySelector(".source-card-header");
    var panel = card.querySelector(".source-panel");

    if (header) {
      header.setAttribute("aria-expanded", expanded ? "true" : "false");
    }

    if (panel) {
      panel.hidden = !expanded;
    }

    card.classList.toggle("is-expanded", expanded);
  }

  function addMetaRow(list, label, value) {
    if (value == null || value === "") {
      return;
    }

    var row = document.createElement("div");
    row.className = "source-meta-row";

    var dt = document.createElement("dt");
    dt.textContent = label;

    var dd = document.createElement("dd");
    dd.textContent = String(value);

    row.appendChild(dt);
    row.appendChild(dd);
    list.appendChild(row);
  }

  function buildSourceCard(assistant, source) {
    var ref = source && source.ref != null ? String(source.ref) : "";
    var heading = source && source.heading ? String(source.heading) : "";
    var documentName = source && source.source ? String(source.source) : "";
    var title = heading || documentName || "Source";

    var item = document.createElement("li");
    item.className = "source-card";
    item.setAttribute("data-ref", ref);

    var header = document.createElement("button");
    header.type = "button";
    header.className = "source-card-header";
    header.setAttribute("aria-expanded", "false");
    header.id = "source-header-" + assistant.id + "-" + ref;

    var number = document.createElement("span");
    number.className = "source-number";
    number.textContent = ref;

    var titleEl = document.createElement("span");
    titleEl.className = "source-card-title";
    titleEl.textContent = title;

    var chevron = createIcon("chevron", "icon-sm source-chevron");

    header.appendChild(number);
    header.appendChild(titleEl);
    header.appendChild(chevron);

    var panel = document.createElement("div");
    panel.className = "source-panel";
    panel.id = "source-panel-" + assistant.id + "-" + ref;
    panel.hidden = true;
    header.setAttribute("aria-controls", panel.id);

    var meta = document.createElement("dl");
    meta.className = "source-meta";

    if (heading) {
      addMetaRow(meta, "Section", heading);
    }

    if (documentName) {
      addMetaRow(meta, "Document", documentName);
    }

    panel.appendChild(meta);

    header.addEventListener("click", function () {
      setCardExpanded(item, header.getAttribute("aria-expanded") !== "true");
    });

    item.appendChild(header);
    item.appendChild(panel);
    return item;
  }

  function renderSources(assistant) {
    if (!assistant || !Array.isArray(assistant.sources) || !assistant.sources.length) {
      return;
    }

    var block = assistant.body.querySelector(".sources-block");

    if (!block) {
      block = document.createElement("div");
      block.className = "sources-block";

      var title = document.createElement("p");
      title.className = "sources-title";
      title.textContent = "Sources";

      var list = document.createElement("ul");
      list.className = "source-list";

      block.appendChild(title);
      block.appendChild(list);
      assistant.body.appendChild(block);
    }

    var listEl = block.querySelector(".source-list");
    listEl.replaceChildren();

    assistant.sources.forEach(function (source) {
      if (!source || source.ref == null) {
        return;
      }

      listEl.appendChild(buildSourceCard(assistant, source));
    });
  }

  function findSourceCard(chip) {
    var row = chip.closest(".message-assistant");

    if (!row) {
      return null;
    }

    var ref = chip.getAttribute("data-ref");
    var cards = row.querySelectorAll(".source-card");

    for (var i = 0; i < cards.length; i += 1) {
      if (cards[i].getAttribute("data-ref") === ref) {
        return cards[i];
      }
    }

    return null;
  }

  function handleMessagesClick(event) {
    var chip = event.target.closest ? event.target.closest(".citation-chip") : null;

    if (!chip) {
      return;
    }

    var card = findSourceCard(chip);

    if (!card) {
      return;
    }

    setCardExpanded(card, true);
    card.scrollIntoView({ block: "nearest", behavior: "smooth" });
    card.classList.add("is-highlighted");

    var header = card.querySelector(".source-card-header");

    if (header) {
      header.focus({ preventScroll: true });
    }

    window.setTimeout(function () {
      card.classList.remove("is-highlighted");
    }, 1600);
  }

  function buildActionButton(iconName, label, ariaLabel) {
    var button = document.createElement("button");
    button.type = "button";
    button.className = "action-button";
    button.appendChild(createIcon(iconName, "icon-sm"));

    var span = document.createElement("span");
    span.textContent = label;
    button.appendChild(span);

    if (ariaLabel) {
      button.setAttribute("aria-label", ariaLabel);
    }

    return button;
  }

  function setActionLabel(button, iconName, label) {
    button.replaceChildren(createIcon(iconName, "icon-sm"));

    var span = document.createElement("span");
    span.textContent = label;
    button.appendChild(span);
  }

  function addNotice(assistant, kind, message, withRetry) {
    var notice = document.createElement("div");
    notice.className = "answer-notice answer-notice-" + kind;
    notice.setAttribute("role", kind === "danger" ? "alert" : "status");

    var icon = createIcon(kind === "danger" ? "alert" : "info", "icon-sm");
    icon.classList.add("notice-icon");

    var text = document.createElement("span");
    text.className = "notice-text";
    text.textContent = message;

    notice.appendChild(icon);
    notice.appendChild(text);

    if (withRetry && assistant.question) {
      var retry = document.createElement("button");
      retry.type = "button";
      retry.className = "notice-retry";
      retry.appendChild(createIcon("retry", "icon-sm"));

      var retryLabel = document.createElement("span");
      retryLabel.textContent = "Retry";
      retry.appendChild(retryLabel);

      retry.addEventListener("click", function () {
        sendQuestion(assistant.question, {
          appendUser: false,
          replaceRow: assistant.row
        });
      });

      notice.appendChild(retry);
    }

    assistant.body.insertBefore(notice, assistant.content);
    return notice;
  }

  function renderActions(assistant) {
    if (assistant.actionsRow) {
      return;
    }

    var row = document.createElement("div");
    row.className = "message-actions";

    var copy = buildActionButton("copy", "Copy", "Copy answer");
    copy.addEventListener("click", function () {
      markdown.copyText(assistant.text, function (ok) {
        if (!ok) {
          announce("Could not copy answer.");
          return;
        }

        setActionLabel(copy, "check", "Copied");
        copy.classList.add("is-success");
        copy.setAttribute("aria-label", "Copied");
        announce("Answer copied.");

        window.setTimeout(function () {
          setActionLabel(copy, "copy", "Copy");
          copy.classList.remove("is-success");
          copy.setAttribute("aria-label", "Copy answer");
        }, 1500);
      });
    });

    row.appendChild(copy);

    var up = buildActionButton("thumbsUp", "Helpful", "Mark answer as helpful");
    up.setAttribute("aria-pressed", "false");

    var down = buildActionButton("thumbsDown", "Not helpful", "Mark answer as not helpful");
    down.setAttribute("aria-pressed", "false");

    function setFeedback(value) {
      assistant.feedback = assistant.feedback === value ? null : value;
      up.setAttribute("aria-pressed", assistant.feedback === "up" ? "true" : "false");
      down.setAttribute("aria-pressed", assistant.feedback === "down" ? "true" : "false");
      up.classList.toggle("is-active", assistant.feedback === "up");
      down.classList.toggle("is-active", assistant.feedback === "down");

      if (assistant.feedback) {
        announce(
          assistant.feedback === "up"
            ? "Marked as helpful."
            : "Marked as not helpful."
        );
      }
    }

    up.addEventListener("click", function () {
      setFeedback("up");
    });

    down.addEventListener("click", function () {
      setFeedback("down");
    });

    row.appendChild(up);
    row.appendChild(down);

    if (assistant.question) {
      var regenerate = buildActionButton("retry", "Regenerate", "Regenerate answer");
      regenerate.addEventListener("click", function () {
        sendQuestion(assistant.question, {
          appendUser: false,
          replaceRow: assistant.row
        });
      });
      row.appendChild(regenerate);
    }

    assistant.body.appendChild(row);
    assistant.actionsRow = row;
  }

  function finalizeComplete(assistant, status) {
    assistant.streaming = false;
    paint(assistant);
    renderSources(assistant);

    if (status && status !== "answered") {
      assistant.content.classList.add("is-warning");
      addNotice(assistant, "warning", STATUS_LABELS[status] || status, false);
    }

    renderActions(assistant);
    announce(status && status !== "answered" ? "No matching answer found." : "Answer complete.");
  }

  function finalizeInterrupted(assistant) {
    assistant.streaming = false;
    assistant.status.hidden = true;
    paint(assistant);
    addNotice(assistant, "warning", "Response interrupted.", true);
    announce("Response interrupted.");
  }

  function finalizeError(assistant, message) {
    assistant.streaming = false;
    assistant.status.hidden = true;
    assistant.content.hidden = true;
    addNotice(assistant, "danger", message, true);
    announce("Answer failed.");
  }

  function paint(assistant) {
    if (!assistant) {
      return;
    }

    var fragment = markdown.render(assistant.text, { onAnnounce: announce });
    assistant.content.replaceChildren(fragment);

    if (assistant.streaming) {
      var caret = document.createElement("span");
      caret.className = "stream-caret";
      caret.setAttribute("aria-hidden", "true");
      assistant.content.appendChild(caret);
    }

    applySourceMeta(assistant.content, assistant.sources);

    if (shouldFollow) {
      scrollToLatest();
    }
  }

  function schedulePaint(assistant) {
    activeAssistant = assistant;

    if (paintScheduled) {
      return;
    }

    paintScheduled = true;
    window.requestAnimationFrame(function () {
      paintScheduled = false;
      paint(activeAssistant);
    });
  }

  function renderSuggestions() {
    if (!suggestionGrid) {
      return;
    }

    suggestionGrid.replaceChildren();

    SUGGESTIONS.forEach(function (suggestion) {
      var card = document.createElement("button");
      card.type = "button";
      card.className = "suggestion-card";

      var iconWrap = document.createElement("span");
      iconWrap.className = "suggestion-icon";
      iconWrap.appendChild(createIcon(suggestion.icon, "icon-sm"));

      var text = document.createElement("span");
      text.className = "suggestion-text";
      text.textContent = suggestion.text;

      var arrow = document.createElement("span");
      arrow.className = "suggestion-arrow";
      arrow.appendChild(createIcon("arrowRight", "icon-sm"));

      card.appendChild(iconWrap);
      card.appendChild(text);
      card.appendChild(arrow);

      card.addEventListener("click", function () {
        sendQuestion(suggestion.text);
      });
      suggestionGrid.appendChild(card);
    });
  }

  async function sendQuestion(rawQuestion, options) {
    options = options || {};
    var question = String(rawQuestion || "").trim();

    if (!question || isStreaming) {
      return;
    }

    if (question.length > MAX_QUESTION_CHARS) {
      announce("That question is too long.");
      return;
    }

    lastQuestion = question;
    shouldFollow = true;
    showConversation();

    if (options.appendUser !== false) {
      appendUserMessage(question);
    }

    if (options.replaceRow && options.replaceRow.parentNode) {
      options.replaceRow.remove();
    }

    if (composerInput) {
      composerInput.value = "";
      resizeComposer();
    }

    setStreaming(true);

    var controller = new AbortController();
    activeController = controller;

    var assistant = createAssistantMessage();
    assistant.question = question;
    var gotToken = false;
    var gotDone = false;
    var status = null;

    try {
      await transport.ask(
        question,
        {
          onStatus: function (data) {
            if (data && data.stage === "streaming" && !gotToken) {
              assistant.status.textContent = "Writing answer…";
            }
          },
          onToken: function (text) {
            if (!gotToken) {
              gotToken = true;
              assistant.status.hidden = true;
              assistant.content.hidden = false;
            }

            assistant.text += text;
            schedulePaint(assistant);
          },
          onSources: function (sources) {
            assistant.sources = sources;
            renderSources(assistant);
            applySourceMeta(assistant.content, assistant.sources);
          },
          onDone: function (data) {
            gotDone = true;
            status = data && data.answer_status ? data.answer_status : null;
          }
        },
        controller.signal
      );

      if (!gotToken) {
        throw new Error(
          gotDone
            ? "The assistant returned an empty answer."
            : "The connection ended before an answer was received."
        );
      }

      if (!gotDone) {
        finalizeInterrupted(assistant);
      } else {
        finalizeComplete(assistant, status);
      }
    } catch (error) {
      if (error && error.name === "AbortError") {
        finalizeInterrupted(assistant);
      } else if (gotToken) {
        finalizeInterrupted(assistant);
      } else {
        finalizeError(
          assistant,
          error && error.message
            ? error.message
            : "The assistant is unavailable right now."
        );
      }
    } finally {
      if (activeController === controller) {
        activeController = null;
      }

      setStreaming(false);

      if (shouldFollow) {
        scrollToLatest();
      }

      if (composerInput) {
        composerInput.focus();
      }
    }
  }

  if (openSidebarButton) {
    openSidebarButton.addEventListener("click", function () {
      openDrawer(openSidebarButton);
    });
  }

  if (drawerScrim) {
    drawerScrim.addEventListener("click", function () {
      closeDrawer(true);
    });
  }

  if (newConversationButton) {
    newConversationButton.addEventListener("click", resetConversation);
  }

  if (mobileNewButton) {
    mobileNewButton.addEventListener("click", resetConversation);
  }

  if (jumpLatest) {
    jumpLatest.addEventListener("click", function () {
      shouldFollow = true;
      scrollToLatest();
    });
  }

  if (chatScroll) {
    chatScroll.addEventListener("scroll", handleScroll, { passive: true });
  }

  if (messages) {
    messages.addEventListener("click", handleMessagesClick);
  }

  if (composerInput) {
    composerInput.addEventListener("input", function () {
      resizeComposer();
      updateComposerState();
    });

    composerInput.addEventListener("keydown", function (event) {
      if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();

        if (!isStreaming) {
          sendQuestion(composerInput.value);
        }
      }
    });
  }

  if (composerForm) {
    composerForm.addEventListener("submit", function (event) {
      event.preventDefault();

      if (!isStreaming) {
        sendQuestion(composerInput.value);
      }
    });
  }

  if (sendButton) {
    sendButton.addEventListener("click", function () {
      if (isStreaming) {
        if (activeController) {
          activeController.abort();
        }
        return;
      }

      sendQuestion(composerInput.value);
    });
  }

  if (typeof desktopQuery.addEventListener === "function") {
    desktopQuery.addEventListener("change", function (event) {
      if (event.matches) {
        closeDrawer(false);
      }
    });
  }

  renderSuggestions();
  resizeComposer();
  updateComposerState();

  window.AskZalvanticApp = {
    createIcon: createIcon,
    resetConversation: resetConversation,
    announce: announce
  };
})();
