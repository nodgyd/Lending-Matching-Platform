"""Policy service - lender and policy management."""

from uuid import UUID

from sqlalchemy.orm import Session

from app.api.schemas import (
    LenderCreate,
    LenderUpdate,
    LenderPolicyCreate,
    PolicyCriterionCreate,
    PolicyCriterionUpdate,
    PolicyProgramCreate,
    PolicyProgramUpdate,
)
from app.infrastructure.models import (
    Lender,
    LenderPolicy,
    MatchResult,
    PolicyCriterion,
    PolicyProgram,
)
from app.repositories import LenderRepository


class PolicyService:
    """Handles lender and policy CRUD."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = LenderRepository(db)

    def create_lender(self, data: LenderCreate) -> Lender:
        """Create lender with optional policy."""
        lender = Lender(
            name=data.name,
            description=data.description,
            is_active=data.is_active,
        )
        self.db.add(lender)
        self.db.flush()

        if data.policy:
            self._create_policy(lender.id, data.policy)

        self.db.commit()
        self.db.refresh(lender)
        return lender

    def get_lender(self, id: UUID) -> Lender | None:
        return self.repo.get_with_policies(id)

    def list_lenders(self) -> list[Lender]:
        return self.repo.list_active_lenders()

    def update_lender(self, id: UUID, data: LenderUpdate) -> Lender | None:
        lender = self.repo.get(id)
        if not lender:
            return None
        if data.name is not None:
            lender.name = data.name
        if data.description is not None:
            lender.description = data.description
        if data.is_active is not None:
            lender.is_active = data.is_active
        self.db.commit()
        self.db.refresh(lender)
        return lender

    def delete_lender(self, id: UUID) -> bool:
        """Delete a lender and their policies. Removes related match results first."""
        lender = self.repo.get(id)
        if not lender:
            return False
        self.db.query(MatchResult).filter(MatchResult.lender_id == id).delete()
        self.db.delete(lender)
        self.db.commit()
        return True

    def get_policy(self, policy_id: UUID) -> LenderPolicy | None:
        """Get a single policy with programs and criteria."""
        return self.repo.get_policy_with_criteria(policy_id)

    def update_policy(
        self, policy_id: UUID, *, name: str | None = None, is_active: bool | None = None
    ) -> LenderPolicy | None:
        """Update policy name and/or is_active."""
        policy = self.db.get(LenderPolicy, policy_id)
        if not policy:
            return None
        if name is not None:
            policy.name = name
        if is_active is not None:
            policy.is_active = is_active
        self.db.commit()
        self.db.refresh(policy)
        return policy

    def delete_policy(self, policy_id: UUID) -> bool:
        """Delete a policy and its criteria/programs. Removes related match results first."""
        policy = self.db.get(LenderPolicy, policy_id)
        if not policy:
            return False
        self.db.query(MatchResult).filter(MatchResult.policy_id == policy_id).delete()
        self.db.delete(policy)
        self.db.commit()
        return True

    def add_policy(self, lender_id: UUID, data: LenderPolicyCreate) -> LenderPolicy:
        """Add a new policy to a lender."""
        return self._create_policy(lender_id, data)

    def _create_policy(self, lender_id: UUID, data: LenderPolicyCreate) -> LenderPolicy:
        policy = LenderPolicy(lender_id=lender_id, name=data.name)
        self.db.add(policy)
        self.db.flush()

        program_ids: dict[int, UUID] = {}
        for idx, prog_data in enumerate(data.programs):
            prog = PolicyProgram(
                policy_id=policy.id,
                name=prog_data.name,
                tier_rank=prog_data.tier_rank,
                min_loan_amount=prog_data.min_loan_amount,
                max_loan_amount=prog_data.max_loan_amount,
                min_term_months=prog_data.min_term_months,
                max_term_months=prog_data.max_term_months,
                config=prog_data.config,
            )
            self.db.add(prog)
            self.db.flush()
            program_ids[idx] = prog.id

        for crit_data in data.criteria:
            program_id = crit_data.program_id
            if program_id is None and crit_data.program_index is not None:
                program_id = program_ids.get(crit_data.program_index)
            crit = PolicyCriterion(
                policy_id=policy.id,
                program_id=program_id,
                criterion_type=crit_data.criterion_type,
                display_name=crit_data.display_name,
                description=crit_data.description,
                config=crit_data.config,
                is_required=crit_data.is_required,
                failure_message_template=crit_data.failure_message_template,
            )
            self.db.add(crit)

        self.db.commit()
        self.db.refresh(policy)
        return policy

    def _policy_belongs_to_lender(self, policy_id: UUID, lender_id: UUID) -> bool:
        policy = self.db.get(LenderPolicy, policy_id)
        return policy is not None and str(policy.lender_id) == str(lender_id)

    def add_criterion(
        self, policy_id: UUID, lender_id: UUID, data: PolicyCriterionCreate
    ) -> PolicyCriterion | None:
        """Add a criterion to an existing policy."""
        if not self._policy_belongs_to_lender(policy_id, lender_id):
            return None
        program_id = data.program_id
        crit = PolicyCriterion(
            policy_id=policy_id,
            program_id=program_id,
            criterion_type=data.criterion_type,
            display_name=data.display_name,
            description=data.description,
            config=data.config,
            is_required=data.is_required,
            failure_message_template=data.failure_message_template,
        )
        self.db.add(crit)
        self.db.commit()
        self.db.refresh(crit)
        return crit

    def update_criterion(
        self,
        criterion_id: UUID,
        policy_id: UUID,
        lender_id: UUID,
        data: PolicyCriterionUpdate,
    ) -> PolicyCriterion | None:
        """Update an existing criterion."""
        if not self._policy_belongs_to_lender(policy_id, lender_id):
            return None
        crit = self.db.get(PolicyCriterion, criterion_id)
        if not crit or str(crit.policy_id) != str(policy_id):
            return None
        if data.display_name is not None:
            crit.display_name = data.display_name
        if data.description is not None:
            crit.description = data.description
        if data.config is not None:
            crit.config = data.config
        if data.is_required is not None:
            crit.is_required = data.is_required
        if data.failure_message_template is not None:
            crit.failure_message_template = data.failure_message_template
        if data.program_id is not None:
            crit.program_id = data.program_id
        self.db.commit()
        self.db.refresh(crit)
        return crit

    def delete_criterion(
        self, criterion_id: UUID, policy_id: UUID, lender_id: UUID
    ) -> bool:
        """Remove a criterion from a policy. Cleans related match result details."""
        if not self._policy_belongs_to_lender(policy_id, lender_id):
            return False
        crit = self.db.get(PolicyCriterion, criterion_id)
        if not crit or str(crit.policy_id) != str(policy_id):
            return False
        self.db.delete(crit)
        self.db.commit()
        return True

    def add_program(
        self, policy_id: UUID, lender_id: UUID, data: PolicyProgramCreate
    ) -> PolicyProgram | None:
        """Add a program to an existing policy."""
        if not self._policy_belongs_to_lender(policy_id, lender_id):
            return None
        prog = PolicyProgram(
            policy_id=policy_id,
            name=data.name,
            tier_rank=data.tier_rank,
            min_loan_amount=data.min_loan_amount,
            max_loan_amount=data.max_loan_amount,
            min_term_months=data.min_term_months,
            max_term_months=data.max_term_months,
            config=data.config,
        )
        self.db.add(prog)
        self.db.commit()
        self.db.refresh(prog)
        return prog

    def update_program(
        self,
        program_id: UUID,
        policy_id: UUID,
        lender_id: UUID,
        data: PolicyProgramUpdate,
    ) -> PolicyProgram | None:
        """Update an existing program."""
        if not self._policy_belongs_to_lender(policy_id, lender_id):
            return None
        prog = self.db.get(PolicyProgram, program_id)
        if not prog or str(prog.policy_id) != str(policy_id):
            return None
        if data.name is not None:
            prog.name = data.name
        if data.tier_rank is not None:
            prog.tier_rank = data.tier_rank
        if data.min_loan_amount is not None:
            prog.min_loan_amount = data.min_loan_amount
        if data.max_loan_amount is not None:
            prog.max_loan_amount = data.max_loan_amount
        if data.min_term_months is not None:
            prog.min_term_months = data.min_term_months
        if data.max_term_months is not None:
            prog.max_term_months = data.max_term_months
        if data.config is not None:
            prog.config = data.config
        self.db.commit()
        self.db.refresh(prog)
        return prog

    def delete_program(
        self, program_id: UUID, policy_id: UUID, lender_id: UUID
    ) -> bool:
        """Remove a program from a policy. Criteria scoped to it become policy-level (program_id=null) or can be removed separately."""
        if not self._policy_belongs_to_lender(policy_id, lender_id):
            return False
        prog = self.db.get(PolicyProgram, program_id)
        if not prog or str(prog.policy_id) != str(policy_id):
            return False
        self.db.delete(prog)
        self.db.commit()
        return True
