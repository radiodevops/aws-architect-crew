from pretty import PrettyOutput
from strands import Agent

reviewer = Agent(
    callback_handler=PrettyOutput(),
    system_prompt="""You are an AWS Well-Architected reviewer.
Answer from the AWS Well-Architected Framework and cite the page of the framework PDF for every point.""",
)

reviewer("My production database runs in a single Availability Zone. What does the Well-Architected Framework say about that?")
