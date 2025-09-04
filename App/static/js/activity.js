import { apiRequest } from './api.js';

document.addEventListener('DOMContentLoaded', () => {
    getActivities();
    document.getElementById('createBtn').addEventListener('click', function() {
        const act_name = document.getElementById('act_name').value.trim();
        const time_goal = parseInt(document.getElementById('time_goal').value, 10);

        if (!act_name || isNaN(time_goal)){
            alert('Field is empty');
            return;
        }
        create_activity(act_name, time_goal);
    });

    // Навесим обработчик на уже существующие кнопки активностей
    document.querySelectorAll('.big-activity-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const act = btn.dataset.activity;
            window.location.href = `/activity/${encodeURIComponent(act)}/test1.html`;
        });
    });
});
async function getActivities() {
    try{
        const dataActivity = await apiRequest('/activity/activity', 'GET');
        return dataActivity;
    } catch (e) {
    alert(`Ошибка ` + e.message);
    }
}

async function create_activity(act_name, time_goal) {
    try{
        let newActivity = await apiRequest('/activity/activity', 'POST', {activity_name: act_name, activity_time_goal: time_goal});
        addNewActivity(newActivity.activity_name); // свойство должно совпадать с сервером!
        document.getElementById('act_name').value = '';
        document.getElementById('time_goal').value = '';
    }catch (e) {
        alert(`Ошибка при создании активности` + e.message);
    }
}

function addNewActivity(act_name) {
    const btn = document.createElement('button');
    btn.className = 'big-activity-btn';
    btn.textContent = act_name;
    btn.dataset.activity = act_name;
    btn.addEventListener('click', function() {
        window.location.href = `/activity/${encodeURIComponent(act_name)}/test1.html`;
    });
    document.getElementById('activities').appendChild(btn);
}