// activity.js

// --- Настройки и вспомогательные функции ---
const API_BASE = "/activity";
let currentActivity = null; // Название текущей активности (или id)
let sessionGoals = null;    // Текущие цели по сессиям

// Форматирует минуты в строку H:MM
function formatMinutes(totalMinutes) {
  const h = Math.floor(totalMinutes / 60);
  const m = totalMinutes % 60;
  return (h ? h + ':' : '') + (m < 10 && h ? '0' : '') + m;
}

// --- Получение имени активности из DOM или URL ---
function getActivityName() {
  // Попробуем вытащить из h2#activityName
  const el = document.getElementById('activityName');
  return el ? el.textContent.trim() : null;
}

// --- Получение целей и истории для активности ---
async function fetchGoalsAndHistory(activityName) {
  // Получаем цели активности (goals)
  const goalsRes = await fetch(`${API_BASE}/${encodeURIComponent(activityName)}/goals`, {
    credentials: 'include'
  });
  if (!goalsRes.ok) return null;
  const goalsData = await goalsRes.json();

  // Получаем историю всех целей пользователя
  const historyRes = await fetch(`${API_BASE}/goals`, {
    credentials: 'include'
  });
  let historyData = [];
  if (historyRes.ok) {
    historyData = await historyRes.json();
  }

  return { goals: goalsData.goals, history: historyData };
}

// --- Рендер истории сессий (по дням) ---
function renderSessionHistory(goalsHistory) {
  // Группируем по дате (yyyy-mm-dd)
  const grouped = {};
  for (const g of goalsHistory) {
    // g.created_at или g.updated_at или кастомное поле даты, иначе fallback
    const dt = (g.updated_at || g.created_at || g.date || new Date().toISOString().slice(0, 10)).slice(0, 10);
    if (!grouped[dt]) grouped[dt] = [];
    grouped[dt].push(g);
  }
  // Сортируем даты по убыванию (сначала самые свежие)
  const days = Object.keys(grouped).sort((a, b) => b.localeCompare(a));
  // Формируем вывод
  const rows = [];
  let prevTotal = null;
  days.forEach((date, idx) => {
    const items = grouped[date];
    const sessionCount = items.reduce((s, g) => s + (g.session || 0), 0);
    const totalMinutes = items.reduce((s, g) => s + (g.goals_duration || 0) * (g.session || 0), 0);
    const leftMinutes = items.reduce((s, g) => s + (g.left_time || 0), 0);
    // "Вчера", "Позавчера" или дата
    let dateLabel = date;
    const now = new Date();
    const thisDay = new Date(date);
    const diffDays = Math.floor((now - thisDay) / 86400000);
    if (diffDays === 1) dateLabel = "Вчера";
    else if (diffDays === 2) dateLabel = "Позавчера";
    // Разница с предыдущим днем
    let delta = "";
    if (prevTotal !== null) {
      const d = totalMinutes - prevTotal;
      if (d > 0) delta = `<span class="text-success">+${formatMinutes(d)}</span>`;
      else if (d < 0) delta = `<span class="text-danger">${formatMinutes(d)}</span>`;
      else delta = "0:00";
    } else {
      delta = "—";
    }
    prevTotal = totalMinutes;
    rows.push(
      `<tr>
        <td>${dateLabel}</td>
        <td>${sessionCount}</td>
        <td>${formatMinutes(totalMinutes)}</td>
        <td>${formatMinutes(leftMinutes)}</td>
        <td>${delta}</td>
      </tr>`
    );
  });
  document.getElementById('sessionHistory').innerHTML = rows.join('');
}

// --- Получение и отображение целей по активности ---
async function loadActivityGoalsAndHistory() {
  const activityName = getActivityName();
  if (!activityName) return;
  const data = await fetchGoalsAndHistory(activityName);
  if (!data) return;
  // Цели (goals) — если есть, используем первую для таймера
  if (data.goals && data.goals.length > 0) {
    sessionGoals = data.goals[0];
    updateSessionDial(sessionGoals);
  }
  // История
  renderSessionHistory(data.history);
}

// --- Обновление циферблата (таймера) ---
function updateSessionDial(goals) {
  // Выводим общее время одной сессии (или суммарное, как нужно)
  const sessionTime = document.getElementById('sessionTime');
  if (!sessionTime) return;
  if (!goals) {
    sessionTime.textContent = "00:00";
    return;
  }
  const totalMinutes = (goals.goals_duration || 0);
  sessionTime.textContent = formatMinutes(totalMinutes);
  // Можно обновлять прогресс-бар через background, если нужна динамика
}

// --- События: Set session (модалка), Start/Stop ---
document.addEventListener('DOMContentLoaded', () => {
  loadActivityGoalsAndHistory();

  // Установка сессии
  document.getElementById('setSessionForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    const sessionCount = parseInt(document.getElementById('sessionCount').value, 10);
    const sessionDuration = parseInt(document.getElementById('sessionDuration').value, 10);
    const activityName = getActivityName();
    if (!activityName) return;
    // Создать goal для активности
    const resp = await fetch(
      `${API_BASE}/activity/${encodeURIComponent(activityName)}/goals`,
      {
        method: 'POST',
        credentials: 'include',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          goals_description: "Session",
          goals_duration: sessionDuration,
          left_time: sessionDuration * sessionCount,
          session: sessionCount,
          activity_id: null // Бэкенд сам определит по активности
        })
      }
    );
    if (resp.ok) {
      // Обновить данные после установки
      await loadActivityGoalsAndHistory();
    }
    // Закрыть модалку
    const modal = bootstrap.Modal.getInstance(document.getElementById('setSessionModal'));
    modal.hide();
  });

  // Start/Stop — заготовка под действия
  document.getElementById('startBtn').addEventListener('click', async function() {
    const activityName = getActivityName();
    if (!activityName) return;
    // Можно добавить логику старта сессии через POST /activity/{activity}
    await fetch(`${API_BASE}/${encodeURIComponent(activityName)}`, {
      method: 'POST',
      credentials: 'include'
    });
    // Можно обновить UI/таймер
  });

  document.getElementById('stopBtn').addEventListener('click', function() {
    // Заглушка под остановку таймера/сессии
    // Реализуйте завершение/паузы если нужно
    alert("Сессия остановлена (реализуйте логику на бекенде при необходимости)");
  });

  // Кнопка "ChangeGoals" — обновление целей активности, по аналогии с Set session (оставьте для самостоятельной реализации)
});

// --- При необходимости: обновление прогресса, left_time, доп. CRUD — через аналогичные вызовы к crud.py ---