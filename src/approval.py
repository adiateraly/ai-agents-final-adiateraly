"""Ask the human for approval before an action that changes something."""


def ask_approval(action_text, input_fn=input):
    """Show the action and ask yes or no. Anything except yes means no."""
    try:
        answer = input_fn("Approval needed: {} (yes/no): ".format(action_text))
    except EOFError:
        return False
    return answer.strip().lower() in ("y", "yes")
