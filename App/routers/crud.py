from datetime import  datetime, timedelta
import sys
import time

sys.path.append('..')
from pydantic import BaseModel, Field
from App.models import Activity, User, SessionDay, TestSession
from fastapi import Depends, HTTPException, APIRouter
from App.database import SessionLocal
from sqlalchemy.orm import Session
from App.routers.access import get_current_user
from typing import Optional
# from sqlalchemy import and_
# from datetime import datetime, timedelta
# from typing import Optional
# from App.routers.auth import authenticate_user


router = APIRouter(
    prefix='/activity',
    tags=['activity'],
    responses={404: {'activity': 'Activity not found_'}}
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()





#BLOCK for HISTORY***********
##***************************

@router.get('/{activity}/history')
async def get_history(activity: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    act = db.query(Activity).filter(Activity.type_activity == activity, Activity.owner_id == current_user.id).first()
    if act is None:
        raise HTTPException(status_code=404, detail='Not found $')
    session = db.query(TestSession).filter(TestSession.activity_id == act.id).order_by(TestSession.id.desc()).limit(5).all()
    if session is None:
        raise HTTPException(status_code=404, detail='Not found $')
    if len(session.id) >= 5:
        return[
            {
                'id': s.id,
                'duration': s.duration,
                'start_session': s.start_session,
                'stop_session': s.stop_session,
                'is_done': s.is_done,
                'time_left': s.time_left
            }
        for s in session
        ]
    else:
        raise HTTPException(status_code=404, detail='Not enough sessions')
#BLOCK FOR TIMER ******************************
##############################################
class Timer(BaseModel):
    duration: int

class TimerStop(BaseModel):
    time_left: int = None

@router.post('/{activity}/timer/start')
async def start_timer(
    activity: str,
    timer: Timer,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)

):
    act = db.query(Activity).filter(Activity.type_activity==activity, Activity.owner_id==current_user.id).first()
    start_time = datetime.utcnow()
    localSession = TestSession(
        duration=timer.duration,
        start_session=start_time,
        is_ongoing=True,
        is_done=False,
        user_id=act.id,
        used_paused=False,

    )
    db.add(localSession)
    db.commit()
    db.refresh(localSession)
    return


@router.get('/{activity}/timer/data')
async def timer_data(activity: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    act = db.query(Activity).filter(Activity.type_activity == activity, Activity.owner_id == current_user.id).first()
    session = db.query(TestSession).filter(TestSession.activity_id==act.id).order_by(TestSession.id.desc()).first()
    if session is None:
        return {'time_left': None, 'used_paused': None, 'is_done': None}
    left = session.time_left
    is_done = session.is_done
    used_paused = session.used_paused
    return {'time_left': left,
            'used_paused': used_paused,
            'is_done': is_done}

@router.post('/{activity}/timer/end')
async def end(activity: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    act = db.query(Activity).filter(Activity.type_activity == activity, Activity.owner_id == current_user.id).first()
    session = db.query(TestSession).filter(TestSession.activity_id == act.id).order_by(TestSession.id.desc()).first()
    if session is None:
        raise HTTPException(status_code=404, detail='Not found $')

    session.is_done = True
    session.is_ongoing = False
    session.stop_session = datetime.utcnow()
    session.time_left = 0

    db.commit()
    db.refresh(session)
    return

@router.post('/{activity}/timer/stop')
async def stop_timer(activity: str, timer: TimerStop, current_user: User = Depends(get_current_user),
                      db: Session = Depends(get_db)):
    act = db.query(Activity).filter(Activity.type_activity == activity, Activity.owner_id == current_user.id).first()
    session = db.query(TestSession).filter(TestSession.activity_id == act.id).order_by(TestSession.id.desc()).first()

    if session is None:
        raise HTTPException(status_code=404, detail='Not found $')

    session.stop_session = datetime.utcnow()
    session.time_left = timer.time_left
    session.used_paused = True
    session.is_ongoing = False
    db.commit()
    db.refresh(session)

    return {'stop_time': session.stop_session,
            'session_id': session.id}

##ENDBLOCK FOR TIMER**************************
##############################################




class Act(BaseModel):
    activity_name: str = Field(max_length=50)
    activity_time_goal: int
    owner_id: int
    class Config:
        from_attributes = True

class Response_model(BaseModel):
    activity_name: str
    owner: str
    class Config:
        from_attributes = True

@router.post('/activity', response_model=Response_model)
async def create_activity(
    activity_class: Act,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    activity = Activity(
        type_activity=activity_class.activity_name,
        activity_time_goal=activity_class.activity_time_goal,
        owner_id=current_user.id
    )
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return activity






@router.get('/activity')
async def all_activities(db: Session = Depends(get_db)):
    return db.query(Activity.type_activity).all()


# @router.post('/{activity}/set_session')
# async def set_sessions_plan(activity: str, timer: SessionTimer, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
#     activity_name = db.query(Activity).filter(Activity.type_activity==activity, Activity.owner_id == current_user.id).first()
#     activity_session = db.query(SessionDay).filter(SessionDay.activity_id==activity_name.id).first()
#     if not activity_session:
#         raise HTTPException(status_code=404, detail='Activity/sessions not found for user')
#     activity_session = SessionDay(
#         count_session = timer.count_session,
#         session_duration = timer.session_duration,
#         total_duration_day = timer.total_duration_day
#     )
#     db.add(activity_session)
#     db.commit()
#     db.refresh(activity_session)
#
#     return {'data session ': activity_session,
#             'user': current_user}

@router.post('/{activity}/session_analytic')
async def session_analytic(activity: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    activity_name = db.query(Activity).filter(Activity.type_activity == activity, Activity.owner_id == current_user.id).first()
    sessions = db.query(SessionDay).filter(SessionDay.activity_id==activity_name.id).order_by(SessionDay.day.desc()).limit(2).all()
    today_sessions = sessions[0]
    previous_sessions = sessions[1]
    if activity_name or previous_sessions or today_sessions is None:
        raise HTTPException(status_code=404, detail='Activity/sessions not found for user')

    diff = today_sessions.total_duration_day - previous_sessions.total_duration_day
    diff_sessions = today_sessions.count_session - previous_sessions.count_session
    activity_name = SessionDay(
        progress_time=diff,
        progress_sessions=diff_sessions

    )

    db.add(activity_name)
    db.commit()
    db.refresh(activity_name)
    return {'user': current_user,
            'progress in time': diff,
            'progress in sessions': diff_sessions}







# @router.post('/{activity}')
# async def start_action(activity: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
#     user_activity = db.query(Activity).filter(Activity.type_activity == activity, Activity.owner_id == current_user.id).first()
#     if user_activity is None:
#         raise HTTPException(status_code=404, detail='Activity not found for user')
#     return {'result': 'started', 'activity': activity}


# @router.delete('/activity/{activity_name}')
# async def del_activity(activity_name: str, user: User = Depends(get_current_user) , db: Session = Depends(get_db)):
#     user_activity = db.query(Activity).filter(Activity.type_activity == activity_name, Activity.owner_id == user.id).first()
#     if user_activity is None:
#         raise HTTPException(status_code=404, detail='Activity not found')
#     db.delete(user_activity)
#     db.commit()
#     return {'Deleted activity': user_activity.type_activity, 'owner activity': user.username}


# @router.put('/{activity}')
# async def correct_activity(
#     activity: str,
#     activity_class: Act,
#     db: Session = Depends(get_db)
# ):
#     activity_obj = db.query(Activity).filter(Activity.type_activity == activity).first()
#     if not activity_obj:
#         raise HTTPException(status_code=404, detail='Activity not found')
#     activity_obj.type_activity = activity_class.activity_name
#     db.commit()
#     db.refresh(activity_obj)
#     return {'action': 'corrected', 'corrected_activity': activity_obj.type_activity}


# @router.post('/activity/{activity_name}/goals')
# async def create_goals(
#     activity_name: str,
#     model_goals: Goals,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_user)
# ):
#     activity = db.query(Activity).filter(
#         Activity.owner_id == current_user.id,
#         Activity.type_activity == activity_name
#     ).first()
#
#     if activity is None:
#         raise HTTPException(status_code=404, detail='Activity not found for user')
#
#     goal = Goal(
#         goals_description=model_goals.goals_description,
#         goals_duration=model_goals.goals_duration,
#         left_time=model_goals.left_time,
#         activity_id=activity.id
#     )
#     db.add(goal)
#     db.commit()
#     db.refresh(goal)
#     return {"action": "success", "added_goal": goal.goals_description, "id": goal.id, "activity_id": activity.id}
#
# @router.put('/activity/{activity_id}/goals')
# async def correct_goals(
#     activity_id: int,
#     model_goals: CorrectGoals,
#     db: Session = Depends(get_db)
# ):
#     goal = db.query(Goal).filter(Goal.activity_id == activity_id).first()
#     if goal is None:
#         raise HTTPException(status_code=404, detail='Activity not found')
#     if model_goals.goals_description is not None:
#         goal.goals_description = model_goals.goals_description
#     if model_goals.goals_duration is not None:
#         goal.goals_duration = model_goals.goals_duration
#     if model_goals.left_time is not None:
#         goal.left_time = model_goals.left_time
#     if model_goals.session is not None:
#         goal.session = model_goals.session
#     db.commit()
#     db.refresh(goal)
#     return {'result': 'success', 'goal_id': goal.id}
#
# @router.get('/{activity}/goals')
# async def get_activity_goals(activity: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
#     activity_name = db.query(Activity).filter(Activity.type_activity == activity, Activity.owner_id == current_user.id).first()
#     if activity_name is None:
#         raise HTTPException(status_code=404, detail='Activity not found for user')
#     goals = db.query(Goal).filter(Goal.activity_id == activity_name.id).all()
#     return {'Activity': activity_name.type_activity, 'goals': goals}
#
# @router.get('/goals')
# async def all_user_goals(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
#     # Исправлено: показываем все цели по активностям текущего пользователя
#     goals = db.query(Goal).join(Activity, Goal.activity_id == Activity.id)\
#         .filter(Activity.owner_id == current_user.id).all()
#     return goals
#
# @router.delete('/activity/{activity_name}/goals/{goal_id}')
# async def del_goals(goal_id: int, activity_name: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
#     activ = db.query(Activity).filter(Activity.type_activity == activity_name, Activity.owner_id == user.id).first()
#     if activ is None:
#         raise HTTPException(status_code=404, detail='Activity not found')
#     goal = db.query(Goal).filter(Goal.activity_id == activ.id, Goal.id == goal_id).first()
#     if goal is None:
#         raise HTTPException(status_code=404, detail='Goal not found')
#     db.delete(goal)
#     db.commit()
#     return {'Deleted goal': goal.id, 'owner activity': user.username}