
import os

from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()

_client = None


def get_hindsight_client():
    global _client

    if _client is None:

        api_key = os.getenv("HINDSIGHT_API_KEY")
        base_url = os.getenv("HINDSIGHT_BASE_URL")

        if not api_key or not base_url:
            raise ValueError(
                "Hindsight settings are missing in .env"
            )

        _client = Hindsight(
            base_url=base_url,
            api_key=api_key
        )

    return _client


def remember_verified_repair(incident):
    """
    Store one technician-confirmed repair outcome.

    Both successful and unsuccessful outcomes are retained,
    with their actual outcome clearly identified.
    """

    confirmed_cause = incident.get("confirmed_cause")
    repair_action = incident.get("repair_action")
    outcome = incident.get("outcome")

    if not confirmed_cause or not repair_action or not outcome:
        return False

    memory_text = f"""
    Historical industrial maintenance incident.

    Incident ID: {incident.get('id')}
    Machine: {incident.get('machine')}
    Machine type: {incident.get('machine_type')}
    Reported symptoms: {incident.get('symptoms')}
    Error code: {incident.get('error_code')}

    Technician-confirmed cause: {confirmed_cause}
    Repair action performed: {repair_action}
    Recorded repair outcome: {outcome}

    Evidence status: Technician-recorded repair outcome.
    """

    client = get_hindsight_client()

    client.retain(
        bank_id=os.getenv("HINDSIGHT_BANK_ID"),
        content=memory_text,
        context=(
            "Technician-confirmed industrial maintenance "
            "incident and recorded repair outcome"
        )
    )

    return True


def recall_similar_repairs(query):
    """Retrieve relevant historical repair memories."""

    client = get_hindsight_client()

    result = client.recall(
        bank_id=os.getenv("HINDSIGHT_BANK_ID"),
        query=query
    )

    return result.results
