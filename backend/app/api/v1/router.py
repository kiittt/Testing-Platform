from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    environments,
    health,
    mocks,
    projects,
    test_cases,
    test_runs,
    test_suites,
)

api_router = APIRouter()
api_router.include_router(auth.router, tags=["auth"])
api_router.include_router(health.router, tags=["health"])
api_router.include_router(projects.router, tags=["projects"])
api_router.include_router(environments.router, tags=["environments"])
api_router.include_router(test_cases.router, tags=["test-cases"])
api_router.include_router(test_suites.router, tags=["test-suites"])
api_router.include_router(mocks.router, tags=["mocks"])
api_router.include_router(test_runs.router, tags=["test-runs"])
