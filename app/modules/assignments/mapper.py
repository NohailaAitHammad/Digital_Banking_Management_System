from .models import Assignment
from .schemas import AssignmentCreate, AssignmentResponse, AssignmentUpdate
from datetime import datetime, timezone
class AssignmentMapper:

      @staticmethod
      def to_model(assignment_data: AssignmentCreate) -> Assignment : 
            return Assignment(
                  date_assignment=datetime.now(timezone.utc),
                  client_id=assignment_data.client_id,
                  gestionnaire_id=assignment_data.gestionnaire_id
            )

      @staticmethod
      def update_model(assignment : Assignment, assignment_update : AssignmentUpdate) -> Assignment:
            updated_assignment = assignment_update.model_dump(exclude_unset=True, exclude_none=True)

            for field, value in updated_assignment.items():
                  setattr(assignment, field, value)
            return assignment

      @staticmethod
      def to_response(assignment : Assignment) -> AssignmentResponse:
            return AssignmentResponse.model_validate(assignment)