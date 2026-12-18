const eventDate = null;
const cover = document.getElementById("cover");
const openButton = document.getElementById("open-invitation");
const guestName = document.getElementById("guest-name");
const rsvpForm = document.getElementById("rsvp-form");
const formMessage = document.getElementById("form-message");
const wishesList = document.getElementById("wishes-list");
const backgroundMusic = document.getElementById("background-music");
const musicToggle = document.getElementById("music-toggle");
const musicToggleLabel = document.getElementById("music-toggle-label");
const musicStatus = document.getElementById("music-status");

window.scrollTo(0, 0);

function getGuestName() {
  const params = new URLSearchParams(window.location.search);
  const name = (params.get("to") || "").trim();
  return name ? name.slice(0, 80) : "Tamu Undangan";
}

function updateCountdown() {
  const distance = eventDate === null ? null : eventDate - Date.now();
  const values = distance === null
    ? ["—", "—", "—", "—"]
    : distance > 0
      ? [
        Math.floor(distance / 86400000),
        Math.floor((distance % 86400000) / 3600000),
        Math.floor((distance % 3600000) / 60000),
        Math.floor((distance % 60000) / 1000),
      ]
      : [0, 0, 0, 0];
  ["days", "hours", "minutes", "seconds"].forEach((id, index) => {
    const value = values[index];
    document.getElementById(id).textContent = typeof value === "number"
      ? String(value).padStart(2, "0")
      : value;
  });
}

function formatDate(value) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  return new Intl.DateTimeFormat("id-ID", {
    day: "numeric",
    month: "short",
    year: "numeric",
  }).format(date);
}

function updateMusicButton(isPlaying) {
  musicToggle.setAttribute("aria-pressed", String(isPlaying));
  musicToggle.setAttribute("aria-label", isPlaying ? "Matikan musik" : "Putar musik");
  musicToggleLabel.textContent = isPlaying ? "Musik aktif" : "Putar musik";
}

async function playMusic() {
  musicToggle.hidden = false;
  musicStatus.textContent = "";
  try {
    await backgroundMusic.play();
    updateMusicButton(true);
  } catch {
    updateMusicButton(false);
    musicStatus.textContent = "Musik tidak dapat diputar. Tekan tombol Putar musik untuk mencoba lagi.";
  }
}

function renderWishes(items) {
  wishesList.replaceChildren();
  if (!items.length) {
    const empty = document.createElement("p");
    empty.className = "wishes__empty";
    empty.textContent = "Jadilah yang pertama mengirimkan doa untuk kami.";
    wishesList.append(empty);
    return;
  }

  items.forEach((item) => {
    const card = document.createElement("article");
    card.className = "wish";
    const top = document.createElement("div");
    top.className = "wish__top";

    const name = document.createElement("strong");
    name.className = "wish__name";
    name.textContent = item.name;

    const attendance = document.createElement("span");
    attendance.className = "wish__attendance";
    attendance.textContent = item.attendance === "hadir" ? "Insyaallah hadir" : "Berhalangan hadir";
    top.append(name, attendance);

    const message = document.createElement("p");
    message.className = "wish__message";
    message.textContent = item.wishes;
    card.append(top, message);

    const dateText = formatDate(item.created_at);
    if (dateText) {
      const date = document.createElement("span");
      date.className = "wish__date";
      date.textContent = dateText;
      top.append(date);
    }
    wishesList.append(card);
  });
}

async function loadWishes() {
  try {
    const response = await fetch("/api/rsvps");
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Ucapan belum dapat dimuat.");
    renderWishes(data);
  } catch (error) {
    const empty = document.createElement("p");
    empty.className = "wishes__empty";
    empty.textContent = error.message || "Koneksi bermasalah. Muat ulang halaman untuk mencoba kembali.";
    wishesList.replaceChildren(empty);
  }
}

guestName.textContent = getGuestName();
updateCountdown();
window.setInterval(updateCountdown, 1000);
loadWishes();

openButton.addEventListener("click", () => {
  if (openButton.disabled) return;
  openButton.disabled = true;
  document.body.classList.add("invitation-opening");
  playMusic();

  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  window.setTimeout(() => {
    cover.hidden = true;
    document.body.classList.remove("invitation-closed");
    document.documentElement.classList.remove("invitation-closed");
  }, reducedMotion ? 0 : 900);
});

musicToggle.addEventListener("click", () => {
  if (backgroundMusic.paused) {
    playMusic();
  } else {
    backgroundMusic.pause();
    updateMusicButton(false);
  }
});

backgroundMusic.addEventListener("error", () => {
  updateMusicButton(false);
  musicStatus.textContent = "File musik tidak dapat dimuat.";
});

rsvpForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  formMessage.textContent = "";
  formMessage.classList.remove("is-error");
  const submitButton = rsvpForm.querySelector('button[type="submit"]');
  submitButton.disabled = true;

  const payload = Object.fromEntries(new FormData(rsvpForm).entries());
  try {
    const response = await fetch("/api/rsvps", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Ucapan belum dapat dikirim.");
    formMessage.textContent = data.message;
    rsvpForm.reset();
    await loadWishes();
  } catch (error) {
    formMessage.textContent = error.message || "Koneksi bermasalah. Silakan coba kembali.";
    formMessage.classList.add("is-error");
  } finally {
    submitButton.disabled = false;
  }
});
