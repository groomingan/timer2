import { apiRequest } from './api.js';
let time_left = 60;
const pathPart = window.location.pathname.split('/');
const currentActivity = pathPart[2];
const token = localStorage.getItem('access_token');
document.addEventListener("DOMContentLoaded", () => {
  showHistory();
  document.getElementById("startBtn").addEventListener("click", startTimerHandler);
  document.getElementById("sessionDuration").addEventListener('input', function() {
    time_left = parseInt(this.value, 10) * 60;
  });
  document.getElementById('stopBtn').addEventListener('click', function() {
    document.getElementById('startBtn').removeAttribute('disabled');
    stopTimer();
  });
  document.getElementById('sessionHistory').addEventListener('click', showHistory);
});

async function showHistory() {
  try {
    const sessions = await apiRequest(`/activity/${currentActivity}/history`, 'GET');
    const historyBody = document.getElementById('historyTableBody');
    historyBody.innerHTML = '';  // Очищаем таблицу
    sessions.forEach(s => {
      const row = document.createElement('tr');
      row.innerHTML = `
        <td>${s.id}</td>
        <td>${s.duration}</td>
        <td>${s.start_session ? new Date(s.start_session).toLocaleString('ru-RU') : ''}</td>
        <td>${s.stop_session ? new Date(s.stop_session).toLocaleString('ru-RU') : ''}</td>
        <td>${s.is_done ? 'true' : 'false'}</td>
        <td>${s.time_left}</td>
      `;
      historyBody.appendChild(row);
    });
  } catch (e) {
    console.error(`Ошибка получения истории: ${e.message}`);
  }
}

async function startTimerHandler() {
    const pause = await getTimeLeft();
    if (!pause || pause.is_done) {
        document.getElementById('startBtn').setAttribute('disabled', 'disabled');
        try {
          await apiRequest(`/activity/${currentActivity}/timer/start`, 'POST', { duration: time_left });
          startVisualTimer(time_left);
          showHistory();
        } catch (e) {
            alert("Ошибка запуска таймера: " + e.message);
            document.getElementById("startBtn").removeAttribute("disabled");
        }

    }else {
        document.getElementById('startBtn').setAttribute('disabled', 'disabled');
        time_left = pause.time_left;
        startVisualTimer(time_left);
        showHistory();
    }
};

async function stopTimer() {
    if (timerInterval) {
        clearInterval(timerInterval);
        timerInterval = null;
    };

    try{
        await apiRequest(`/activity/${currentActivity}/timer/stop`, 'POST', { time_left: left, is_ongoing: false, used_paused: true });
        left = null;
        showHistory();
    }catch (e) {
    alert("Ошибка остановки таймера: " + e.message);
    document.getElementById("startBtn").removeAttribute("disabled");
  }
}

let timerInterval = null;
let left = 0;
function startVisualTimer(seconds) {
  left = seconds;
  updateTimerDisplay(left);
  timerInterval = setInterval(() => {
    left--;
    updateTimerDisplay(left);
    if (left <= 0) {
      clearInterval(timerInterval);
      alert("Таймер завершён!");
      document.getElementById("startBtn").removeAttribute("disabled");
      time_left = 60;
      left = time_left;
      EndSession();
    }
  }, 1000);
}
function updateTimerDisplay(sec) {
  console.log("sec:", sec); // для отладки, можно убрать потом
  document.getElementById("sessionTime").textContent =
    String(Math.floor(sec / 60)).padStart(2, "0") + ":" +
    String(sec % 60).padStart(2, "0");
}

async function EndSession() {
    try{
        await apiRequest(`/activity/${currentActivity}/timer/end`, 'POST');
        showHistory();
    }catch (e) {
    alert("Ошибка остановки таймера: " + e.message);
}
}

async function getTimeLeft() {
    try{
    const resp = await fetch(`/activity/${currentActivity}/timer/data`, {
    headers: {
    'Authorization': 'Bearer ' + token
    }
    });
    if (!resp.ok){
        throw new Error(`Ошибка: ${resp.status}`);
    }
    const data = await resp.json();
    return {
        time_left: data.time_left,
        is_done: data.is_done
    };
    } catch (e) {
    alert(`непонятная ошибка ` + e.message);
    return null;
    }
}

