
from backend.hindsight_memory import (
    get_hindsight_client,
    recall_similar_repairs
)

try:
    results = recall_similar_repairs(
        "Pump P-104: unusual vibration and reduced water pressure. "
        "Find similar historical pump repairs and their confirmed causes."
    )

    print("\nSimilar historical repairs:")

    for memory in results:
        print("-", memory.text)

finally:
    get_hindsight_client().close()
