class KnowledgeBase:
    def __init__(self):
        # Store unique facts
        self.facts = set()

        # Store rules as:
        # ([premise1, premise2, ...], conclusion)
        self.rules = []

    def tell_fact(self, fact_string):
        """Add a fact to the Knowledge Base."""
        self.facts.add(fact_string)

    def tell_rule(self, premise_list, conclusion_string):
        """Add a rule to the Knowledge Base."""
        self.rules.append((premise_list, conclusion_string))

    def clear_facts(self):
        """Remove all current facts."""
        self.facts.clear()

    def forward_chain(self):
        """Use Forward Chaining to derive new facts."""
        new_facts_added = True

        while new_facts_added:
            new_facts_added = False

            for premises, conclusion in self.rules:

                # Only try to derive the conclusion if
                # it is not already a known fact.
                if conclusion not in self.facts:

                    # Check whether ALL premises are known.
                    if all(premise in self.facts for premise in premises):
                        self.facts.add(conclusion)
                        new_facts_added = True