// timer.js

let timer = { running: false, totalSec: 0, leftSec: 0, iv: null };

// Форматирование времени в mm:ss
function formatSeconds(sec) {
  sec = Math.max(0, Math.floor(sec));
  const m = Math.floor(sec / 60), s = sec % 60;
  return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
}

// Обновление отображения времени и прогресса
function updateDialProgress(progress, leftSec) {
  const dial = document.getElementById("sessionDial");
  const timeEl = document.getElementById("sessionTime");
  if (!dial || !timeEl) return;
  const pct = Math.min(100, Math.max(0, progress * 100));
  dial.style.background = `conic-gradient(#0d6efd 0% ${pct}%, #e9ecef ${pct}% 100%)`;
  timeEl.textContent = formatSeconds(leftSec);
}

// Остановка таймера
function stopTimer() {
  if (timer.iv) clearInterval(timer.iv);
  timer.iv = null;
  timer.running = false;
  document.getElementById("startBtn")?.removeAttribute("disabled");
  document.getElementById("stopBtn")?.setAttribute("disabled", "disabled");
}

async function notifyServerStartTimer() {
  // Запрос на сервер для уведомления о запуске таймера
  const token = localStorage.getItem("access_token");
  await fetch("/api/timer/start", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": "Bearer " + token
    },
    body: JSON.stringify({ activity: "ActivityName" }) // можно добавить параметры
  });
}

function startTimer(seconds = 60) {
  timer.totalSec = seconds;
  timer.leftSec = seconds;
  timer.running = true;
  document.getElementById("startBtn")?.setAttribute("disabled", "disabled");
  document.getElementById("stopBtn")?.removeAttribute("disabled");
  updateDialProgress(0, timer.leftSec);

  notifyServerStartTimer(); // <--- Отправляем запрос на сервер!

  timer.iv = setInterval(() => {
    if (!timer.running) return;
    timer.leftSec -= 1;
    updateDialProgress((timer.totalSec - timer.leftSec) / timer.totalSec, Math.max(0, timer.leftSec));
    if (timer.leftSec <= 0) {
      stopTimer();
      alert("Время вышло!");
    }
  }, 1000);
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("startBtn").addEventListener("click", () => startTimer(60)); // 1 минута для теста
  document.getElementById("stopBtn").addEventListener("click", () => stopTimer());
});