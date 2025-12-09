"""
Reflection workflow service using LangGraph.
"""

import json
from typing import TypedDict, Optional
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END

from app.config import get_settings
from app.models.schemas import DraftCode, Critique, RefinedCode, CodeEvaluation


class ReflectionState(TypedDict):
    """Represents the state of our reflection graph."""
    user_request: str
    draft: Optional[dict]
    critique: Optional[dict]
    refined_code: Optional[dict]


class ReflectionService:
    """Service for running the AI reflection workflow."""

    def __init__(self):
        settings = get_settings()
        self.llm = ChatGroq(
            model=settings.model_name,
            temperature=settings.model_temperature
        )
        self._build_graph()

    def _build_graph(self):
        """Build the LangGraph workflow."""
        graph_builder = StateGraph(ReflectionState)

        # Add the nodes to the graph
        graph_builder.add_node("generator", self._generator_node)
        graph_builder.add_node("critic", self._critic_node)
        graph_builder.add_node("refiner", self._refiner_node)

        # Define the workflow edges
        graph_builder.set_entry_point("generator")
        graph_builder.add_edge("generator", "critic")
        graph_builder.add_edge("critic", "refiner")
        graph_builder.add_edge("refiner", END)

        # Compile the graph
        self.app = graph_builder.compile()

    def _generator_node(self, state: ReflectionState) -> dict:
        """Generates the initial draft of the code."""
        generator_llm = self.llm.with_structured_output(DraftCode)

        prompt = f"""You are an expert Python programmer. Write a Python function to solve the following request.
        Provide a simple, clear implementation and an explanation.

        Request: {state['user_request']}
        """

        draft = generator_llm.invoke(prompt)
        return {"draft": draft.model_dump()}

    def _critic_node(self, state: ReflectionState) -> dict:
        """Critiques the generated code for errors and inefficiencies."""
        critic_llm = self.llm.with_structured_output(Critique)

        code_to_critique = state['draft']['code']

        prompt = f"""You are an expert code reviewer and senior Python developer. Your task is to perform a thorough critique of the following code.

        Analyze the code for:
        1.  **Bugs and Errors:** Are there any potential runtime errors, logical flaws, or edge cases that are not handled?
        2.  **Efficiency and Best Practices:** Is this the most efficient way to solve the problem? Does it follow standard Python conventions (PEP 8)?

        Provide a structured critique with specific, actionable suggestions.

        Code to Review:
        ```python
        {code_to_critique}
        ```
        """

        critique = critic_llm.invoke(prompt)
        return {"critique": critique.model_dump()}

    def _refiner_node(self, state: ReflectionState) -> dict:
        """Refines the code based on the critique."""
        refiner_llm = self.llm.with_structured_output(RefinedCode)

        draft_code = state['draft']['code']
        critique_suggestions = json.dumps(state['critique'], indent=2)

        prompt = f"""You are an expert Python programmer tasked with refining a piece of code based on a critique.

        Your goal is to rewrite the original code, implementing all the suggested improvements from the critique.

        **Original Code:**
        ```python
        {draft_code}
        ```

        **Critique and Suggestions:**
        {critique_suggestions}

        Please provide the final, refined code and a summary of the changes you made.
        """

        refined_code = refiner_llm.invoke(prompt)
        return {"refined_code": refined_code.model_dump()}

    def run_reflection(self, user_request: str) -> dict:
        """
        Run the complete reflection workflow.
        
        Args:
            user_request: The coding task to process
            
        Returns:
            Dictionary containing draft, critique, and refined_code
        """
        initial_input = {"user_request": user_request}

        # Stream through the workflow and capture final state
        final_state = None
        for state_update in self.app.stream(initial_input, stream_mode="values"):
            final_state = state_update

        return final_state

    def evaluate_code(self, code: str) -> CodeEvaluation:
        """
        Evaluate a piece of code.
        
        Args:
            code: The code to evaluate
            
        Returns:
            CodeEvaluation with scores and justification
        """
        judge_llm = self.llm.with_structured_output(CodeEvaluation)

        prompt = f"""You are an expert judge of Python code. Evaluate the following function on a scale of 1-10 for correctness, efficiency, and style. Provide a brief justification.

        Code:
        ```python
        {code}
        ```
        """

        return judge_llm.invoke(prompt)
