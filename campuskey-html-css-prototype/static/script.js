/* ============================================================================
   CampusKey — OPTIONAL progressive-enhancement script (script.js)
   ----------------------------------------------------------------------------
   Loaded with <script src="script.js" defer></script>. The pages work
   perfectly WITHOUT this file; nothing here is required for layout,
   navigation, labels, placeholders, or the example message areas.

   What it adds (non-essential, no security value):
   * A "Show / Hide" toggle button on every password field, created in JS
     and inserted next to the input. It only flips the input's `type`
     between "password" and "text". No data is read, sent, or stored.

   SECURITY NOTE
   JavaScript cannot secure authentication. It cannot verify passwords,
   create accounts, store users, manage sessions, or protect a page. Real
   security must be enforced on a server. This prototype remains a visual
   demo only. See README.md.

   BEGINNER NOTES
   * `defer` runs this after the HTML is parsed, so elements already exist.
   * We build the toggle button in JS (progressive enhancement): if JS is
     off or fails, no stray button appears and the field still works.
   * `type="button"` prevents accidentally submitting the form.
   ========================================================================== */

(function () {
  "use strict";

  // Add a show/hide toggle to one password input.
  function addPasswordToggle(input) {
    if (input.dataset.toggleAdded === "true") return; // don't add twice

    // Wrap the input so we can position the button inside it.
    var wrapper = document.createElement("div");
    wrapper.className = "password-wrap";
    input.parentNode.insertBefore(wrapper, input);
    wrapper.appendChild(input);

    var button = document.createElement("button");
    button.type = "button"; // never submits the form
    button.className = "password-toggle";
    button.setAttribute("aria-pressed", "false");
    button.setAttribute("aria-label", "Show password");
    button.textContent = "Show";

    button.addEventListener("click", function () {
      var showing = input.type === "text";
      input.type = showing ? "password" : "text";
      button.setAttribute("aria-pressed", String(!showing));
      button.setAttribute("aria-label", showing ? "Show password" : "Hide password");
      button.textContent = showing ? "Show" : "Hide";
      input.focus(); // keep keyboard users where they were
    });

    wrapper.appendChild(button);
    input.dataset.toggleAdded = "true";
  }

  // Apply to every password field on the page.
  var fields = document.querySelectorAll('input[type="password"]');
  for (var i = 0; i < fields.length; i++) {
    addPasswordToggle(fields[i]);
  }
})();
