(function () {
  var badge = document.getElementById("notif-badge");
  var toasts = document.getElementById("notif-toasts");
  if (!badge || !toasts) { return; }

  var count = parseInt(badge.dataset.count || "0", 10);
  var delay = 1000;

  function render() {
    badge.textContent = String(count);
    badge.classList.toggle("d-none", count <= 0);
  }

  function showToast(n) {
    var el = document.createElement("div");
    el.className = "toast";
    el.setAttribute("role", "alert");
    var header = document.createElement("div");
    header.className = "toast-header";
    var strong = document.createElement("strong");
    strong.className = "me-auto";
    strong.textContent = n.title || "Notification";
    var close = document.createElement("button");
    close.type = "button";
    close.className = "btn-close";
    close.setAttribute("data-bs-dismiss", "toast");
    close.setAttribute("aria-label", "Close");
    header.appendChild(strong);
    header.appendChild(close);
    var body = document.createElement("div");
    body.className = "toast-body";
    body.textContent = n.body || "";
    el.appendChild(header);
    el.appendChild(body);
    toasts.appendChild(el);
    el.addEventListener("hidden.bs.toast", function () { el.remove(); });
    new bootstrap.Toast(el, { delay: 8000 }).show();
  }

  function connect() {
    var scheme = window.location.protocol === "https:" ? "wss://" : "ws://";
    var socket = new WebSocket(scheme + window.location.host + "/ws/notifications/");
    socket.onopen = function () { delay = 1000; };
    socket.onmessage = function (event) {
      var data;
      try { data = JSON.parse(event.data); } catch (e) { return; }
      if (data.type === "notification" && data.notification) {
        count += 1;
        render();
        showToast(data.notification);
      }
    };
    socket.onclose = function () {
      setTimeout(connect, delay);
      delay = Math.min(delay * 2, 30000);
    };
  }

  render();
  connect();
})();
