// Front-end behaviour for the shortener. Plain JS, no build step. The server is
// the real validator; the checks here just give quick feedback.

const form = document.getElementById("shorten-form");
const urlInput = document.getElementById("url");
const customInput = document.getElementById("custom");
const customRow = document.getElementById("custom-row");
const toggleCustom = document.getElementById("toggle-custom");
const submitButton = document.getElementById("submit");
const statusBox = document.getElementById("status");
const result = document.getElementById("result");
const shortLink = document.getElementById("short-link");
const resultOriginal = document.getElementById("result-original");
const resultClicks = document.getElementById("result-clicks");
const copyButton = document.getElementById("copy");
const aliasPrefix = document.getElementById("alias-prefix");

// Show the real host in the alias preview, e.g. "localhost:8000/".
aliasPrefix.textContent = `${window.location.host}/`;

toggleCustom.addEventListener("click", () => {
  const open = customRow.hasAttribute("hidden");
  if (open) {
    customRow.removeAttribute("hidden");
    toggleCustom.setAttribute("aria-expanded", "true");
    customInput.focus();
  } else {
    customRow.setAttribute("hidden", "");
    toggleCustom.setAttribute("aria-expanded", "false");
    customInput.value = "";
  }
});

function showError(message) {
  result.setAttribute("hidden", "");
  statusBox.textContent = message;
  statusBox.classList.add("error");
}

function clearStatus() {
  statusBox.textContent = "";
  statusBox.classList.remove("error");
}

function pluralizeClicks(count) {
  return `${count} ${count === 1 ? "click" : "clicks"}`;
}

function showResult(data) {
  clearStatus();
  shortLink.textContent = data.short_url;
  shortLink.href = data.short_url;
  resultOriginal.textContent = data.original_url;
  resultOriginal.title = data.original_url;
  resultClicks.textContent = pluralizeClicks(data.click_count);
  result.removeAttribute("hidden");
  resetCopyButton();
}

function resetCopyButton() {
  copyButton.textContent = "Copy";
  copyButton.classList.remove("copied");
}

async function copyToClipboard(text) {
  // navigator.clipboard needs a secure context. Fall back for plain http.
  if (navigator.clipboard && window.isSecureContext) {
    await navigator.clipboard.writeText(text);
    return;
  }
  const temp = document.createElement("textarea");
  temp.value = text;
  temp.style.position = "fixed";
  temp.style.opacity = "0";
  document.body.appendChild(temp);
  temp.select();
  document.execCommand("copy");
  document.body.removeChild(temp);
}

copyButton.addEventListener("click", async () => {
  try {
    await copyToClipboard(shortLink.textContent);
    copyButton.textContent = "Copied";
    copyButton.classList.add("copied");
    setTimeout(resetCopyButton, 1600);
  } catch {
    showError("Could not copy automatically. You can select and copy the link.");
  }
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearStatus();

  const url = urlInput.value.trim();
  if (!url) {
    showError("Paste a URL to shorten first.");
    urlInput.focus();
    return;
  }

  const payload = { url };
  const custom = customInput.value.trim();
  if (custom) {
    payload.custom_code = custom;
  }

  submitButton.disabled = true;
  submitButton.textContent = "Shortening...";

  try {
    const response = await fetch("/shorten", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await response.json();

    if (response.ok) {
      showResult(data);
    } else {
      showError(data.detail || "Something went wrong. Please try again.");
    }
  } catch {
    showError("Could not reach the server. Check your connection and retry.");
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = "Shorten";
  }
});
