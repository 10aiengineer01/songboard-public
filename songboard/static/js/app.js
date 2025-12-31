document.documentElement.classList.add("js-enabled");

const initNav = () => {
  const navToggle = document.querySelector("[data-nav-toggle]");
  const navMenu = document.querySelector("[data-nav-menu]");
  if (!navToggle || !navMenu) {
    return;
  }

  navToggle.addEventListener("click", () => {
    const isOpen = navMenu.classList.toggle("is-open");
    navToggle.setAttribute("aria-expanded", String(isOpen));
  });
};

const initSongList = () => {
  const songList = document.querySelector("[data-song-list]");
  if (!songList) {
    return;
  }

  const pollUrl = songList.getAttribute("data-poll-url");
  if (!pollUrl) {
    return;
  }

  const replaceTableBody = (html) => {
    const parser = new DOMParser();
    const doc = parser.parseFromString(html, "text/html");
    const nextBody = doc.querySelector("#song-table-body");
    const currentBody = document.querySelector("#song-table-body");
    if (nextBody && currentBody) {
      currentBody.replaceWith(nextBody);
    }
  };

  const fetchList = () => {
    fetch(pollUrl, { headers: { "X-Requested-With": "XMLHttpRequest" } })
      .then((resp) => (resp.ok ? resp.text() : Promise.reject(resp)))
      .then(replaceTableBody)
      .catch(() => {});
  };

  document.addEventListener("submit", (event) => {
    const form = event.target;
    if (!(form instanceof HTMLFormElement)) {
      return;
    }
    if (!form.matches("[data-delete-form]")) {
      return;
    }
    event.preventDefault();

    const confirmText = form.getAttribute("data-confirm");
    if (confirmText && !window.confirm(confirmText)) {
      return;
    }

    fetch(form.action, {
      method: "POST",
      body: new FormData(form),
      headers: { "X-Requested-With": "XMLHttpRequest" },
    })
      .then((resp) => (resp.ok ? resp.text() : Promise.reject(resp)))
      .then(replaceTableBody)
      .catch(() => {});
  });

  fetchList();
  window.setInterval(fetchList, 3000);
};

document.addEventListener("DOMContentLoaded", () => {
  initNav();
  initSongList();
});
