import os

import anthropic

diff = os.getenv("DIFF", "")
model = os.getenv("ANTHROPIC_MODEL") or "claude-opus-5-5"

if not diff.strip():
    review = "No diff found."
else:
    client = anthropic.Anthropic()  # uses env vars

    response = client.beta.messages.create(
        model=model,
        max_tokens=16000,
        # If the model declines, retry server-side on Anthropic's recommended fallback.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system="You're a careful assistant reviewing commit diffs for mistakes or bad practices.",
        messages=[
            {"role": "user", "content": f"Please review the following git diff and identify any problems or mistakes. Use alert emoticons ONLY when calling out serious issues. Format your response using Markdown and write it first in Italian, then English:\n\n{diff}"}
        ],
    )

    if response.stop_reason == "refusal":
        review = f"**AI review declined** by the model: {response.stop_details.explanation if response.stop_details else 'no details'}"
    else:
        review = "".join(block.text for block in response.content if block.type == "text")

# Write review to a file
with open("ai_review.txt", "w") as f:
    f.write(review)
