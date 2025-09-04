document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("loginForm");
  if (!form) { alert("Форма не найдена!"); return; }

  form.addEventListener("submit", async function(e) {
    e.preventDefault();
    const username = document.getElementById("username").value.trim();
    const password = document.getElementById("password").value;
    if (!username || !password) {
      alert("Введите логин и пароль");
      return;
    }
    const params = new URLSearchParams();
    params.set("username", username);
    params.set("password", password);
    params.set("grant_type", "password");
    params.set("scope", "");
    params.set("client_id", "");
    params.set("client_secret", "");

    let resp;
    try {
      resp = await fetch("/token/token", {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: params
      });
    } catch (e) {
      alert("Ошибка соединения с сервером");
      return;
    }

    if (!resp.ok) {
      const txt = await resp.text();
      alert("Ошибка входа: " + (txt || resp.status));
      return;
    }

    const data = await resp.json();
    const token = data?.access_token;
    if (!token) {
      alert("Не получен токен");
      return;
    }
    localStorage.setItem("access_token", token);
    window.location.href = "/activity";
  });
});