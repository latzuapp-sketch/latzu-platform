"""Semantic relationship types for rich narrative graphs."""

from enum import Enum


class EventRelationType(str, Enum):
    """Specific semantic relationships between events."""

    # Causal
    CAUSES = "CAUSES"  # Este evento causa el siguiente
    TRIGGERS = "TRIGGERS"  # Desencadena
    LEADS_TO = "LEADS_TO"  # Lleva a
    RESULTS_IN = "RESULTS_IN"  # Resulta en

    # Temporal
    HAPPENS_BEFORE = "HAPPENS_BEFORE"  # Ocurre antes
    HAPPENS_AFTER = "HAPPENS_AFTER"  # Ocurre después
    HAPPENS_DURING = "HAPPENS_DURING"  # Ocurre durante
    INTERRUPTS = "INTERRUPTS"  # Interrumpe

    # Logical
    REQUIRES = "REQUIRES"  # Requiere que haya pasado
    ENABLES = "ENABLES"  # Habilita que pase
    PREVENTS = "PREVENTS"  # Previene que pase
    CONTRADICTS = "CONTRADICTS"  # Contradice

    # Narrative
    MOTIVATES = "MOTIVATES"  # Motiva el siguiente
    FORESHADOWS = "FORESHADOWS"  # Presagia
    RESOLVES = "RESOLVES"  # Resuelve conflicto de
    ESCALATES = "ESCALATES"  # Escala desde


class CharacterRelationType(str, Enum):
    """Specific semantic relationships between characters."""

    # Romantic
    LOVES = "LOVES"
    LOVED_BY = "LOVED_BY"
    MARRIED_TO = "MARRIED_TO"

    # Family
    FATHER_OF = "FATHER_OF"
    MOTHER_OF = "MOTHER_OF"
    SIBLING_OF = "SIBLING_OF"
    CHILD_OF = "CHILD_OF"

    # Social
    FRIEND_OF = "FRIEND_OF"
    ENEMY_OF = "ENEMY_OF"
    WORKS_WITH = "WORKS_WITH"
    WORKS_FOR = "WORKS_FOR"
    MENTOR_OF = "MENTOR_OF"
    STUDENT_OF = "STUDENT_OF"

    # Conflict
    HATES = "HATES"
    FEARS = "FEARS"
    PURSUES = "PURSUES"  # Persigue
    HUNTS = "HUNTS"
    BETRAYS = "BETRAYS"
    TRUSTS = "TRUSTS"
    SUSPECTS = "SUSPECTS"  # Sospecha de

    # Support
    HELPS = "HELPS"
    PROTECTS = "PROTECTS"
    SAVES = "SAVES"
    ABANDONS = "ABANDONS"
    MANIPULATES = "MANIPULATES"


class CharacterEventRelationType(str, Enum):
    """Relationships between characters and events."""

    # Agency
    CAUSES_EVENT = "CAUSES"  # Personaje causa el evento
    INITIATES = "INITIATES"  # Inicia
    COMMITS = "COMMITS"  # Comete (crimen, error)
    PERFORMS = "PERFORMS"  # Realiza
    DECIDES = "DECIDES"  # Decide

    # Participation
    PARTICIPATES_IN = "PARTICIPATES_IN"
    WITNESSES = "WITNESSES"  # Presencia
    DISCOVERS = "DISCOVERS"  # Descubre
    LEARNS_ABOUT = "LEARNS_ABOUT"  # Se entera de

    # Impact
    SUFFERS_FROM = "SUFFERS_FROM"  # Sufre por
    BENEFITS_FROM = "BENEFITS_FROM"  # Se beneficia de
    AFFECTED_BY = "AFFECTED_BY"  # Afectado por
    CHANGED_BY = "CHANGED_BY"  # Cambiado por

    # Emotional
    REGRETS = "REGRETS"  # Se arrepiente de
    CELEBRATES = "CELEBRATES"  # Celebra
    MOURNS = "MOURNS"  # Lamenta


class ThematicRelationType(str, Enum):
    """Relationships involving themes."""

    EXPLORES_THEME = "EXPLORES"  # Evento explora tema
    EXEMPLIFIES = "EXEMPLIFIES"  # Personaje ejemplifica tema
    REPRESENTS = "REPRESENTS"  # Representa
    CHALLENGES = "CHALLENGES"  # Desafía
    EMBODIES = "EMBODIES"  # Encarna


# Helper functions to get appropriate relationship

def get_event_causal_relation(event1_desc: str, event2_desc: str) -> str:
    """Get appropriate causal relation between events based on descriptions."""
    # This could use LLM to determine best relation
    # For now, return most common
    if "causa" in event1_desc.lower() or "provoca" in event1_desc.lower():
        return EventRelationType.CAUSES.value
    elif "lleva" in event1_desc.lower() or "conduce" in event1_desc.lower():
        return EventRelationType.LEADS_TO.value
    else:
        return EventRelationType.HAPPENS_BEFORE.value


