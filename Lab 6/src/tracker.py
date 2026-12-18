"""Token usage and cost tracking."""
from config import PRICE_INPUT_PER_M, PRICE_OUTPUT_PER_M


class UsageTracker:
    def __init__(self, price_in=PRICE_INPUT_PER_M, price_out=PRICE_OUTPUT_PER_M):
        self.price_in = price_in
        self.price_out = price_out
        self.input_tokens = 0
        self.output_tokens = 0
        self.calls = 0

    def add(self, input_tokens: int, output_tokens: int) -> None:
        self.input_tokens += int(input_tokens)
        self.output_tokens += int(output_tokens)
        self.calls += 1

    @property
    def cost(self) -> float:
        return (self.input_tokens * self.price_in + self.output_tokens * self.price_out) / 1_000_000

    def report(self) -> str:
        return (f"API calls: {self.calls} | input tokens: {self.input_tokens} | "
                f"output tokens: {self.output_tokens} | estimated cost: ${self.cost:.6f}")
