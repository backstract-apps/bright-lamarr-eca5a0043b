from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AttemptAnswers(BaseModel):
    attempt_id: int
    question_id: int
    selected_option: Optional[str]=None
    is_correct: int


class ReadAttemptAnswers(BaseModel):
    attempt_id: int
    question_id: int
    selected_option: Optional[str]=None
    is_correct: int
    class Config:
        from_attributes = True


class LeaderboardEntries(BaseModel):
    quiz_id: int
    user_id: int
    attempt_id: int
    score: float
    time_taken_seconds: int
    rank: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[Any]=None


class ReadLeaderboardEntries(BaseModel):
    quiz_id: int
    user_id: int
    attempt_id: int
    score: float
    time_taken_seconds: int
    rank: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Questions(BaseModel):
    quiz_id: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_option: str
    explanation: Optional[str]=None
    question_order: int


class ReadQuestions(BaseModel):
    quiz_id: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_option: str
    explanation: Optional[str]=None
    question_order: int
    class Config:
        from_attributes = True


class QuizAttempts(BaseModel):
    user_id: int
    quiz_id: int
    score: float
    correct_count: int
    total_questions: int
    time_taken_seconds: int
    completed_at_dt: Optional[Any]=None


class ReadQuizAttempts(BaseModel):
    user_id: int
    quiz_id: int
    score: float
    correct_count: int
    total_questions: int
    time_taken_seconds: int
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Quizzes(BaseModel):
    title: str
    subject: str
    difficulty: str
    time_limit_minutes: int
    created_at_dt: Optional[Any]=None


class ReadQuizzes(BaseModel):
    title: str
    subject: str
    difficulty: str
    time_limit_minutes: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StudentBadges(BaseModel):
    user_id: int
    badge_name: str
    badge_description: Optional[str]=None
    earned_at_dt: Optional[Any]=None


class ReadStudentBadges(BaseModel):
    user_id: int
    badge_name: str
    badge_description: Optional[str]=None
    earned_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SubjectPerformance(BaseModel):
    user_id: int
    subject: str
    total_attempts: int
    average_score: float
    best_score: float
    last_attempted_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSubjectPerformance(BaseModel):
    user_id: int
    subject: str
    total_attempts: int
    average_score: float
    best_score: float
    last_attempted_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostStudentBadges(BaseModel):
    user_id: int = Field(...)
    badge_name: str = Field(..., max_length=100)
    badge_description: Optional[str]=None
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudentBadgesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    badge_name: str = Field(..., max_length=100)
    badge_description: Optional[str]=None
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuizAttempts(BaseModel):
    user_id: int = Field(...)
    quiz_id: int = Field(...)
    score: Any = Field(...)
    correct_count: int = Field(...)
    total_questions: int = Field(...)
    time_taken_seconds: int = Field(...)
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuizAttemptsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    quiz_id: Union[int, float] = Field(...)
    score: Any = Field(...)
    correct_count: Union[int, float] = Field(...)
    total_questions: Union[int, float] = Field(...)
    time_taken_seconds: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuizzes(BaseModel):
    title: str = Field(..., max_length=255)
    subject: str = Field(..., max_length=100)
    difficulty: str = Field(..., max_length=20)
    time_limit_minutes: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuizzesId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    subject: str = Field(..., max_length=100)
    difficulty: str = Field(..., max_length=20)
    time_limit_minutes: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAttemptAnswers(BaseModel):
    attempt_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    selected_option: Optional[str]=None
    is_correct: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutAttemptAnswersId(BaseModel):
    id: str = Field(..., max_length=100)
    attempt_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    selected_option: Optional[str]=None
    is_correct: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostQuestions(BaseModel):
    quiz_id: Union[int, float] = Field(...)
    question_text: str = Field(..., max_length=100)
    option_a: str = Field(..., max_length=100)
    option_b: str = Field(..., max_length=100)
    option_c: str = Field(..., max_length=100)
    option_d: str = Field(..., max_length=100)
    correct_option: str = Field(..., max_length=1)
    explanation: Optional[str]=None
    question_order: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutQuestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    quiz_id: Union[int, float] = Field(...)
    question_text: str = Field(..., max_length=100)
    option_a: str = Field(..., max_length=100)
    option_b: str = Field(..., max_length=100)
    option_c: str = Field(..., max_length=100)
    option_d: str = Field(..., max_length=100)
    correct_option: str = Field(..., max_length=1)
    explanation: Optional[str]=None
    question_order: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostSubjectPerformance(BaseModel):
    user_id: Union[int, float] = Field(...)
    subject: str = Field(..., max_length=100)
    total_attempts: Union[int, float] = Field(...)
    average_score: Any = Field(...)
    best_score: Any = Field(...)
    last_attempted_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubjectPerformanceId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    subject: str = Field(..., max_length=100)
    total_attempts: Union[int, float] = Field(...)
    average_score: Any = Field(...)
    best_score: Any = Field(...)
    last_attempted_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLeaderboardEntries(BaseModel):
    quiz_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    attempt_id: Union[int, float] = Field(...)
    score: Any = Field(...)
    time_taken_seconds: Union[int, float] = Field(...)
    rank: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeaderboardEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    quiz_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    attempt_id: Union[int, float] = Field(...)
    score: Any = Field(...)
    time_taken_seconds: Union[int, float] = Field(...)
    rank: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetStudentBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_student_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuizAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for get_quiz_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuizAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for delete_quiz_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudentBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_student_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuizzesIdQueryParams(BaseModel):
    """Query parameter validation for get_quizzes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuizzesIdQueryParams(BaseModel):
    """Query parameter validation for delete_quizzes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAttemptAnswersIdQueryParams(BaseModel):
    """Query parameter validation for get_attempt_answers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAttemptAnswersIdQueryParams(BaseModel):
    """Query parameter validation for delete_attempt_answers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSubjectPerformanceIdQueryParams(BaseModel):
    """Query parameter validation for get_subject_performance_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubjectPerformanceIdQueryParams(BaseModel):
    """Query parameter validation for delete_subject_performance_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeaderboardEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_leaderboard_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeaderboardEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_leaderboard_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
