"""
Reflection API routes.
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Annotated

from app.models import (
    ReflectionRequest,
    ReflectionResponse,
    EvaluationResponse,
    EvaluationScores,
)
from app.services import ReflectionService

router = APIRouter(prefix="/api/v1", tags=["Reflection"])

# Dependency for ReflectionService
def get_reflection_service() -> ReflectionService:
    """Dependency to get ReflectionService instance."""
    return ReflectionService()


@router.post(
    "/reflect",
    response_model=ReflectionResponse,
    summary="Run Reflection Workflow",
    description="Generate code, critique it, and refine it based on the critique."
)
async def run_reflection(
    request: ReflectionRequest,
    service: Annotated[ReflectionService, Depends(get_reflection_service)]
) -> ReflectionResponse:
    """
    Run the complete reflection workflow:
    1. Generate initial code draft
    2. Critique the draft
    3. Refine the code based on critique
    """
    try:
        result = service.run_reflection(request.user_request)
        
        if not result:
            return ReflectionResponse(
                success=False,
                user_request=request.user_request,
                error="Workflow returned empty result"
            )
        
        return ReflectionResponse(
            success=True,
            user_request=request.user_request,
            draft=result.get("draft"),
            critique=result.get("critique"),
            refined_code=result.get("refined_code")
        )
        
    except Exception as e:
        return ReflectionResponse(
            success=False,
            user_request=request.user_request,
            error=str(e)
        )


@router.post(
    "/reflect/evaluate",
    response_model=EvaluationResponse,
    summary="Run Reflection with Evaluation",
    description="Run reflection workflow and evaluate both draft and refined code."
)
async def run_reflection_with_evaluation(
    request: ReflectionRequest,
    service: Annotated[ReflectionService, Depends(get_reflection_service)]
) -> EvaluationResponse:
    """
    Run reflection workflow and compare draft vs refined code quality.
    """
    try:
        # Run the reflection workflow
        result = service.run_reflection(request.user_request)
        
        if not result or "draft" not in result or "refined_code" not in result:
            return EvaluationResponse(
                success=False,
                error="Workflow did not complete successfully"
            )
        
        # Evaluate both versions
        draft_eval = service.evaluate_code(result["draft"]["code"])
        refined_eval = service.evaluate_code(result["refined_code"]["refined_code"])
        
        # Calculate improvement
        draft_avg = (draft_eval.correctness_score + draft_eval.efficiency_score + draft_eval.style_score) / 3
        refined_avg = (refined_eval.correctness_score + refined_eval.efficiency_score + refined_eval.style_score) / 3
        improvement = refined_avg - draft_avg
        
        return EvaluationResponse(
            success=True,
            draft_evaluation=EvaluationScores(**draft_eval.model_dump()),
            refined_evaluation=EvaluationScores(**refined_eval.model_dump()),
            improvement_summary=f"Refined code improved by {improvement:.1f} points on average"
        )
        
    except Exception as e:
        return EvaluationResponse(
            success=False,
            error=str(e)
        )
