"""
Seed script for initial lender policies.

Run with: python -m scripts.seed_lenders
Requires: DATABASE_URL env var and migrations applied.
"""

import os
import sys
from decimal import Decimal
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv
load_dotenv()

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.infrastructure.database import Base
from app.infrastructure.models import Lender, LenderPolicy, PolicyCriterion, PolicyProgram

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/lender_matching")


def seed():
    engine = create_engine(DATABASE_URL)
    Session = sessionmaker(bind=engine)
    db = Session()

    # Check if already seeded
    if db.query(Lender).first():
        print("Lenders already seeded. Skipping.")
        return

    lenders_data = [
        {
            "name": "Stearns Bank",
            "description": "Equipment Finance Credit Box",
            "policy": {
                "name": "Standard Equipment Finance",
                "programs": [
                    {"name": "Tier 1", "tier_rank": 2, "min_loan_amount": 25000, "max_loan_amount": 500000, "min_term_months": 24, "max_term_months": 60},
                    {"name": "Tier 2", "tier_rank": 1, "min_loan_amount": 10000, "max_loan_amount": 25000, "min_term_months": 12, "max_term_months": 48},
                ],
                "criteria": [
                    {"criterion_type": "fico_minimum", "display_name": "FICO Score", "config": {"min": 650}, "program_index": 0, "failure_message_template": "FICO minimum is {min} but applicant has {actual}"},
                    {"criterion_type": "fico_minimum", "display_name": "FICO Score", "config": {"min": 600}, "program_index": 1, "failure_message_template": "FICO minimum is {min} but applicant has {actual}"},
                    {"criterion_type": "time_in_business", "display_name": "Time in Business", "config": {"min_years": 2}, "failure_message_template": "Minimum {min} years in business required, applicant has {actual}"},
                    {"criterion_type": "credit_flags", "display_name": "Credit History", "config": {"allow_bankruptcy": False, "allow_tax_lien": False, "allow_judgment": False}},
                ],
            },
        },
        {
            "name": "Apex Commercial Capital",
            "description": "Broker Guidelines",
            "policy": {
                "name": "Broker Program",
                "programs": [],
                "criteria": [
                    {"criterion_type": "fico_minimum", "display_name": "FICO Score", "config": {"min": 620}, "failure_message_template": "FICO minimum is {min} but applicant has {actual}"},
                    {"criterion_type": "paynet_minimum", "display_name": "PayNet Score", "config": {"min": 50, "allow_null": True}},
                    {"criterion_type": "loan_amount", "display_name": "Loan Amount", "config": {"min_amount": 5000, "max_amount": 250000}},
                    {"criterion_type": "time_in_business", "display_name": "Time in Business", "config": {"min_years": 1}},
                    {"criterion_type": "minimum_revenue", "display_name": "Annual Revenue", "config": {"min_revenue": 100000}},
                ],
            },
        },
        {
            "name": "Advantage+ Financing",
            "description": "Broker ICP $75K non-trucking",
            "policy": {
                "name": "Non-Trucking Program",
                "programs": [],
                "criteria": [
                    {"criterion_type": "fico_minimum", "display_name": "FICO Score", "config": {"min": 680}, "failure_message_template": "FICO minimum is {min} but applicant has {actual}"},
                    {"criterion_type": "loan_amount", "display_name": "Loan Amount", "config": {"min_amount": 10000, "max_amount": 75000}},
                    {"criterion_type": "industry_exclusion", "display_name": "Industry", "config": {"excluded_industries": ["trucking", "transportation"]}},
                    {"criterion_type": "time_in_business", "display_name": "Time in Business", "config": {"min_years": 3}},
                ],
            },
        },
        {
            "name": "Citizens Bank",
            "description": "2025 Equipment Finance Program",
            "policy": {
                "name": "2025 Equipment Finance",
                "programs": [
                    {"name": "Premier", "tier_rank": 2, "min_loan_amount": 100000, "max_loan_amount": 1000000, "min_term_months": 36, "max_term_months": 84},
                    {"name": "Standard", "tier_rank": 1, "min_loan_amount": 25000, "max_loan_amount": 100000, "min_term_months": 24, "max_term_months": 60},
                ],
                "criteria": [
                    {"criterion_type": "fico_minimum", "display_name": "FICO Score", "config": {"min": 700}, "program_index": 0, "failure_message_template": "FICO minimum is {min} but applicant has {actual}"},
                    {"criterion_type": "fico_minimum", "display_name": "FICO Score", "config": {"min": 660}, "program_index": 1, "failure_message_template": "FICO minimum is {min} but applicant has {actual}"},
                    {"criterion_type": "minimum_revenue", "display_name": "Annual Revenue", "config": {"min_revenue": 500000}},
                    {"criterion_type": "minimum_revenue", "display_name": "Annual Revenue", "config": {"min_revenue": 250000}, "program_index": 1},
                    {"criterion_type": "time_in_business", "display_name": "Time in Business", "config": {"min_years": 3}},
                    {"criterion_type": "credit_flags", "display_name": "Credit History", "config": {"allow_bankruptcy": False, "allow_tax_lien": False, "allow_judgment": False}},
                ],
            },
        },
        {
            "name": "Falcon Equipment Finance",
            "description": "Rates & Programs",
            "policy": {
                "name": "Equipment Finance",
                "programs": [],
                "criteria": [
                    {"criterion_type": "fico_minimum", "display_name": "FICO Score", "config": {"min": 640}, "failure_message_template": "FICO minimum is {min} but applicant has {actual}"},
                    {"criterion_type": "loan_amount", "display_name": "Loan Amount", "config": {"min_amount": 10000, "max_amount": 500000}},
                    {"criterion_type": "loan_term", "display_name": "Loan Term", "config": {"min_term_months": 12, "max_term_months": 84}},
                    {"criterion_type": "state_restriction", "display_name": "Geographic", "config": {"excluded_states": ["NV", "SD"]}},
                ],
            },
        },
    ]

    for lender_data in lenders_data:
        lender = Lender(
            name=lender_data["name"],
            description=lender_data["description"],
            is_active=True,
        )
        db.add(lender)
        db.flush()

        policy_data = lender_data["policy"]
        policy = LenderPolicy(lender_id=lender.id, name=policy_data["name"])
        db.add(policy)
        db.flush()

        program_ids = {}
        for idx, prog in enumerate(policy_data["programs"]):
            p = PolicyProgram(
                policy_id=policy.id,
                name=prog["name"],
                tier_rank=prog.get("tier_rank", 0),
                min_loan_amount=prog.get("min_loan_amount"),
                max_loan_amount=prog.get("max_loan_amount"),
                min_term_months=prog.get("min_term_months"),
                max_term_months=prog.get("max_term_months"),
            )
            db.add(p)
            db.flush()
            program_ids[idx] = p.id

        for crit in policy_data["criteria"]:
            program_id = program_ids.get(crit.get("program_index")) if "program_index" in crit else None
            c = PolicyCriterion(
                policy_id=policy.id,
                program_id=program_id,
                criterion_type=crit["criterion_type"],
                display_name=crit["display_name"],
                config=crit.get("config", {}),
                is_required=True,
                failure_message_template=crit.get("failure_message_template"),
            )
            db.add(c)

    db.commit()
    print(f"Seeded {len(lenders_data)} lenders.")


if __name__ == "__main__":
    seed()
