"""cdk deploy --all -c email=you@example.com"""

import aws_cdk as cdk
from stack import BudgetStack, WeekStack

app = cdk.App()
email = app.node.try_get_context("email")
WeekStack(app, "SundayToThursday", email=email, env=cdk.Environment(region="me-central-1"))  # the AWS region in the UAE
if email:
    BudgetStack(app, "SundayToThursdayBudget", email=email, env=cdk.Environment(region="us-east-1"))
app.synth()
