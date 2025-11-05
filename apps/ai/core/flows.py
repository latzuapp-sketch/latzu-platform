"""Pre-built flows and flow builder utilities."""

from apps.ai.models.chat import FlowStep, FlowStepType


class FlowBuilder:
    """Builder for creating conversational flows."""

    def __init__(self, flow_id: str):
        self.flow_id = flow_id
        self.steps: list[FlowStep] = []

    def add_question(
        self,
        step_id: str,
        prompt: str,
        required: bool = True,
        validation_rules: dict = None,
        next_step: str = None,
    ) -> "FlowBuilder":
        """Add a question step."""
        step = FlowStep(
            step_id=step_id,
            step_type=FlowStepType.QUESTION,
            prompt=prompt,
            required=required,
            validation_rules=validation_rules,
            next_step=next_step,
        )
        self.steps.append(step)
        return self

    def add_validation(
        self,
        step_id: str,
        prompt: str,
        validation_rules: dict,
        next_step: str = None,
    ) -> "FlowBuilder":
        """Add a validation step."""
        step = FlowStep(
            step_id=step_id,
            step_type=FlowStepType.VALIDATION,
            prompt=prompt,
            validation_rules=validation_rules,
            next_step=next_step,
        )
        self.steps.append(step)
        return self

    def add_action(
        self,
        step_id: str,
        prompt: str,
        next_step: str = None,
    ) -> "FlowBuilder":
        """Add an action step."""
        step = FlowStep(
            step_id=step_id,
            step_type=FlowStepType.ACTION,
            prompt=prompt,
            next_step=next_step,
        )
        self.steps.append(step)
        return self

    def add_decision(
        self,
        step_id: str,
        prompt: str,
        conditions: dict[str, str],
    ) -> "FlowBuilder":
        """Add a decision step with conditional branching."""
        step = FlowStep(
            step_id=step_id,
            step_type=FlowStepType.DECISION,
            prompt=prompt,
            conditions=conditions,
        )
        self.steps.append(step)
        return self

    def build(self) -> list[FlowStep]:
        """Build and return the flow steps."""
        return self.steps


def create_entity_flow(entity_type: str) -> list[FlowStep]:
    """Pre-built flow for creating an entity."""
    return (
        FlowBuilder(f"create_{entity_type}")
        .add_question(
            step_id="entity_name",
            prompt=f"What name would you like to give to this {entity_type}?",
            next_step="entity_description",
            validation_rules={"min_length": 2, "max_length": 100},
        )
        .add_question(
            step_id="entity_description",
            prompt=f"Please provide a description for this {entity_type}:",
            required=False,
            next_step="confirm_creation",
        )
        .add_question(
            step_id="confirm_creation",
            prompt=f"Ready to create this {entity_type}. Confirm? (yes/no)",
            next_step=None,
        )
        .build()
    )


def onboarding_flow() -> list[FlowStep]:
    """Pre-built onboarding flow for new users."""
    return (
        FlowBuilder("user_onboarding")
        .add_question(
            step_id="user_name",
            prompt="Welcome! What's your name?",
            next_step="user_role",
            validation_rules={"min_length": 2},
        )
        .add_decision(
            step_id="user_role",
            prompt="What's your primary role? (developer/manager/analyst/other)",
            conditions={
                "developer": "technical_preferences",
                "manager": "business_preferences",
                "analyst": "analytics_preferences",
                "other": "general_preferences",
            },
        )
        .add_question(
            step_id="technical_preferences",
            prompt="Great! Which programming languages do you work with?",
            next_step="setup_complete",
        )
        .add_question(
            step_id="business_preferences",
            prompt="Great! What areas of the business are you focused on?",
            next_step="setup_complete",
        )
        .add_question(
            step_id="analytics_preferences",
            prompt="Great! What type of analytics are you most interested in?",
            next_step="setup_complete",
        )
        .add_question(
            step_id="general_preferences",
            prompt="Great! Tell me more about what you'd like to accomplish:",
            next_step="setup_complete",
        )
        .add_action(
            step_id="setup_complete",
            prompt="Perfect! Your profile is set up. You're ready to get started!",
        )
        .build()
    )


def data_collection_flow(fields: list[dict]) -> list[FlowStep]:
    """Create a dynamic flow from a list of fields."""
    builder = FlowBuilder("dynamic_data_collection")

    for i, field in enumerate(fields):
        next_step = fields[i + 1]["id"] if i + 1 < len(fields) else None

        builder.add_question(
            step_id=field["id"],
            prompt=field.get("prompt", f"Please provide {field['id']}:"),
            required=field.get("required", True),
            validation_rules=field.get("validation"),
            next_step=next_step,
        )

    return builder.build()

