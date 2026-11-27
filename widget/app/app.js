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
    ]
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

  var appShell = document.getElementById("app-shell");
  var sidebar = document.getElementById("sidebar");
  var drawerScrim = document.getElementById("drawer-scrim");
  var openSidebarButton = document.getElementById("open-sidebar");
  var newConversationButton = document.getElementById("new-conversation");
  var mobileNewButton = document.getElementById("mobile-new-conversation");
  var welcome = document.getElementById("welcome");
  var conversation = document.getElementById("conversation");
  var messages = document.getElementById("messages");
  var chatScroll = document.getElementById("chat-scroll");
  var composerInput = document.getElementById("composer-input");
  var sendButton = document.getElementById("send-button");
  var liveRegion = document.getElementById("live-region");
  var desktopQuery = window.matchMedia("(min-width: 1024px)");

  var drawerOpen = false;
  var drawerTrigger = null;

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

    sendButton.disabled = !composerInput.value.trim();
  }

  function resetConversation() {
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

    closeDrawer(false);
    announce("New conversation started.");

    if (composerInput) {
      composerInput.focus();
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

  if (composerInput) {
    composerInput.addEventListener("input", updateComposerState);
  }

  if (typeof desktopQuery.addEventListener === "function") {
    desktopQuery.addEventListener("change", function (event) {
      if (event.matches) {
        closeDrawer(false);
      }
    });
  }

  updateComposerState();

  window.AskZalvanticApp = {
    createIcon: createIcon,
    resetConversation: resetConversation,
    announce: announce
  };
})();
