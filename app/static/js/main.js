// Client-side interactions for the platform.
document.addEventListener("DOMContentLoaded", () => {
  // Auto-dismiss flash messages after a few seconds.
  document.querySelectorAll(".flash").forEach((el) => {
    setTimeout(() => {
      el.style.transition = "opacity 0.5s ease";
      el.style.opacity = "0";
      setTimeout(() => el.remove(), 500);
    }, 6000);
  });

  // One-click (AJAX) job application from job cards / detail page.
  document.querySelectorAll("[data-quick-apply]").forEach((btn) => {
    btn.addEventListener("click", async (e) => {
      e.preventDefault();
      const jobId = btn.getAttribute("data-quick-apply");
      const token = btn.getAttribute("data-csrf");
      btn.disabled = true;
      const original = btn.textContent;
      btn.textContent = "جارٍ التقديم...";
      try {
        const res = await fetch(`/graduate/apply/${jobId}/quick`, {
          method: "POST",
          headers: { "X-CSRFToken": token || "" },
        });
        const data = await res.json();
        showToast(data.message, data.ok ? "success" : "danger");
        if (data.ok) {
          btn.textContent = "تم التقديم ✓";
          btn.classList.add("btn-outline");
        } else {
          btn.textContent = original;
          btn.disabled = false;
        }
      } catch (err) {
        showToast("حدث خطأ. حاول مرة أخرى.", "danger");
        btn.textContent = original;
        btn.disabled = false;
      }
    });
  });

  // Confirm destructive actions.
  document.querySelectorAll("[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (e) => {
      if (!window.confirm(form.getAttribute("data-confirm"))) {
        e.preventDefault();
      }
    });
  });
});

function showToast(message, type = "info") {
  let container = document.querySelector(".toast-container");
  if (!container) {
    container = document.createElement("div");
    container.className = "toast-container";
    container.style.cssText =
      "position:fixed;top:1rem;left:50%;transform:translateX(-50%);z-index:1000;width:min(420px,90%);";
    document.body.appendChild(container);
  }
  const toast = document.createElement("div");
  toast.className = `flash ${type}`;
  toast.textContent = message;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.transition = "opacity 0.5s ease";
    toast.style.opacity = "0";
    setTimeout(() => toast.remove(), 500);
  }, 4000);
}
