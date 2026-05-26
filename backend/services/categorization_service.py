import json
import logging
from typing import Dict, List, Optional
from services.llm_service import call_llm

logger = logging.getLogger(__name__)


class CategorizationTrie:
    """Trie for O(prefix_length) categorization lookup."""

    def __init__(self):
        self.root = {}

    def insert(self, description: str, category: str):
        node = self.root
        for char in description.lower().strip():
            if char not in node:
                node[char] = {}
            node = node[char]
        node["_category"] = category

    def search(self, description: str) -> Optional[str]:
        """Find best matching category by prefix."""
        node = self.root
        last_category = None
        matched_len = 0

        for char in description.lower().strip():
            if char not in node:
                break
            node = node[char]
            matched_len += 1
            if "_category" in node:
                last_category = node["_category"]

        # Only return if > 80% of description matched
        if last_category and matched_len / max(len(description), 1) > 0.8:
            return last_category
        return None

    def build_from_transactions(self, transactions: List[Dict]):
        """Build trie from past categorized transactions."""
        for tx in transactions:
            if tx.get("description") and tx.get("category_name"):
                self.insert(tx["description"], tx["category_name"])


# Global trie instance (per-process)
_trie = CategorizationTrie()


def get_trie() -> CategorizationTrie:
    return _trie


def categorize_with_llm(descriptions: List[str], category_names: List[str]) -> Dict[str, str]:
    """
    Send batch of descriptions to LLM for categorization.
    Batches of 20 for token efficiency.
    """
    results = {}

    for i in range(0, len(descriptions), 20):
        batch = descriptions[i:i + 20]

        system_prompt = (
            "You are a financial transaction categorizer. "
            "Classify each transaction description into the best matching category. "
            "Return ONLY valid JSON mapping description to category name. "
            "If no category fits, use 'Other'."
        )

        user_content = (
            f"Categories: {json.dumps(category_names)}\n\n"
            f"Transactions to categorize:\n"
        )
        for idx, desc in enumerate(batch, 1):
            user_content += f"{idx}. {desc}\n"

        user_content += "\nReturn JSON like: {\"description1\": \"Category\", ...}"

        try:
            response = call_llm(system_prompt, user_content)
            content = response["content"]

            # Extract JSON from response
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            mapping = json.loads(content.strip())
            results.update(mapping)
        except Exception as e:
            logger.error(f"LLM categorization error: {e}")
            for desc in batch:
                results[desc] = "Other"

    return results


def categorize_transactions(
    descriptions: List[str],
    category_names: List[str],
    past_transactions: List[Dict] = None,
) -> Dict[str, str]:
    """
    Categorize transactions: trie first, LLM fallback for unknowns.
    """
    trie = get_trie()

    # Build trie from past transactions if provided
    if past_transactions:
        trie.build_from_transactions(past_transactions)

    results = {}
    need_llm = []

    for desc in descriptions:
        # Try trie first
        category = trie.search(desc)
        if category and category in category_names:
            results[desc] = category
        else:
            need_llm.append(desc)

    # Send remaining to LLM
    if need_llm:
        llm_results = categorize_with_llm(need_llm, category_names)
        results.update(llm_results)

        # Learn from LLM results - add to trie
        for desc, cat in llm_results.items():
            trie.insert(desc, cat)

    return results
