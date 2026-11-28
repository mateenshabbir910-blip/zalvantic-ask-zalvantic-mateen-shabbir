/* Ask Zalvantic transport layer: fetch + SSE parsing only.
 *
 * This module intentionally contains no rendering. Event names and payload
 * handling mirror the existing Week 7 widget exactly, so the API contract is
 * unchanged: start, status, token, sources, done, error.
 */
(function () {
  "use strict";

  if (window.AskZalvanticTransport) {
    return;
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

  function create(apiUrl) {
    var base = String(apiUrl || "").replace(/\/+$/, "");

    async function ask(question, handlers, signal) {
      var response = await fetch(base + "/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Accept": "text/event-stream"
        },
        body: JSON.stringify({ question: question }),
        signal: signal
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
        if (eventName === "start") {
          if (handlers.onStart) {
            handlers.onStart(data || {});
          }
          return;
        }

        if (eventName === "status") {
          if (handlers.onStatus) {
            handlers.onStatus(data || {});
          }
          return;
        }

        if (eventName === "token") {
          if (handlers.onToken) {
            handlers.onToken(data && typeof data.text === "string" ? data.text : "");
          }
          return;
        }

        if (eventName === "sources") {
          if (handlers.onSources) {
            handlers.onSources(data && Array.isArray(data.sources) ? data.sources : []);
          }
          return;
        }

        if (eventName === "done") {
          if (handlers.onDone) {
            handlers.onDone(data || {});
          }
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
    }

    return { ask: ask };
  }

  window.AskZalvanticTransport = { create: create };
})();
