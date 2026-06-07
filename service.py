from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """Y_iApzQok00ZiLPtk7oKcRNxAd1NvpUdNOkE2u5WEbM="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_quizzes(
    request: Request,
    db: Session,
):

    query = db.query(models.Quizzes)

    quizzes_all = query.all()
    quizzes_all = (
        [new_data.to_dict() for new_data in quizzes_all] if quizzes_all else quizzes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quizzes_all": quizzes_all},
    }
    return res


async def get_attempt_answers(
    request: Request,
    db: Session,
):

    query = db.query(models.AttemptAnswers)

    attempt_answers_all = query.all()
    attempt_answers_all = (
        [new_data.to_dict() for new_data in attempt_answers_all]
        if attempt_answers_all
        else attempt_answers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"attempt_answers_all": attempt_answers_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJha2FzaG11d2FsMjZAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiY2JmYzUyN2JmNTI3NGFhYmE2MTE4NDZmNWFiM2RlYTIiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiQWFrYXNoS3VtYXIiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODE0NDQ5MDUsICJleHBpcnlfdGltZSI6IDE3ODE0NDQ5MDV9KIVoJMRpvezT1XV2Fe40drzVmQeplD01ECktszZBisg3Xllh5NdfiIeXVZYkh_XXNG5kCFgcgq3sT_8RwPS_DA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_24768d4db80a4ebeb19f3c7c24aac24f",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_student_badges(
    request: Request,
    db: Session,
):

    query = db.query(models.StudentBadges)

    student_badges_all = query.all()
    student_badges_all = (
        [new_data.to_dict() for new_data in student_badges_all]
        if student_badges_all
        else student_badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"student_badges_all": student_badges_all},
    }
    return res


async def get_student_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudentBadges)
    query = query.filter(and_(models.StudentBadges.id == id))

    student_badges_one = query.first()

    student_badges_one = (
        (
            student_badges_one.to_dict()
            if hasattr(student_badges_one, "to_dict")
            else vars(student_badges_one)
        )
        if student_badges_one
        else student_badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"student_badges_one": student_badges_one},
    }
    return res


async def post_student_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudentBadges,
):
    user_id: Union[int, float] = raw_data.user_id
    badge_name: str = raw_data.badge_name
    badge_description: str = raw_data.badge_description
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "badge_name": badge_name,
        "earned_at_dt": earned_at_dt,
        "badge_description": badge_description,
    }
    new_student_badges = models.StudentBadges(**record_to_be_added)
    db.add(new_student_badges)
    db.commit()
    db.refresh(new_student_badges)
    student_badges_inserted_record = new_student_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"student_badges_inserted_record": student_badges_inserted_record},
    }
    return res


async def put_student_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudentBadgesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    badge_name: str = raw_data.badge_name
    badge_description: str = raw_data.badge_description
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    query = db.query(models.StudentBadges)
    query = query.filter(and_(models.StudentBadges.id == id))
    student_badges_edited_record = query.first()

    if student_badges_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "badge_name": badge_name,
            "earned_at_dt": earned_at_dt,
            "badge_description": badge_description,
        }.items():
            setattr(student_badges_edited_record, key, value)

        db.commit()

        db.refresh(student_badges_edited_record)

        student_badges_edited_record = (
            student_badges_edited_record.to_dict()
            if hasattr(student_badges_edited_record, "to_dict")
            else vars(student_badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"student_badges_edited_record": student_badges_edited_record},
    }
    return res


async def get_quiz_attempts(
    request: Request,
    db: Session,
):

    query = db.query(models.QuizAttempts)

    quiz_attempts_all = query.all()
    quiz_attempts_all = (
        [new_data.to_dict() for new_data in quiz_attempts_all]
        if quiz_attempts_all
        else quiz_attempts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_attempts_all": quiz_attempts_all},
    }
    return res


async def get_quiz_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuizAttempts)
    query = query.filter(and_(models.QuizAttempts.id == id))

    quiz_attempts_one = query.first()

    quiz_attempts_one = (
        (
            quiz_attempts_one.to_dict()
            if hasattr(quiz_attempts_one, "to_dict")
            else vars(quiz_attempts_one)
        )
        if quiz_attempts_one
        else quiz_attempts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_attempts_one": quiz_attempts_one},
    }
    return res


async def post_quiz_attempts(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuizAttempts,
):
    user_id: Union[int, float] = raw_data.user_id
    quiz_id: Union[int, float] = raw_data.quiz_id
    score: float = raw_data.score
    correct_count: Union[int, float] = raw_data.correct_count
    total_questions: Union[int, float] = raw_data.total_questions
    time_taken_seconds: Union[int, float] = raw_data.time_taken_seconds
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "score": score,
        "quiz_id": quiz_id,
        "user_id": user_id,
        "correct_count": correct_count,
        "completed_at_dt": completed_at_dt,
        "total_questions": total_questions,
        "time_taken_seconds": time_taken_seconds,
    }
    new_quiz_attempts = models.QuizAttempts(**record_to_be_added)
    db.add(new_quiz_attempts)
    db.commit()
    db.refresh(new_quiz_attempts)
    quiz_attempts_inserted_record = new_quiz_attempts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_attempts_inserted_record": quiz_attempts_inserted_record},
    }
    return res


async def put_quiz_attempts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuizAttemptsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    quiz_id: Union[int, float] = raw_data.quiz_id
    score: float = raw_data.score
    correct_count: Union[int, float] = raw_data.correct_count
    total_questions: Union[int, float] = raw_data.total_questions
    time_taken_seconds: Union[int, float] = raw_data.time_taken_seconds
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.QuizAttempts)
    query = query.filter(and_(models.QuizAttempts.id == id))
    quiz_attempts_edited_record = query.first()

    if quiz_attempts_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "quiz_id": quiz_id,
            "user_id": user_id,
            "correct_count": correct_count,
            "completed_at_dt": completed_at_dt,
            "total_questions": total_questions,
            "time_taken_seconds": time_taken_seconds,
        }.items():
            setattr(quiz_attempts_edited_record, key, value)

        db.commit()

        db.refresh(quiz_attempts_edited_record)

        quiz_attempts_edited_record = (
            quiz_attempts_edited_record.to_dict()
            if hasattr(quiz_attempts_edited_record, "to_dict")
            else vars(quiz_attempts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_attempts_edited_record": quiz_attempts_edited_record},
    }
    return res


async def delete_quiz_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuizAttempts)
    query = query.filter(and_(models.QuizAttempts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        quiz_attempts_deleted = record_to_delete.to_dict()
    else:
        quiz_attempts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_attempts_deleted": quiz_attempts_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def delete_student_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudentBadges)
    query = query.filter(and_(models.StudentBadges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        student_badges_deleted = record_to_delete.to_dict()
    else:
        student_badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"student_badges_deleted": student_badges_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """Y_iApzQok00ZiLPtk7oKcRNxAd1NvpUdNOkE2u5WEbM="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_quizzes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Quizzes)
    query = query.filter(and_(models.Quizzes.id == id))

    quizzes_one = query.first()

    quizzes_one = (
        (
            quizzes_one.to_dict()
            if hasattr(quizzes_one, "to_dict")
            else vars(quizzes_one)
        )
        if quizzes_one
        else quizzes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quizzes_one": quizzes_one},
    }
    return res


async def post_quizzes(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuizzes,
):
    title: str = raw_data.title
    subject: str = raw_data.subject
    difficulty: str = raw_data.difficulty
    time_limit_minutes: Union[int, float] = raw_data.time_limit_minutes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "subject": subject,
        "difficulty": difficulty,
        "created_at_dt": created_at_dt,
        "time_limit_minutes": time_limit_minutes,
    }
    new_quizzes = models.Quizzes(**record_to_be_added)
    db.add(new_quizzes)
    db.commit()
    db.refresh(new_quizzes)
    quizzes_inserted_record = new_quizzes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quizzes_inserted_record": quizzes_inserted_record},
    }
    return res


async def put_quizzes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuizzesId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    subject: str = raw_data.subject
    difficulty: str = raw_data.difficulty
    time_limit_minutes: Union[int, float] = raw_data.time_limit_minutes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Quizzes)
    query = query.filter(and_(models.Quizzes.id == id))
    quizzes_edited_record = query.first()

    if quizzes_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "subject": subject,
            "difficulty": difficulty,
            "created_at_dt": created_at_dt,
            "time_limit_minutes": time_limit_minutes,
        }.items():
            setattr(quizzes_edited_record, key, value)

        db.commit()

        db.refresh(quizzes_edited_record)

        quizzes_edited_record = (
            quizzes_edited_record.to_dict()
            if hasattr(quizzes_edited_record, "to_dict")
            else vars(quizzes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quizzes_edited_record": quizzes_edited_record},
    }
    return res


async def delete_quizzes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Quizzes)
    query = query.filter(and_(models.Quizzes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        quizzes_deleted = record_to_delete.to_dict()
    else:
        quizzes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quizzes_deleted": quizzes_deleted},
    }
    return res


async def get_attempt_answers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AttemptAnswers)
    query = query.filter(and_(models.AttemptAnswers.id == id))

    attempt_answers_one = query.first()

    attempt_answers_one = (
        (
            attempt_answers_one.to_dict()
            if hasattr(attempt_answers_one, "to_dict")
            else vars(attempt_answers_one)
        )
        if attempt_answers_one
        else attempt_answers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"attempt_answers_one": attempt_answers_one},
    }
    return res


async def post_attempt_answers(
    request: Request,
    db: Session,
    raw_data: schemas.PostAttemptAnswers,
):
    attempt_id: Union[int, float] = raw_data.attempt_id
    question_id: Union[int, float] = raw_data.question_id
    selected_option: str = raw_data.selected_option
    is_correct: Union[int, float] = raw_data.is_correct

    record_to_be_added = {
        "attempt_id": attempt_id,
        "is_correct": is_correct,
        "question_id": question_id,
        "selected_option": selected_option,
    }
    new_attempt_answers = models.AttemptAnswers(**record_to_be_added)
    db.add(new_attempt_answers)
    db.commit()
    db.refresh(new_attempt_answers)
    attempt_answers_inserted_record = new_attempt_answers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"attempt_answers_inserted_record": attempt_answers_inserted_record},
    }
    return res


async def put_attempt_answers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAttemptAnswersId,
):
    id: str = raw_data.id
    attempt_id: Union[int, float] = raw_data.attempt_id
    question_id: Union[int, float] = raw_data.question_id
    selected_option: str = raw_data.selected_option
    is_correct: Union[int, float] = raw_data.is_correct

    query = db.query(models.AttemptAnswers)
    query = query.filter(and_(models.AttemptAnswers.id == id))
    attempt_answers_edited_record = query.first()

    if attempt_answers_edited_record:
        for key, value in {
            "id": id,
            "attempt_id": attempt_id,
            "is_correct": is_correct,
            "question_id": question_id,
            "selected_option": selected_option,
        }.items():
            setattr(attempt_answers_edited_record, key, value)

        db.commit()

        db.refresh(attempt_answers_edited_record)

        attempt_answers_edited_record = (
            attempt_answers_edited_record.to_dict()
            if hasattr(attempt_answers_edited_record, "to_dict")
            else vars(attempt_answers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"attempt_answers_edited_record": attempt_answers_edited_record},
    }
    return res


async def delete_attempt_answers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AttemptAnswers)
    query = query.filter(and_(models.AttemptAnswers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        attempt_answers_deleted = record_to_delete.to_dict()
    else:
        attempt_answers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"attempt_answers_deleted": attempt_answers_deleted},
    }
    return res


async def get_questions(
    request: Request,
    db: Session,
):

    query = db.query(models.Questions)

    questions_all = query.all()
    questions_all = (
        [new_data.to_dict() for new_data in questions_all]
        if questions_all
        else questions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_all": questions_all},
    }
    return res


async def get_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Questions)
    query = query.filter(and_(models.Questions.id == id))

    questions_one = query.first()

    questions_one = (
        (
            questions_one.to_dict()
            if hasattr(questions_one, "to_dict")
            else vars(questions_one)
        )
        if questions_one
        else questions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_one": questions_one},
    }
    return res


async def post_questions(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuestions,
):
    quiz_id: Union[int, float] = raw_data.quiz_id
    question_text: str = raw_data.question_text
    option_a: str = raw_data.option_a
    option_b: str = raw_data.option_b
    option_c: str = raw_data.option_c
    option_d: str = raw_data.option_d
    correct_option: str = raw_data.correct_option
    explanation: str = raw_data.explanation
    question_order: Union[int, float] = raw_data.question_order

    record_to_be_added = {
        "quiz_id": quiz_id,
        "option_a": option_a,
        "option_b": option_b,
        "option_c": option_c,
        "option_d": option_d,
        "explanation": explanation,
        "question_text": question_text,
        "correct_option": correct_option,
        "question_order": question_order,
    }
    new_questions = models.Questions(**record_to_be_added)
    db.add(new_questions)
    db.commit()
    db.refresh(new_questions)
    questions_inserted_record = new_questions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_inserted_record": questions_inserted_record},
    }
    return res


async def put_questions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuestionsId,
):
    id: str = raw_data.id
    quiz_id: Union[int, float] = raw_data.quiz_id
    question_text: str = raw_data.question_text
    option_a: str = raw_data.option_a
    option_b: str = raw_data.option_b
    option_c: str = raw_data.option_c
    option_d: str = raw_data.option_d
    correct_option: str = raw_data.correct_option
    explanation: str = raw_data.explanation
    question_order: Union[int, float] = raw_data.question_order

    query = db.query(models.Questions)
    query = query.filter(and_(models.Questions.id == id))
    questions_edited_record = query.first()

    if questions_edited_record:
        for key, value in {
            "id": id,
            "quiz_id": quiz_id,
            "option_a": option_a,
            "option_b": option_b,
            "option_c": option_c,
            "option_d": option_d,
            "explanation": explanation,
            "question_text": question_text,
            "correct_option": correct_option,
            "question_order": question_order,
        }.items():
            setattr(questions_edited_record, key, value)

        db.commit()

        db.refresh(questions_edited_record)

        questions_edited_record = (
            questions_edited_record.to_dict()
            if hasattr(questions_edited_record, "to_dict")
            else vars(questions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_edited_record": questions_edited_record},
    }
    return res


async def delete_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Questions)
    query = query.filter(and_(models.Questions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        questions_deleted = record_to_delete.to_dict()
    else:
        questions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_deleted": questions_deleted},
    }
    return res


async def get_subject_performance(
    request: Request,
    db: Session,
):

    query = db.query(models.SubjectPerformance)

    subject_performance_all = query.all()
    subject_performance_all = (
        [new_data.to_dict() for new_data in subject_performance_all]
        if subject_performance_all
        else subject_performance_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subject_performance_all": subject_performance_all},
    }
    return res


async def get_subject_performance_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SubjectPerformance)
    query = query.filter(and_(models.SubjectPerformance.id == id))

    subject_performance_one = query.first()

    subject_performance_one = (
        (
            subject_performance_one.to_dict()
            if hasattr(subject_performance_one, "to_dict")
            else vars(subject_performance_one)
        )
        if subject_performance_one
        else subject_performance_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subject_performance_one": subject_performance_one},
    }
    return res


async def post_subject_performance(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubjectPerformance,
):
    user_id: Union[int, float] = raw_data.user_id
    subject: str = raw_data.subject
    total_attempts: Union[int, float] = raw_data.total_attempts
    average_score: float = raw_data.average_score
    best_score: float = raw_data.best_score
    last_attempted_dt: str = convert_to_datetime(raw_data.last_attempted_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "subject": subject,
        "user_id": user_id,
        "best_score": best_score,
        "average_score": average_score,
        "updated_at_dt": updated_at_dt,
        "total_attempts": total_attempts,
        "last_attempted_dt": last_attempted_dt,
    }
    new_subject_performance = models.SubjectPerformance(**record_to_be_added)
    db.add(new_subject_performance)
    db.commit()
    db.refresh(new_subject_performance)
    subject_performance_inserted_record = new_subject_performance.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "subject_performance_inserted_record": subject_performance_inserted_record
        },
    }
    return res


async def put_subject_performance_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubjectPerformanceId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    subject: str = raw_data.subject
    total_attempts: Union[int, float] = raw_data.total_attempts
    average_score: float = raw_data.average_score
    best_score: float = raw_data.best_score
    last_attempted_dt: str = convert_to_datetime(raw_data.last_attempted_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SubjectPerformance)
    query = query.filter(and_(models.SubjectPerformance.id == id))
    subject_performance_edited_record = query.first()

    if subject_performance_edited_record:
        for key, value in {
            "id": id,
            "subject": subject,
            "user_id": user_id,
            "best_score": best_score,
            "average_score": average_score,
            "updated_at_dt": updated_at_dt,
            "total_attempts": total_attempts,
            "last_attempted_dt": last_attempted_dt,
        }.items():
            setattr(subject_performance_edited_record, key, value)

        db.commit()

        db.refresh(subject_performance_edited_record)

        subject_performance_edited_record = (
            subject_performance_edited_record.to_dict()
            if hasattr(subject_performance_edited_record, "to_dict")
            else vars(subject_performance_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "subject_performance_edited_record": subject_performance_edited_record
        },
    }
    return res


async def get_leaderboard_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.LeaderboardEntries)

    leaderboard_entries_all = query.all()
    leaderboard_entries_all = (
        [new_data.to_dict() for new_data in leaderboard_entries_all]
        if leaderboard_entries_all
        else leaderboard_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_all": leaderboard_entries_all},
    }
    return res


async def delete_subject_performance_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SubjectPerformance)
    query = query.filter(and_(models.SubjectPerformance.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        subject_performance_deleted = record_to_delete.to_dict()
    else:
        subject_performance_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subject_performance_deleted": subject_performance_deleted},
    }
    return res


async def get_leaderboard_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))

    leaderboard_entries_one = query.first()

    leaderboard_entries_one = (
        (
            leaderboard_entries_one.to_dict()
            if hasattr(leaderboard_entries_one, "to_dict")
            else vars(leaderboard_entries_one)
        )
        if leaderboard_entries_one
        else leaderboard_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_one": leaderboard_entries_one},
    }
    return res


async def post_leaderboard_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeaderboardEntries,
):
    quiz_id: Union[int, float] = raw_data.quiz_id
    user_id: Union[int, float] = raw_data.user_id
    attempt_id: Union[int, float] = raw_data.attempt_id
    score: float = raw_data.score
    time_taken_seconds: Union[int, float] = raw_data.time_taken_seconds
    rank: Union[int, float] = raw_data.rank
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    record_to_be_added = {
        "rank": rank,
        "score": score,
        "quiz_id": quiz_id,
        "user_id": user_id,
        "attempt_id": attempt_id,
        "recorded_at_dt": recorded_at_dt,
        "time_taken_seconds": time_taken_seconds,
    }
    new_leaderboard_entries = models.LeaderboardEntries(**record_to_be_added)
    db.add(new_leaderboard_entries)
    db.commit()
    db.refresh(new_leaderboard_entries)
    leaderboard_entries_inserted_record = new_leaderboard_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_entries_inserted_record": leaderboard_entries_inserted_record
        },
    }
    return res


async def put_leaderboard_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeaderboardEntriesId,
):
    id: str = raw_data.id
    quiz_id: Union[int, float] = raw_data.quiz_id
    user_id: Union[int, float] = raw_data.user_id
    attempt_id: Union[int, float] = raw_data.attempt_id
    score: float = raw_data.score
    time_taken_seconds: Union[int, float] = raw_data.time_taken_seconds
    rank: Union[int, float] = raw_data.rank
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))
    leaderboard_entries_edited_record = query.first()

    if leaderboard_entries_edited_record:
        for key, value in {
            "id": id,
            "rank": rank,
            "score": score,
            "quiz_id": quiz_id,
            "user_id": user_id,
            "attempt_id": attempt_id,
            "recorded_at_dt": recorded_at_dt,
            "time_taken_seconds": time_taken_seconds,
        }.items():
            setattr(leaderboard_entries_edited_record, key, value)

        db.commit()

        db.refresh(leaderboard_entries_edited_record)

        leaderboard_entries_edited_record = (
            leaderboard_entries_edited_record.to_dict()
            if hasattr(leaderboard_entries_edited_record, "to_dict")
            else vars(leaderboard_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_entries_edited_record": leaderboard_entries_edited_record
        },
    }
    return res


async def delete_leaderboard_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leaderboard_entries_deleted = record_to_delete.to_dict()
    else:
        leaderboard_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_deleted": leaderboard_entries_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """Y_iApzQok00ZiLPtk7oKcRNxAd1NvpUdNOkE2u5WEbM=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
