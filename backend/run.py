from app import create_app, db
from app.models import Company, Plan, Member, Subscription, Invoice, InvoiceLineItem, Claim

app = create_app()


@app.shell_context_processor
def make_shell_context():
    return dict(
        db=db,
        Company=Company,
        Plan=Plan,
        Member=Member,
        Subscription=Subscription,
        Invoice=Invoice,
        Claim=Claim,
    )


if __name__ == "__main__":
    app.run(debug=True)
